"""P3C 打包工具：按一個按鈕，重新產生 dist\\P3CGuide.exe。"""
from __future__ import annotations

import ctypes
import os
import queue
import subprocess
import sys
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import ttk

FROZEN = getattr(sys, "frozen", False)
ROOT = Path(sys.executable if FROZEN else __file__).resolve().parent
PY = ROOT / ".venv" / "Scripts" / "python.exe"
OUT = ROOT / "dist" / "P3CGuide.exe"
STAGED = ROOT / "build" / "out" / "P3CGuide.exe"
NO_WINDOW = subprocess.CREATE_NO_WINDOW
STEPS = ["準備 Python 環境", "安裝套件", "檢查內容與測試", "打包成 exe", "放到 dist 資料夾"]


class BuildError(Exception):
    pass


class Builder:
    """在背景執行打包。emit(kind, value) 把狀態送回畫面。"""

    def __init__(self, emit):
        self.emit = emit
        self.proc = None
        self.cancelled = False

    def cancel(self):
        self.cancelled = True
        p = self.proc
        if p and p.poll() is None:  # 只結束自己啟動的程序與其子程序
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], creationflags=NO_WINDOW, capture_output=True)

    def run(self, cmd, fail):
        if self.cancelled:
            raise BuildError("已取消")
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1", PYTHONUNBUFFERED="1")
        for key in ("TCL_LIBRARY", "TK_LIBRARY"):
            env.pop(key, None)
        try:
            self.proc = subprocess.Popen([str(c) for c in cmd], cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                         encoding="utf-8", errors="replace", creationflags=NO_WINDOW)
        except OSError as exc:
            raise BuildError(f"{fail}（{exc}）") from exc
        for line in self.proc.stdout:
            self.emit("log", line.rstrip())
        code = self.proc.wait()
        if self.cancelled:
            raise BuildError("已取消")
        if code:
            raise BuildError(fail)

    def build(self):
        for name in ("app.py", "requirements.txt", "web", "data"):
            if not (ROOT / name).exists():
                raise BuildError(f"找不到 {name}。打包工具要放在專案資料夾裡執行。")
        self.emit("step", 0)
        if not PY.exists():
            self.run(["py", "-3", "-m", "venv", ".venv"], "建立環境失敗。請先安裝 Python 3。")
        self.emit("step", 1)
        self.run([PY, "-m", "pip", "install", "--disable-pip-version-check", "-r", "requirements.txt"],
                 "安裝套件失敗。請檢查網路後再試一次。")
        self.emit("step", 2)
        self.run([PY, "tools/check_content.py"], "內容檢查沒過。紀錄裡「錯誤」開頭的行會指出問題。")
        self.run([PY, "-m", "unittest", "discover", "tests"], "測試沒過，詳情請看紀錄。")
        self.emit("step", 3)
        self.run([PY, "tools/make_icon.py"], "產生圖示失敗。")
        self.run([PY, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile", "--windowed", "--name", "P3CGuide",
                  "--icon", ROOT / "assets/app.ico", "--version-file", ROOT / "assets/version.txt",
                  "--add-data", f"{ROOT / 'web'};web", "--add-data", f"{ROOT / 'data'};data",
                  "--specpath", "build", "--distpath", STAGED.parent, "app.py"], "打包失敗，詳情請看紀錄。")
        self.emit("step", 4)
        # 先在 build 裡做好才取代，失敗時舊的 exe 不受影響
        OUT.parent.mkdir(exist_ok=True)
        try:
            os.replace(STAGED, OUT)
        except PermissionError as exc:
            raise BuildError("P3CGuide.exe 正在使用中。請關閉「P3C 上機嚮導」後再打包一次。") from exc


