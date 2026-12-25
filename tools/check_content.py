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
