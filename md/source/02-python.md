# 原始碼：主程式、打包工具、測試

由 `tools/md_source.py write` 產生，不要手改。還原方法見 [md/README.md](../README.md)。

## app.py

<!-- file: app.py sha256=00558aee7abdf66291ca83131e9cd46629abc80501000d3e3745e21a8a2963b4 -->
````python
"""P3C 上機嚮導：本機伺服器 + 桌面視窗。

python app.py            開桌面視窗（WebView2）
python app.py --browser  改用預設瀏覽器開啟
"""
from __future__ import annotations

import argparse
import ctypes
import json
import mimetypes
import os
import secrets
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

APP_TITLE = "P3C 上機嚮導"
ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
WEB = ROOT / "web"
DATA = ROOT / "data"
MAX_BODY = 256 * 1024
CSP = (
    "default-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data: https://public-cdn.bblmw.com https://wiki.bambulab.com; "
    "object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
)
TYPES = {".js": "text/javascript", ".css": "text/css", ".html": "text/html", ".svg": "image/svg+xml",
         ".ico": "image/x-icon", ".png": "image/png", ".webmanifest": "application/manifest+json"}


def user_dir() -> Path:
    base = os.environ.get("P3C_GUIDE_HOME")
    if base:
        return Path(base)
    return Path(os.environ.get("LOCALAPPDATA", Path.home())) / "P3CGuide"


class Store:
    """進度存檔。寫入採「先寫暫存檔再取代」，中途關機也不會弄壞舊檔。"""

    def __init__(self, folder: Path):
        self.path = folder / "progress.json"
        self.lock = threading.Lock()

    def load(self) -> dict:
        with self.lock:
            try:
                data = json.loads(self.path.read_text("utf-8"))
                return data if isinstance(data, dict) else {}
            except FileNotFoundError:
                return {}
            except (OSError, ValueError):
                # 保留壞檔供救援，不直接覆蓋
                try:
                    os.replace(self.path, self.path.with_suffix(".broken.json"))
                except OSError:
                    pass
                return {}

    def save(self, data: dict) -> None:
        with self.lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False), "utf-8")
            os.replace(tmp, self.path)


def load_content() -> dict:
    guide = json.loads((DATA / "guide.json").read_text("utf-8"))
    guide["sites"] = json.loads((DATA / "sites.json").read_text("utf-8"))
    guide["materials"] = json.loads((DATA / "materials.json").read_text("utf-8"))
    guide["colors"] = json.loads((DATA / "colors.json").read_text("utf-8"))
    known = {c["id"] for c in guide["colors"]["items"]}
    guide["colors"]["items"] += [c for c in json.loads((DATA / "colors_shop.json").read_text("utf-8")) if c["id"] not in known]
    common = {a["id"]: a for a in json.loads((DATA / "color_aliases.json").read_text("utf-8"))}
    for c in guide["colors"]["items"]:  # 中文改用通路常用名，官方檔保持原樣
        if a := common.get(c["id"]):
            c.update(zh=a["zh"], alias=a["alias"])
    return guide


def make_server(store: Store, port: int = 0) -> ThreadingHTTPServer:
    content = load_content()
    content_bytes = json.dumps(content, ensure_ascii=False).encode("utf-8")
    links = {s["u"] for s in content["sources"].values()}
    links |= {u for g in content["sites"]["groups"] for s in g["items"] for _, u in s["links"]}
    token = secrets.token_urlsafe(24)

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *_):
            pass  # 視窗版沒有主控台

        def reply(self, code: int, body: bytes = b"", ctype: str = "application/json"):
            if ctype.startswith("text/") or ctype == "application/json":
                ctype += "; charset=utf-8"
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", CSP)
            self.end_headers()
            self.wfile.write(body)

        def host_ok(self) -> bool:
            # 擋 DNS rebinding：只接受本機位址
            return self.headers.get("Host") == f"127.0.0.1:{self.server.server_address[1]}"

        def api_ok(self) -> bool:
            return secrets.compare_digest(self.headers.get("X-Token", "").encode(), token.encode())

        def do_GET(self):
            if not self.host_ok():
                return self.reply(403)
            path = self.path.split("?", 1)[0]
            if path.startswith("/api/"):
                if not self.api_ok():
                    return self.reply(403)
                if path == "/api/content":
                    return self.reply(200, content_bytes)
                if path == "/api/state":
                    return self.reply(200, json.dumps(store.load(), ensure_ascii=False).encode("utf-8"))
                return self.reply(404)
            target = (WEB / (path.lstrip("/") or "index.html")).resolve()
            if not target.is_relative_to(WEB.resolve()) or not target.is_file():
                return self.reply(404)
            body = target.read_bytes()
            if target.name == "index.html":
                body = body.replace(b"__TOKEN__", token.encode())
            ctype = TYPES.get(target.suffix) or mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            self.reply(200, body, ctype)

        def do_POST(self):
            try:
                size = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                size = -1
            if not 0 <= size <= MAX_BODY:
                self.close_connection = True
                return self.reply(413)
            raw = self.rfile.read(size)
            if not self.host_ok() or not self.api_ok():
                return self.reply(403)
            try:
                data = json.loads(raw)
            except ValueError:
                return self.reply(400)
            if not isinstance(data, dict):
                return self.reply(400)
            if self.path == "/api/state":
                try:
                    store.save(data)
                except OSError:
                    return self.reply(500)
                return self.reply(200, b"{}")
            if self.path == "/api/open":
                # 只開啟內容檔裡列出的網址
                if data.get("url") not in links:
                    return self.reply(400)
                webbrowser.open(data["url"])
                return self.reply(200, b"{}")
            self.reply(404)

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.daemon_threads = True
    return server