class App(tk.Tk):
    BG, INK, MUTE, HOOK, PANEL = "#e6e9ea", "#20282c", "#566168", "#f47b20", "#fafbfb"

    def __init__(self):
        super().__init__()
        self.k = self.winfo_fpixels("1i") / 96
        px = self.px
        self.title("P3C 打包工具")
        self.configure(bg=self.BG)
        self.geometry(f"{px(760)}x{px(620)}")
        self.minsize(px(620), px(520))
        icon = Path(getattr(sys, "_MEIPASS", ROOT)) / "assets" / "packer.ico"
        if icon.exists():
            self.iconbitmap(default=str(icon))
        self.q, self.builder, self.at, self.t0 = queue.Queue(), None, -1, 0.0
        font = "Microsoft JhengHei UI"

        tk.Label(self, text="P3C 打包工具", font=(font, 18, "bold"), bg=self.BG, fg=self.INK).pack(anchor="w", padx=px(24), pady=(px(18), 0))
        self.status = tk.Label(self, font=(font, 11), bg=self.BG, fg=self.MUTE, anchor="w", justify="left", wraplength=px(700))
        self.status.pack(fill="x", padx=px(24), pady=(px(2), px(12)))

        box = tk.Frame(self, bg=self.PANEL)
        box.pack(fill="x", padx=px(24))
        self.rows = []
        for name in STEPS:
            row = tk.Frame(box, bg=self.PANEL)
            row.pack(fill="x", padx=px(14), pady=px(4))
            mark = tk.Label(row, text="○", width=2, font=(font, 12), bg=self.PANEL, fg=self.MUTE)
            text = tk.Label(row, text=name, font=(font, 11), bg=self.PANEL, fg=self.MUTE)
            mark.pack(side="left")
            text.pack(side="left", padx=px(6))
            self.rows.append((mark, text))

        ttk.Style(self).theme_use("clam")
        ttk.Style(self).configure("P.Horizontal.TProgressbar", background=self.HOOK, troughcolor="#c9cfd1", borderwidth=0)
        self.bar = ttk.Progressbar(self, maximum=len(STEPS), style="P.Horizontal.TProgressbar")
        self.bar.pack(fill="x", padx=px(24), pady=px(12))

        foot = tk.Frame(self, bg=self.BG)
        foot.pack(side="bottom", fill="x", padx=px(24), pady=px(16))
        self.go = self.button(foot, "開始打包", self.toggle, primary=True)
        self.go.pack(side="right")
        self.open_app = self.button(foot, "啟動程式", lambda: self.launch(OUT))
        self.open_app.pack(side="left")
        self.open_dir = self.button(foot, "開啟資料夾", lambda: self.launch(OUT.parent))
        self.open_dir.pack(side="left", padx=px(8))

        logbox = tk.Frame(self, bg=self.INK)
        logbox.pack(fill="both", expand=True, padx=px(24))
        scroll = tk.Scrollbar(logbox)
        scroll.pack(side="right", fill="y")
        self.log = tk.Text(logbox, height=6, bg=self.INK, fg="#dfe5e7", bd=0, font=("Consolas", 9), wrap="word",
                           padx=px(10), pady=px(8), state="disabled", yscrollcommand=scroll.set)
        self.log.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.log.yview)

        self.protocol("WM_DELETE_WINDOW", self.close)
        self.idle()
        self.after(80, self.pump)

    def px(self, n):
        return round(n * self.k)

    def button(self, parent, text, cmd, primary=False):
        return tk.Button(parent, text=text, command=cmd, font=("Microsoft JhengHei UI", 11, "bold" if primary else "normal"),
                         bg=self.HOOK if primary else self.PANEL, fg=self.INK, activebackground="#dc6710" if primary else "#ffffff",
                         relief="flat", bd=0, padx=self.px(22 if primary else 14), pady=self.px(8), cursor="hand2")

    def say(self, text, color=None):
        self.status.config(text=text, fg=color or self.MUTE)

    def idle(self):
        has = OUT.exists()
        self.open_app.config(state="normal" if has else "disabled")
        self.open_dir.config(state="normal" if has else "disabled")
        if has:
            st = OUT.stat()
            self.say(f"目前的 P3CGuide.exe：{time.strftime('%Y-%m-%d %H:%M', time.localtime(st.st_mtime))}，{st.st_size / 1e6:.1f} MB。改過內容後，按「開始打包」更新它。")
        else:
            self.say("還沒有打包過。按「開始打包」產生 P3CGuide.exe。")

    def launch(self, path):
        try:
            os.startfile(path)
        except OSError as exc:
            self.say(f"無法開啟：{exc}", "#b3261e")

    def toggle(self):
        if self.builder:
            self.go.config(state="disabled", text="正在取消")
            threading.Thread(target=self.builder.cancel, daemon=True).start()
            return
        self.at, self.t0 = -1, time.time()
        for mark, text in self.rows:
            mark.config(text="○", fg=self.MUTE)
            text.config(fg=self.MUTE)
        self.bar["value"] = 0
        self.log.config(state="normal")
        self.log.delete("1.0", "end")
        self.log.config(state="disabled")
        self.go.config(text="取消")
        self.open_app.config(state="disabled")
        self.builder = Builder(lambda kind, val: self.q.put((kind, val)))
        threading.Thread(target=self.work, args=(self.builder,), daemon=True).start()

    def work(self, builder):
        try:
            builder.build()
            self.q.put(("done", None))
        except BuildError as exc:
            self.q.put(("fail", str(exc)))
        except Exception as exc:
            self.q.put(("fail", f"發生未預期的錯誤：{exc!r}"))

    def mark(self, i, sign, color):
        self.rows[i][0].config(text=sign, fg=color)
        self.rows[i][1].config(fg=self.INK)

    def pump(self):
        lines = []
        try:
            while True:
                kind, val = self.q.get_nowait()
                if kind == "log":
                    lines.append(val)
                elif kind == "step":
                    if self.at >= 0:
                        self.mark(self.at, "✓", "#1d7443")
                    self.at = val
                    self.mark(val, "●", self.HOOK)
                    self.bar["value"] = val
                else:
                    self.finish(kind == "done", val)
        except queue.Empty:
            pass
        if lines:
            self.log.config(state="normal")
            self.log.insert("end", "\n".join(lines) + "\n")
            self.log.see("end")
            self.log.config(state="disabled")
        if self.builder and self.at >= 0 and not self.builder.cancelled:
            self.say(f"{STEPS[self.at]}，已經過 {int(time.time() - self.t0)} 秒")
        self.after(80, self.pump)

    def finish(self, ok, msg):
        self.builder = None
        self.go.config(state="normal", text="再打包一次" if ok else "開始打包")
        self.idle()
        if ok:
            self.mark(self.at, "✓", "#1d7443")
            self.bar["value"] = len(STEPS)
            self.say(f"打包完成，花了 {int(time.time() - self.t0)} 秒。檔案在 {OUT}", "#1d7443")
        else:
            if self.at >= 0:
                self.mark(self.at, "✕", "#b3261e")
            self.say(msg, "#b3261e")

    def close(self):
        if self.builder:
            self.builder.cancel()
        self.destroy()


def main():
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("P3CGuide.Packer")
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except OSError:
        pass
    if FROZEN:  # 避免子程序誤用打包工具自帶的 DLL
        ctypes.windll.kernel32.SetDllDirectoryW(None)
    app = App()
    if "--start" in sys.argv:
        app.after(300, app.toggle)
    app.mainloop()


if __name__ == "__main__":
    main()
