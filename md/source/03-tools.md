# 原始碼：維護工具

由 `tools/md_source.py write` 產生，不要手改。還原方法見 [md/README.md](../README.md)。

## tools/md_source.py

<!-- file: tools/md_source.py sha256=6da77640ffb382cf6c0394656b9df95f16837290f6b5c657ff7a720b6d5c2190 -->
````python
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
````

## tools/make_icon.py

<!-- file: tools/make_icon.py sha256=4aaa9683b0d016adfe85938f6a078616318a512e28c86d72e7dc5ccf756dab26 -->
````python
"""產生所有用途的圖示。圖形只定義一次，SVG、PNG、ICO 都由此輸出。

精靈  ：掛架上三個打印頭，中間橙色那個被取下。
打包工具：打印頭降進紙箱。
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ASSETS, WEB = ROOT / "assets", ROOT / "web" / "icons"
INK, CREAM, HOOK = "#20282C", "#EEF1F2", "#F47B20"
EDGE = "#5A6970"  # 細邊框，讓深色圖示在深色工作列上看得出輪廓
ICO_SIZES = (16, 20, 24, 32, 40, 48, 64, 96, 128, 256)


# 圖形：("r", x, y, 寬, 高, 圓角, 色) 或 ("p", 點列, 色)
def tool(x, y, w, h, color):
    """打印頭：圓角機身 + 梯形噴嘴，(x, y) 是左上角。"""
    n = w / 5
    return [("r", x, y, w, h, w * 0.2, color),
            ("p", [(x + n, y + h), (x + w - n, y + h), (x + w - 1.75 * n, y + h * 1.42), (x + 1.75 * n, y + h * 1.42)], color)]


def rack(side=CREAM, mid=HOOK):
    return [("r", 9, 13, 46, 6, 3, side), *tool(11, 23, 11, 15, side), *tool(42, 23, 11, 15, side), *tool(25.5, 29, 13, 17, mid)]


def box(tape=CREAM):
    return [*tool(25.5, 9, 13, 14, INK),
            ("p", [(7, 31), (19, 25), (24, 33), (12, 39)], INK), ("p", [(57, 31), (45, 25), (40, 33), (52, 39)], INK),
            ("r", 12, 36, 40, 20, 3, INK), ("r", 28.5, 36, 7, 20, 0, tape)]


BIG = {"app": [("r", 0, 0, 64, 64, 14, EDGE), ("r", 1.5, 1.5, 61, 61, 12.5, INK), *rack()], "packer": [("r", 0, 0, 64, 64, 14, HOOK), *box()]}

# 24 px 以下的簡化版，畫在 16 格上，邊緣對齊像素
SMALL = {
    "app": [("r", 0, 0, 16, 16, 3, INK), ("r", 2, 3, 12, 1, 0, CREAM),
            ("r", 2, 5, 3, 4, 0, CREAM), ("r", 3, 9, 1, 1, 0, CREAM), ("r", 11, 5, 3, 4, 0, CREAM), ("r", 12, 9, 1, 1, 0, CREAM),
            ("r", 6, 6, 4, 5, 0, HOOK), ("r", 7, 11, 2, 2, 0, HOOK)],
    "packer": [("r", 0, 0, 16, 16, 3, HOOK), ("r", 6, 2, 4, 4, 0, INK), ("r", 7, 6, 2, 1, 0, INK),
               ("r", 2, 8, 12, 6, 0, INK), ("r", 7, 8, 2, 6, 0, CREAM)],
}


def draw(shapes, size, grid=64, bg=None, snap=False):
    k = 8 if size <= 256 else 4
    s = size * k / grid
    im = Image.new("RGBA", (size * k, size * k), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    at = (lambda v: round(v * size / grid) * k) if snap else (lambda v: round(v * s))
    for sh in shapes:
        if sh[0] == "r":
            _, x, y, w, h, r, c = sh
            d.rounded_rectangle((at(x), at(y), at(x + w) - 1, at(y + h) - 1), r * s, fill=c)
        else:
            d.polygon([(px * s, py * s) for px, py in sh[1]], fill=sh[2])
    # 預乘透明度再縮小，邊緣才不會出現黑邊
    return im.convert("RGBa").resize((size, size), Image.BOX).convert("RGBA")


def render(name, size):
    if size <= 24:
        im = draw(SMALL[name], size, 16, snap=True)
        if name == "app":  # 外圈固定 1 px
            k, ring = 8, Image.new("RGBA", (size * 8, size * 8), (0, 0, 0, 0))
            ImageDraw.Draw(ring).rounded_rectangle((0, 0, size * k - 1, size * k - 1), 3 * size * k / 16, outline=EDGE, width=k)
            im.alpha_composite(ring.convert("RGBa").resize((size, size), Image.BOX).convert("RGBA"))
        return im
    return draw(BIG[name], size)


def scaled(shapes, k):
    """以中心縮放，給需要安全邊距的圖示用。"""
    f = lambda v: 32 + (v - 32) * k
    return [("r", f(s[1]), f(s[2]), s[3] * k, s[4] * k, s[5] * k, s[6]) if s[0] == "r"
            else ("p", [(f(x), f(y)) for x, y in s[1]], s[2]) for s in shapes]


def svg(shapes, box_="0 0 64 64"):
    n = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box_}">']
    for s in shapes:
        if s[0] == "r":
            out.append(f'<rect x="{n(s[1])}" y="{n(s[2])}" width="{n(s[3])}" height="{n(s[4])}" rx="{n(s[5])}" fill="{s[6]}"/>')
        else:
            out.append('<path d="M' + "L".join(f"{n(x)} {n(y)}" for x, y in s[1]) + f'z" fill="{s[2]}"/>')
    return "".join(out) + "</svg>\n"


def save_ico(name, path):
    ims = [render(name, n) for n in ICO_SIZES]
    ims[-1].save(path, sizes=[(n, n) for n in ICO_SIZES], append_images=ims[:-1])


def main():
    ASSETS.mkdir(exist_ok=True)
    WEB.mkdir(parents=True, exist_ok=True)
    png = ASSETS / "png"
    png.mkdir(exist_ok=True)
    for name in ("app", "packer"):
        save_ico(name, ASSETS / f"{name}.ico")
        (ASSETS / f"{name}.svg").write_text(svg(BIG[name]), "utf-8")
        for n in (*ICO_SIZES, 512, 1024):
            render(name, n).save(png / f"{name}-{n}.png")
    # 單色版：深色底用白，淺色底用黑
    for tag, c in (("white", "#FFFFFF"), ("black", "#000000")):
        mono = scaled(rack(c, c), 1.18)
        (ASSETS / f"app-mono-{tag}.svg").write_text(svg(mono), "utf-8")
        draw(mono, 256).save(png / f"app-mono-{tag}-256.png")
    # 網頁與安裝到主畫面
    save_ico("app", WEB / "favicon.ico")
    (WEB / "icon.svg").write_text(svg(BIG["app"]), "utf-8")
    for n in (192, 512):
        render("app", n).save(WEB / f"icon-{n}.png")
    draw(rack(), 180, bg=INK).convert("RGB").save(WEB / "apple-touch-icon.png")  # iOS 自己會切圓角
    draw(scaled(rack(), 0.8), 512, bg=INK).convert("RGB").save(WEB / "maskable-512.png")  # Android 會裁成圓形等形狀


if __name__ == "__main__":
    main()
````

## tools/check_content.py

<!-- file: tools/check_content.py sha256=ef7488df21b109774928d96493c7879913d0e486f364f6b319fa9dab4cff22b2 -->
````python
"""檢查內容檔：來源代號、必要欄位、簡體字，以及圖片與連結是否還活著。

