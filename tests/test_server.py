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
