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
