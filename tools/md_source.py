"""把原始碼收進 md/source/*.md，或從那些 md 還原整個專案。只用 Python 標準函式庫。

python tools/md_source.py write            重新產生 md/source（改完程式或資料後執行）
python tools/md_source.py check            檢查 md 和目前的原始碼是否一致
python md_source.py restore 新資料夾 [md資料夾]   還原。目標必須是空的；md資料夾預設是這支程式旁邊或上一層的 md
"""
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FENCE = "`" * 4
LANG = {".py": "python", ".js": "javascript", ".json": "json", ".css": "css", ".html": "html", ".bat": "bat", ".md": "markdown"}
# 圖示（png、ico、svg）由 tools/make_icon.py 產生，不收
GROUPS = [
    ("01-project", "專案設定與批次檔", [".gitignore", ".gitattributes", "PC3control.code-workspace", "README.md", "requirements.txt",
                               "assets/version.txt", "setup.bat", "start.bat", "build.bat", "pack.bat", "tools/build_packer.bat"]),
    ("02-python", "主程式、打包工具、測試", ["app.py", "packer.py", "tests/test_server.py"]),
    ("03-tools", "維護工具", ["tools/md_source.py", "tools/make_icon.py", "tools/check_content.py", "tools/update_colors.py"]),
    ("04-web", "介面", ["web/index.html", "web/manifest.webmanifest", "web/style.css", "web/app.js"]),
    ("05-data-guide", "步驟、排解與來源", ["data/guide.json"]),
    ("06-data-materials", "材料、顏色、網站", ["data/materials.json", "data/color_aliases.json", "data/colors_shop.json", "data/sites.json"]),
    ("07-data-colors", "官方色碼檔", ["data/colors.json"]),
]
BLOCK = re.compile(r"^<!-- file: (\S+) sha256=([0-9a-f]{64})( no-final-newline)? -->\n(`{4,})\w*\n(.*?)\n\4$", re.M | re.S)
digest = lambda text: hashlib.sha256(text.encode("utf-8")).hexdigest()


def pages():
    """產生 {檔名: 內容}。"""
    out = {}
    for name, title, files in GROUPS:
        parts = [f"# 原始碼：{title}\n\n由 `tools/md_source.py write` 產生，不要手改。還原方法見 [md/README.md](../README.md)。\n"]
        for f in files:
            text = (ROOT / f).read_text("utf-8")  # 換行一律當 LF
            if FENCE in text:
                raise SystemExit(f"{f} 含有四個反引號，會弄壞區塊")
            tail = "" if text.endswith("\n") else " no-final-newline"
            lang = LANG.get(Path(f).suffix, "text")
            parts.append(f"## {f}\n\n<!-- file: {f} sha256={digest(text)}{tail} -->\n{FENCE}{lang}\n{text.removesuffix(chr(10))}\n{FENCE}\n")
        out[name + ".md"] = "\n".join(parts)
    return out


def missing():
    """專案裡有、但沒有收錄的文字檔。"""
    listed = {f for _, _, files in GROUPS for f in files}
    found = [p for p in ROOT.iterdir() if p.is_file()] + [p for d in ("web", "data", "tools", "tests", "assets") for p in (ROOT / d).rglob("*") if p.is_file()]
    skip = {".png", ".ico", ".svg", ".exe", ".pyc"}
    return sorted(r for p in found if p.suffix not in skip and (r := p.relative_to(ROOT).as_posix()) not in listed)


def write():
    folder = ROOT / "md" / "source"
    folder.mkdir(parents=True, exist_ok=True)
    for name, text in pages().items():
        (folder / name).write_text(text, "utf-8", newline="\n")
    print(f"已寫入 {len(GROUPS)} 個 md")
    return check()


def check():
    bad = [f"沒有收錄 {f}，請加進 GROUPS" for f in missing()]
    for name, text in pages().items():
        p = ROOT / "md" / "source" / name
        if not p.is_file() or p.read_text("utf-8") != text:
            bad.append(f"過期 {name}，請執行 tools/md_source.py write")
    print("\n".join(bad) or "OK，md 和原始碼一致")
    return bool(bad)


def restore(target, md=None):
    md = Path(md) if md else next((d / "md" for d in (HERE, ROOT) if (d / "md" / "source").is_dir()), HERE)
    target = Path(target).resolve()
    if target.exists() and any(target.iterdir()):
        raise SystemExit(f"{target} 不是空的，沒有動作。")
    files = {}
    for page in sorted((md / "source").glob("*.md")):
        text = page.read_text("utf-8")
        found = BLOCK.findall(text)
        if len(found) != len(re.findall(r"^<!-- file: ", text, re.M)):
            raise SystemExit(f"{page.name} 有損壞的區塊，沒有動作。")
        for path, sha, tail, _, body in found:
            body += "" if tail else "\n"
            if digest(body) != sha:
                raise SystemExit(f"{path} 內容和雜湊不符，沒有動作。")
            if not (target / path).resolve().is_relative_to(target):
                raise SystemExit(f"路徑不合法：{path}")
            files[path] = body
    if not files:
        raise SystemExit(f"在 {md / 'source'} 找不到原始碼。")
    for path, body in files.items():
        p = target / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, "utf-8", newline="\r\n" if p.suffix == ".bat" else "\n")
    print(f"已還原 {len(files)} 個檔案到 {target}\n接著執行 setup.bat，再執行 .venv\\Scripts\\python tools\\make_icon.py 產生圖示。")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd, *rest = sys.argv[1:] or ["help"]
    if cmd == "write":
        sys.exit(write())
    if cmd == "check":
        sys.exit(check())
    if cmd == "restore" and rest:
        sys.exit(restore(*rest[:2]))
    sys.exit(__doc__)