def main() -> int:
    ap = argparse.ArgumentParser(description=APP_TITLE)
    ap.add_argument("--browser", action="store_true", help="用預設瀏覽器開啟")
    ap.add_argument("--serve", action="store_true", help="只啟動伺服器並印出網址")
    ap.add_argument("--port", type=int, default=0)
    args = ap.parse_args()

    home = user_dir()
    server = make_server(Store(home), args.port)
    url = f"http://127.0.0.1:{server.server_address[1]}/"

    if not (args.browser or args.serve):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            import webview

            # 從原始碼執行時，讓工作列用自己的圖示，不和其他 Python 程式合併
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("P3CGuide.App")

            webview.create_window(APP_TITLE, url, width=1320, height=860, min_size=(900, 640),
                                  background_color="#E6E9EA", text_select=True)
            # 保留快取，看過的官方圖片下次開啟較快
            webview.start(private_mode=False, storage_path=str(home / "webview"),
                          icon=str(WEB / "icons" / "favicon.ico"))
            server.shutdown()
            return 0
        except Exception as exc:  # 缺 WebView2 時退回瀏覽器
            home.mkdir(parents=True, exist_ok=True)
            (home / "error.log").write_text(repr(exc), "utf-8")
            webbrowser.open(url)
            threading.Event().wait()
    if args.serve:
        print(url, flush=True)
    else:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

## packer.py

<!-- file: packer.py sha256=7995c23d12f7dca78cce749ada77e3bf15b191c0a622f78703f48e9c9c891c01 -->
````python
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
````

## tests/test_server.py

<!-- file: tests/test_server.py sha256=b0e57b5beb3dfa73d881aaab9ca0c0ea63257a2a2c3caba192da78e9a6e6d274 -->
````python
"""python -m unittest discover tests"""
import http.client
import json
import re
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import app


class ServerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = app.Store(Path(self.tmp.name))
        self.srv = app.make_server(self.store)
        self.port = self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        html = self.req("GET", "/")[1].decode()
        self.token = re.search(r'name="token" content="([^"]+)"', html).group(1)

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.tmp.cleanup()

    def req(self, method, path, body=None, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        c.request(method, path, body, headers or {})
        r = c.getresponse()
        out = r.status, r.read()
        c.close()
        return out

    def auth(self):
        return {"X-Token": self.token}

    def test_state_roundtrip(self):
        self.assertEqual(self.req("GET", "/api/state", headers=self.auth()), (200, b"{}"))
        body = json.dumps({"done": {"space": 1}, "字": "中文"}).encode()
        self.assertEqual(self.req("POST", "/api/state", body, self.auth())[0], 200)
        self.assertEqual(json.loads(self.req("GET", "/api/state", headers=self.auth())[1])["字"], "中文")

    def test_rejects_missing_token_and_foreign_host(self):
        self.assertEqual(self.req("GET", "/api/state")[0], 403)
        self.assertEqual(self.req("POST", "/api/state", b"{}")[0], 403)
        self.assertEqual(self.req("GET", "/", headers={"Host": "evil.example"})[0], 403)

    def test_no_path_traversal(self):
        for p in ("/../app.py", "/..%2fapp.py", "/C:/Windows/win.ini", "/..\\app.py"):
            self.assertEqual(self.req("GET", p)[0], 404, p)

    def test_open_only_listed_links(self):
        good = app.load_content()["sources"]["w_unbox"]["u"]
        with mock.patch("app.webbrowser.open") as op:
            for bad in ("file:///C:/Windows/System32/calc.exe", "https://evil.example", None):
                self.assertEqual(self.req("POST", "/api/open", json.dumps({"url": bad}).encode(), self.auth())[0], 400)
            op.assert_not_called()
            self.assertEqual(self.req("POST", "/api/open", json.dumps({"url": good}).encode(), self.auth())[0], 200)
            op.assert_called_once_with(good)

    def test_bad_input(self):
        self.assertEqual(self.req("POST", "/api/state", b"not json", self.auth())[0], 400)
        self.assertEqual(self.req("POST", "/api/state", b"[]", self.auth())[0], 400)
        self.assertEqual(self.req("POST", "/api/state", headers={**self.auth(), "Content-Length": "9999999"})[0], 413)

    def test_broken_progress_file_is_kept(self):
        self.store.path.write_text("{壞", "utf-8")
        self.assertEqual(self.store.load(), {})
        self.assertTrue(self.store.path.with_suffix(".broken.json").exists())


if __name__ == "__main__":
    unittest.main()
````
