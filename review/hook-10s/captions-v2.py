# Renders the v2 caption cards as transparent PNGs with real Arabic shaping (raqm) — used by build-v2.sh.
import sys
from PIL import Image, ImageDraw, ImageFont, features
assert features.check("raqm"), "Pillow needs raqm for Arabic shaping"
out = sys.argv[1]
BOLD = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
CARDS = {
    "c1": ["اللمبة بعشرة جنيه…", "اللي ١٢ وات"],
    "c2": ["وفّرت فيها…", "ولا هتشتريها تاني؟"],
    "c3": ["قبل ما تشتري، بُصّ على", "بطاقة كفاءة الطاقة"],
}
def card(lines, size=84, pad=(44, 22), gap=14):
    f = ImageFont.truetype(BOLD, size)
    kw = dict(font=f, direction="rtl", language="ar", features=["-kern"] and None)
    kw.pop("features")
    boxes = [f.getbbox(l, direction="rtl", language="ar") for l in lines]
    ws = [b[2] - b[0] for b in boxes]; hs = [b[3] - b[1] for b in boxes]
    W = max(ws) + 2 * pad[0]
    lh = max(hs) + 2 * pad[1]
    H = lh * len(lines) + gap * (len(lines) - 1)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = 0
    for l, b, w in zip(lines, boxes, ws):
        x0 = (W - (w + 2 * pad[0])) // 2
        d.rounded_rectangle([x0, y, x0 + w + 2 * pad[0], y + lh], 16, fill=(0, 0, 0, 185))
        d.text((x0 + pad[0] - b[0], y + pad[1] - b[1]), l, fill="white", **kw)
        y += lh + gap
    return im
def tag():
    f = ImageFont.truetype(BOLD, 30)
    t = "نسخة مراجعة • غير للنشر"; b = f.getbbox(t, direction="rtl", language="ar")
    im = Image.new("RGBA", (b[2] - b[0] + 28, b[3] - b[1] + 20), (0, 0, 0, 150))
    ImageDraw.Draw(im).text((14 - b[0], 10 - b[1]), t, font=f, fill="white", direction="rtl", language="ar")
    return im
for k, v in CARDS.items(): card(v).save(f"{out}/{k}.png")
tag().save(f"{out}/tag.png")
