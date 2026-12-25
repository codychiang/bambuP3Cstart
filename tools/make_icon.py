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