python tools/check_content.py            只做離線檢查
python tools/check_content.py --online   加上網路檢查（平行，約 1 分鐘內）
"""
import json
import re
import ssl
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding="utf-8")
raw = (ROOT / "data/guide.json").read_text("utf-8")
G = json.loads(raw)
errors, warns = [], []

ids, imgs, used = set(), set(), set()
for flow in G["setup"] + G["ops"]:
    used.update(flow["videos"])
    for s in flow["steps"]:
        if s["id"] in ids:
            errors.append(f"步驟代號重複 {s['id']}")
        ids.add(s["id"])
        for key in ("title", "goal", "do", "src"):
            if not s.get(key):
                errors.append(f"{s['id']} 缺 {key}")
        used.update(s["src"])
        for lvl, _ in s.get("notes", []):
            if lvl not in ("stop", "care", "tip"):
                errors.append(f"{s['id']} 提示等級錯誤 {lvl}")
        for ref, cap in s.get("img", []):
            base, name = ref.split("/", 1)
            imgs.add(G["imgBase"][base] + name)
            if not cap:
                errors.append(f"{s['id']} 圖片缺說明 {ref}")
for t in G["trouble"]:
    used.update(t["src"])
errors += [f"來源代號不存在 {u}" for u in used - set(G["sources"])]
SIMPLIFIED = "进热头开关马达这个们为应对线从时间还没么图码张长换钉块动轴紧灯门调压电网络连设备选择输错误确认检测试运拧装预览档颜喷压题"
errors += [f"疑似簡體字 {c}" for c in sorted(set(SIMPLIFIED) - set("么")) if c in raw]
COLORS = json.loads((ROOT / "data/colors.json").read_text("utf-8"))["items"]
have = {c["id"] for c in COLORS}
EXTRA = json.loads((ROOT / "data/colors_shop.json").read_text("utf-8"))
warns += [f"官方檔已收錄，可從 colors_shop.json 刪掉 {c['id']}" for c in EXTRA if c["id"] in have]
COLORS += [c for c in EXTRA if c["id"] not in have]
if len({c["id"] for c in COLORS}) != len(COLORS):
    errors.append("顏色代號重複")
for c in COLORS:
    if not (c["zh"] and (c["en"] or c.get("shop")) and c["hex"] and all(re.fullmatch(r"#[0-9A-F]{8}", x) for x in c["hex"])):
        errors.append(f"顏色資料不完整 {c['id']}")
SITES = json.loads((ROOT / "data/sites.json").read_text("utf-8"))
SITE_URLS = [u for g in SITES["groups"] for s in g["items"] for _, u in s["links"]]
errors += [f"網站重複 {u}" for u in set(SITE_URLS) if SITE_URLS.count(u) > 1]
errors += [f"網址不是 https {u}" for u in SITE_URLS if not u.startswith("https://")]
print(f"網站 {sum(len(g['items']) for g in SITES['groups'])}、連結 {len(SITE_URLS)}")
ALIAS = json.loads((ROOT / "data/color_aliases.json").read_text("utf-8"))
official = {c["id"]: c["zh"] for c in COLORS}
core = lambda t: t.removesuffix("色")
if len({a["id"] for a in ALIAS}) != len(ALIAS):
    errors.append("別名表色號重複")
for a in ALIAS:
    names = [a["zh"], *a["alias"]]
    if a["id"] not in official:
        errors.append(f"別名表的色號不在官方檔 {a['id']}")
    elif not any(core(n) in official[a["id"]] for n in names):
        errors.append(f"別名表漏了官方名 {a['id']} {official[a['id']]}")
    if not a["alias"] or len(set(names)) != len(names):
        errors.append(f"別名空白或重複 {a['id']}")
    errors += [f"別名來源不存在 {a['id']} {s}" for s in a["src"] if s not in G["sources"]]
print(f"顏色 {len(COLORS)}、有別名 {len(ALIAS)}")
print(f"步驟 {len(ids)}、圖片 {len(imgs)}、來源 {len(G['sources'])}、排解 {len(G['trouble'])}")


def probe(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Range": "bytes=0-0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return url, r.status
    except urllib.error.HTTPError as e:
        return url, e.code
    except urllib.error.URLError as e:
        # 網站憑證格式不合 Python 的嚴格檢查，瀏覽器仍可開
        return url, "憑證" if isinstance(e.reason, ssl.SSLCertVerificationError) else type(e).__name__
    except Exception as e:
        return url, type(e).__name__


if "--online" in sys.argv:
    with ThreadPoolExecutor(20) as pool:
        for url, code in pool.map(probe, sorted(imgs) + [s["u"] for s in G["sources"].values()] + SITE_URLS):
            if code in (200, 206):
                continue
            # 403/412/429/444/468 多半是網站擋程式，不代表連結失效，需人工用瀏覽器確認
            (warns if code in ("憑證", 403, 412, 429, 444, 468) else errors).append(f"{code} {url}")

for w in warns:
    print("待人工確認", w)
for e in errors:
    print("錯誤", e)
print("OK" if not errors else "FAILED")
sys.exit(bool(errors))
````

## tools/update_colors.py

<!-- file: tools/update_colors.py sha256=213e9ec0fc010604636790895fd5142c54acd1e00ee3e741568c03b52e78c91d -->
````python
"""從 Bambu Studio 官方開源專案更新 data/colors.json（顏色名稱、色號、HEX）。

