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
