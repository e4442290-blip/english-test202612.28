"""產生 PWA 所需圖示。用法：pip install pillow && python gen_icons.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont  # Pillow >= 10.1

OUT = Path(__file__).resolve().parent / "icons"
BASE = 1024                      # 先畫大圖再縮小，邊緣較平滑
TOP, BOTTOM = (79, 70, 229), (109, 40, 217)   # indigo-600 -> violet-700


def draw_icon(maskable=False, rounded=True):
    grad = Image.new("RGB", (1, BASE))
    for y in range(BASE):
        t = y / (BASE - 1)
        grad.putpixel((0, y), tuple(round(a + (b - a) * t) for a, b in zip(TOP, BOTTOM)))
    img = grad.resize((BASE, BASE)).convert("RGBA")

    # maskable 圖示的內容需留在中央安全區，避免被系統裁切
    s = 0.78 if maskable else 1.0
    c = BASE / 2
    P = lambda x, y: (c + (x - c) * s, c + (y - c) * s)
    d = ImageDraw.Draw(img)

    font = ImageFont.load_default(size=round(420 * s))
    d.text(P(512, 420), "152", font=font, fill="white", anchor="mm",
           stroke_width=round(12 * s), stroke_fill="white")

    # 下方綠色打勾膠囊，代表「已複習」
    d.rounded_rectangle([P(302, 650), P(722, 840)], radius=95 * s, fill=(52, 211, 153))
    pts = [P(432, 745), P(492, 800), P(600, 692)]
    w = round(44 * s)
    d.line(pts, fill="white", width=w, joint="curve")
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill="white")

    if rounded and not maskable:
        mask = Image.new("L", (BASE, BASE), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, BASE - 1, BASE - 1], radius=220, fill=255)
        img.putalpha(mask)
    return img


def save(name, size, **kw):
    draw_icon(**kw).resize((size, size), Image.LANCZOS).save(OUT / name)
    print("✓", name)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for n in (192, 512):
        save(f"icon-{n}.png", n)
        save(f"icon-maskable-{n}.png", n, maskable=True)
    save("apple-touch-icon.png", 180, rounded=False)   # iOS 會自行裁圓角
    save("favicon-32.png", 32)