python tools/update_colors.py
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

from zhconv import convert

PATH = "resources/profiles/BBL/filament/filaments_color_codes.json"
RAW = f"https://raw.githubusercontent.com/bambulab/BambuStudio/master/{PATH}"
LOG = f"https://api.github.com/repos/bambulab/BambuStudio/commits?path={PATH}&per_page=1"
KIND = {"单色": "solid", "渐变色": "gradient", "多拼色": "multi"}
OUT = Path(__file__).resolve().parent.parent / "data" / "colors.json"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "color-updater"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rows = []
    for x in get(RAW)["data"]:
        hexes = [h.upper() for h in x["fila_color"]]
        if not hexes or not all(re.fullmatch(r"#[0-9A-F]{8}", h) for h in hexes):
            raise SystemExit(f"色碼格式不對，沒有更新：{x}")
        name = x["fila_color_name"]
        rows.append({"id": x["fila_color_code"], "type": x["fila_type"], "zh": convert(name["zh"], "zh-tw").replace("巖", "岩"),
                     "en": name["en"], "code": x["color_code"], "kind": KIND[x["fila_color_type"]], "hex": hexes})
    if len(rows) < 100:
        raise SystemExit("資料筆數異常，沒有更新。")
    date = get(LOG)[0]["commit"]["committer"]["date"][:10]
    body = ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows)
    OUT.write_text(f'{{"date": "{date}", "items": [\n{body}\n]}}\n', "utf-8")
    print(f"已更新 {len(rows)} 種顏色，官方檔案日期 {date}")


if __name__ == "__main__":
    main()
````
