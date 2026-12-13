# Renders the picture for 5.00–50.00 s of the 50-second review reel as raw RGB frames on stdout (24 fps, 1080x1920).
# Sources: the original label photo, the original EOS logo, and a real capture of the EOS product page (page.png).
# Graphics are simple drawn illustrations; no frames from the old reference videos are used.
# Usage: python3 render_frames.py <repo_root> <page.png> | ffmpeg -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - ...
import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT, PAGE = sys.argv[1], sys.argv[2]
FPS, W, H = 24, 1080, 1920
T0, T1 = 5.0, 50.0

# ---------- palette / fonts ----------
BG = (238, 243, 248); VIEW_BG = (221, 230, 239); NAVY = (11, 37, 69); AMBER = (255, 159, 28)
GREEN = (22, 150, 80); RED = (214, 64, 52); WHITE = (255, 255, 255)
NOTO = "/usr/share/fonts/truetype/noto/"
def font(name, size): return ImageFont.truetype(NOTO + name, size)
F_HEAD = font("NotoSansArabic-Bold.ttf", 50)
F_SUB = font("NotoSansArabic-Bold.ttf", 50)
F_TAG = font("NotoSansArabic-Bold.ttf", 30)
F_GFX = font("NotoSansArabic-Bold.ttf", 44)
F_GFX_S = font("NotoSansArabic-Bold.ttf", 36)
F_ORG = font("NotoSansArabic-Bold.ttf", 44)
F_VERB = font("NotoSansArabic-Bold.ttf", 48)
F_URL = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)
AR = dict(direction="rtl", language="ar")

def tsize(d, text, f):
    b = d.textbbox((0, 0), text, font=f, **AR); return b, b[2] - b[0], b[3] - b[1]
def text_at(d, xy, text, f, fill, anchor="c"):
    b, w, h = tsize(d, text, f)
    x, y = xy
    if anchor == "c": x -= w / 2
    elif anchor == "r": x -= w
    d.text((x - b[0], y - h / 2 - b[1]), text, font=f, fill=fill, **AR)

def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u

# ---------- layout ----------
BAND = (0, 280); VIEW = (280, 1480); SUBY = 1640
VW, VH = W, VIEW[1] - VIEW[0]

# ---------- assets ----------
label = Image.open(ROOT + "/Screenshot_2026-12-13-13-46-53-819_cn.wps.moffice_eng~2.jpg").convert("RGB")
LW, LH = label.size  # 544x1090
FUP, PAD = 4, 1400
big = Image.new("RGB", (LW * FUP + 2 * PAD, LH * FUP + 2 * PAD), VIEW_BG)
shadow = Image.new("L", big.size, 0)
ImageDraw.Draw(shadow).rectangle([PAD + 10, PAD + 18, PAD + LW * FUP + 10, PAD + LH * FUP + 18], fill=110)
shadow = shadow.filter(ImageFilter.GaussianBlur(28))
big.paste((150, 165, 185), (0, 0), shadow)
big.paste(label.resize((LW * FUP, LH * FUP), Image.LANCZOS), (PAD, PAD))

logo = Image.open(ROOT + "/assets/branding/48774(1).png").convert("RGB")
def logo_sized(s): return logo.resize((s, s), Image.LANCZOS)
LOGO_S = logo_sized(170); LOGO_L = logo_sized(230)

page = Image.open(PAGE).convert("RGB")  # 1080 px wide capture (432 css px @2.5)

# label regions in original label pixels (x0,y0,x1,y1)
R_INDICATOR = (305, 318, 512, 384)
R_GRADE_ROW = (40, 316, 512, 388)
R_EC_BLOCK = (30, 948, 512, 1050)
R_EC_1000 = (270, 1010, 512, 1050)
R_QR = (360, 36, 502, 175)
R_MODEL = (70, 226, 255, 262)
# page regions in capture pixels
P_BRAND = (430, 3212, 1005, 3280)
P_MODEL = (590, 3340, 1005, 3410)
PAGE_BOTTOM_LIMIT = 3450  # never show the page's own consumption line (starts ~3475)

# ---------- views ----------
def card_view(cx, cy, hv, boxes=(), ripple=None):
    """cx,cy,hv in label px; boxes=[(rect, alpha)]; ripple=(x,y,phase)"""
    wv = hv * VW / VH
    x0 = (cx - wv / 2) * FUP + PAD; y0 = (cy - hv / 2) * FUP + PAD
    img = big.resize((VW, VH), Image.BICUBIC, box=(x0, y0, x0 + wv * FUP, y0 + hv * FUP))
    sc = VW / wv
    def m(x, y): return ((x - (cx - wv / 2)) * sc, (y - (cy - hv / 2)) * sc)
    if boxes or ripple:
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for r, a in boxes:
            if a <= 0: continue
            p0 = m(r[0], r[1]); p1 = m(r[2], r[3])
            d.rounded_rectangle([p0[0] - 10, p0[1] - 10, p1[0] + 10, p1[1] + 10], 18, outline=AMBER + (int(255 * a),), width=9)
        if ripple:
            rx, ry, ph = ripple; c = m(rx, ry)
            for k in range(2):
                q = ph - k * 0.35
                if 0 <= q <= 1:
                    rad = 30 + 170 * q
                    d.ellipse([c[0] - rad, c[1] - rad, c[0] + rad, c[1] + rad], outline=AMBER + (int(255 * (1 - q)),), width=10)
            if ph < 0.5:
                d.ellipse([c[0] - 34, c[1] - 34, c[0] + 34, c[1] + 34], fill=(255, 255, 255, 150), outline=NAVY + (200,), width=4)
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    return img

def page_view(top, boxes=()):
    bar = 64
    img = Image.new("RGB", (VW, VH), VIEW_BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, VW, bar], fill=(250, 251, 253)); d.line([0, bar, VW, bar], fill=(200, 208, 218), width=2)
    url = "eos.org.eg/ar/EnergyEfficiency/productDetails/7839"
    d.text((36, 18), url, font=F_URL, fill=(60, 70, 85))
    top = min(top, PAGE_BOTTOM_LIMIT - (VH - bar))
    img.paste(page.crop((0, int(top), VW, int(top) + VH - bar)), (0, bar))
    if boxes:
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(ov)
        for r, a in boxes:
            if a <= 0: continue
            dd.rounded_rectangle([r[0] - 8, r[1] - top + bar - 8, r[2] + 8, r[3] - top + bar + 8], 16, outline=AMBER + (int(255 * a),), width=8)
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    return img

# ---------- drawn illustrations ----------
_GLOW = {}
def glow_layer(s):
    if s not in _GLOW:
        g = Image.new("RGBA", (int(s * 4), int(s * 4)), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([s * 1.1, s * 1.1, s * 2.9, s * 2.9], fill=(255, 210, 90, 200))
        _GLOW[s] = g.filter(ImageFilter.GaussianBlur(s * 0.45))
    return _GLOW[s]

def bulb(d, cx, cy, s, lit, glow_alpha=1.0):
    if lit:
        g = glow_layer(s)
        if glow_alpha < 1: g = g.copy(); g.putalpha(g.getchannel("A").point(lambda v: int(v * glow_alpha)))
        d._image.alpha_composite(g, (int(cx - s * 2), int(cy - s * 2)))
    d.ellipse([cx - s * 0.5, cy - s * 0.5, cx + s * 0.5, cy + s * 0.5], fill=(255, 244, 200, 255) if lit else (245, 245, 245, 255), outline=(150, 150, 150, 255), width=3)
    d.rectangle([cx - s * 0.2, cy + s * 0.42, cx + s * 0.2, cy + s * 0.72], fill=(170, 170, 175, 255))
    for k in range(3):
        y = cy + s * (0.48 + 0.08 * k); d.line([cx - s * 0.2, y, cx + s * 0.2, y], fill=(120, 120, 125, 255), width=3)

def gfx_lamps(t):  # 11–20
    img = Image.new("RGBA", (VW, VH), VIEW_BG + (255,)); d = ImageDraw.Draw(img, "RGBA")
    xs = (300, 780)
    for i, x in enumerate(xs):
        # identical room surfaces, identical light pools
        d.rectangle([x - 200, 560, x + 200, 600], fill=(196, 170, 140, 255))
        d.polygon([(x - 40, 230), (x + 40, 230), (x + 190, 560), (x - 190, 560)], fill=(255, 226, 130, 70))
        d.ellipse([x - 190, 540, x + 190, 580], fill=(255, 226, 130, 120))
        d.line([x, 0, x, 130], fill=(90, 90, 95, 255), width=5)
        bulb(d, x, 190, 110, True)
        text_at(d, (x, 650), "اللمبة " + ("١" if i == 0 else "٢"), F_GFX, NAVY)
    # phase 2: same light amount (lumen)
    a2 = ease((t - 12.6) / 0.5)
    if a2 > 0:
        A = int(255 * a2)
        for x in xs:
            d.rounded_rectangle([x - 190, 720, x + 190, 790], 16, fill=(255, 255, 255, A))
            d.rounded_rectangle([x - 175, 742, x + 175, 768], 10, fill=(255, 200, 60, A))
        d.rectangle([515, 738, 565, 746], fill=NAVY + (A,)); d.rectangle([515, 762, 565, 770], fill=NAVY + (A,))
        text_at(d, (540, 850), "كمية النور: لومن", F_GFX, NAVY + (A,))
    # phase 3: compare consumption — one lower
    a3 = ease((t - 17.35) / 0.5)
    if a3 > 0:
        A = int(255 * a3)
        grow = ease((t - 17.35) / 1.2)
        text_at(d, (540, 950), "الاستهلاك", F_GFX, NAVY + (A,))
        for x, frac, col in ((300, 0.95, RED), (780, 0.45, GREEN)):
            d.rounded_rectangle([x - 190, 1010, x + 190, 1070], 14, fill=(255, 255, 255, A))
            d.rounded_rectangle([x + 175 - 350 * frac * grow, 1024, x + 175, 1056], 10, fill=col + (A,))
        text_at(d, (780, 1130), "استهلاك أقل", F_GFX, GREEN + (A,))
    return img.convert("RGB")

def gfx_lab(t):  # 38–45, simplified illustration
    img = Image.new("RGBA", (VW, VH), VIEW_BG + (255,)); d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([340, 40, 740, 110], 20, fill=NAVY + (255,))
    text_at(d, (540, 75), "توضيح مبسّط", F_GFX_S, WHITE)
    second = t >= 40.95
    if second:
        bulb(d, 330, 420, 150, True)
        d.line([330, 520, 330, 640, 700, 640, 700, 560], fill=(70, 70, 75, 255), width=7, joint="curve")
        d.rounded_rectangle([560, 330, 900, 560], 24, fill=(45, 55, 70, 255))
        d.rounded_rectangle([590, 360, 870, 470], 12, fill=(160, 220, 170, 255))
        text_at(d, (730, 415), "وات", F_HEAD, NAVY)
        text_at(d, (730, 515), "عداد القدرة", F_GFX_S, WHITE)
        text_at(d, (540, 790), "وبنقيس اللمبة بتسحب", F_GFX, NAVY)
        text_at(d, (540, 860), "كهربا قد إيه", F_GFX, NAVY)
    else:
        d.ellipse([170, 190, 650, 670], fill=(245, 247, 250, 255), outline=(140, 150, 165, 255), width=10)
        bulb(d, 410, 430, 130, True, 0.8)
        d.rectangle([590, 405, 650, 455], fill=(60, 70, 85, 255))
        d.line([650, 430, 720, 430], fill=(70, 70, 75, 255), width=7)
        d.rounded_rectangle([720, 330, 980, 530], 24, fill=(45, 55, 70, 255))
        d.rounded_rectangle([745, 360, 955, 450], 12, fill=(255, 226, 140, 255))
        text_at(d, (850, 405), "لومن", F_HEAD, NAVY)
        text_at(d, (850, 495), "مقياس الضوء", F_TAG, WHITE)
        text_at(d, (540, 790), "بنقيس اللمبة بتطلّع", F_GFX, NAVY)
        text_at(d, (540, 860), "نور قد إيه", F_GFX, NAVY)
    text_at(d, (540, 1020), "حسب المواصفات القياسية", F_GFX_S, (70, 85, 105))
    return img.convert("RGB")

# ---------- captions ----------
# (start, end, text, needs_recording)
SUBS = [  # text as spoken in assets/voiceover/vo-0X.wav
    (5.25, 7.15, "اللمبة طفت؟ هتشتري غيرها؟", False),
    (7.15, 11.0, "قبل ما تشتري، دوّر على بطاقة كفاءة الطاقة.", False),
    (11.0, 15.2, "عايز نفس النور؟ اللومن بيقولك اللمبة بتنوّر قد إيه.", False),
    (15.2, 20.0, "ولو اللمبتين بيدّوك نفس النور، قارن استهلاك الكهربا.", False),
    (20.0, 24.1, "البطاقة بتورّيك درجة كفاءة اللمبة.", False),
    (24.1, 29.0, "وهنا استهلاك الكهربا لكل ١٠٠٠ ساعة تشغيل.", False),
    (29.0, 31.9, "امسح الكود بالموبايل، لما صفحة الهيئة تفتح،", False),
    (31.9, 38.0, "طابق الماركة ورقم الموديل مع اللي مكتوب على العلبة.", False),
    (38.0, 45.0, "في معمل الهيئة بنقيس اللمبة بتطلّع نور قد إيه، وبتسحب كهربا قد إيه، حسب المواصفات القياسية.", False),
    (45.0, 50.0, "قبل ما تدفع: قارن النور، شوف البطاقة، واتأكد من الموديل.", False),
]
HEADS = [(5.25, 11.0, "بصّ على بطاقة كفاءة الطاقة"), (11.0, 20.0, "نفس النور؟ قارن الاستهلاك"),
         (20.0, 29.0, "قارن الاستهلاك عند نفس كمية النور"), (29.0, 38.0, "امسح الكود، وطابق الموديل"),
         (38.0, 45.0, "الكفاءة بتتقاس في المعمل")]

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(" "), [], ""
    for w_ in words:
        cand = (cur + " " + w_).strip()
        if tsize(d, cand, f)[1] <= maxw or not cur: cur = cand
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines

def draw_sub(img, text, rec):
    d = ImageDraw.Draw(img, "RGBA")
    lines = wrap(d, text, F_SUB, 940)
    lh = 76; y = SUBY - (len(lines) * lh) / 2
    for ln in lines:
        _, w_, _ = tsize(d, ln, F_SUB)
        box = [540 - w_ / 2 - 26, y - 4, 540 + w_ / 2 + 26, y + lh - 8]
        d.rounded_rectangle(box, 14, fill=(11, 37, 69, 230), outline=AMBER + (255,) if rec else None, width=4 if rec else 0)
        text_at(d, (540, y + lh / 2 - 6), ln, F_SUB, WHITE)
        y += lh
    if rec:
        tag = "نسخة مراجعة: الجملة دي محتاجة تسجيل صوت مصري"
        _, w_, _ = tsize(d, tag, F_TAG)
        ty = SUBY - (len(lines) * lh) / 2 - 52
        d.rounded_rectangle([540 - w_ / 2 - 16, ty - 22, 540 + w_ / 2 + 16, ty + 24], 10, fill=AMBER + (255,))
        text_at(d, (540, ty), tag, F_TAG, NAVY)

def draw_band(img, head):
    d = ImageDraw.Draw(img)
    img.paste(LOGO_S, (W - 60 - 170, 55))
    if head:
        f = F_HEAD; size = 50
        while tsize(d, head, f)[1] > 760 and size > 30: size -= 2; f = font("NotoSansArabic-Bold.ttf", size)
        text_at(d, (W - 60 - 170 - 36, 140), head, f, NAVY, anchor="r")

# ---------- timeline ----------
def view_at(t):
    if t < 11.0:  # card full -> grade row, highlight indicator
        u = ease((t - 5.6) / 3.4)
        hv = lerp(LH * 1.08, 620, u); cx = lerp(LW / 2, 276, u); cy = lerp(LH / 2, 352, u)
        return card_view(cx, cy, hv, [(R_INDICATOR, ease((t - 9.0) / 0.4))])
    if t < 20.0: return gfx_lamps(t)
    if t < 24.2:  # grade highlighted on the card
        u = ease((t - 20.0) / 1.6)
        hv = lerp(LH * 1.08, 620, u); cx = lerp(LW / 2, 276, u); cy = lerp(LH / 2, 352, u)
        return card_view(cx, cy, hv, [(R_INDICATOR, ease((t - 21.2) / 0.4))])
    if t < 25.45:  # consumption block («وهنا استهلاك الكهربا»)
        return card_view(271, 1000, 560, [(R_EC_BLOCK, ease((t - 24.35) / 0.4))])
    if t < 29.0:  # cut closer on "per 1000 h"
        u = ease((t - 25.45) / 1.2)
        return card_view(lerp(392, 390, u), 1028, lerp(300, 280, u), [(R_EC_1000, ease((t - 25.6) / 0.4))])
    if t < 30.9:  # zoom to the original QR, tap («امسح الكود»)
        u = ease((t - 29.0) / 0.8)
        hv = lerp(LH * 1.08, 300, u); cx = lerp(LW / 2, 431, u); cy = lerp(LH / 2, 140, u)
        ph = (t - 29.85) / 0.9
        return card_view(cx, cy, hv, ripple=(431, 105, ph) if 0 <= ph <= 1.3 else None)
    if t < 38.0:  # real capture of the EOS product page, scroll to brand/model
        u = ease((t - 30.95) / 1.3)
        top = lerp(0, PAGE_BOTTOM_LIMIT - (VH - 64), u)
        return page_view(top, [(P_BRAND, ease((t - 32.3) / 0.35)), (P_MODEL, ease((t - 33.1) / 0.35))])
    if t < 45.0: return gfx_lab(t)
    return None

def end_frame(t):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img, "RGBA")
    img.paste(LOGO_L, ((W - 230) // 2, 70))
    text_at(d, (540, 360), "الهيئة المصرية العامة للمواصفات والجودة", F_ORG, NAVY)
    ch = 900; cw = int(ch * LW / LH)
    card = label.resize((cw, ch), Image.LANCZOS)
    cx0, cy0 = 50, 460
    d.rectangle([cx0 + 8, cy0 + 12, cx0 + cw + 8, cy0 + ch + 12], fill=(160, 172, 190, 160))
    img.paste(card, (cx0, cy0))
    verbs = ["قارن النور", "شوف البطاقة", "اتأكد من الموديل"]
    for i, v in enumerate(verbs):
        a = ease((t - (46.25, 47.2, 48.3)[i]) / 0.3)
        if a <= 0: continue
        A = int(255 * a); y = 560 + i * 250
        d.rounded_rectangle([540, y - 75, 1040, y + 75], 26, fill=NAVY + (A,))
        num = "١٢٣"[i]
        d.ellipse([962, y - 32, 1026, y + 32], fill=AMBER + (A,))
        text_at(d, (994, y), num, F_GFX_S, NAVY + (A,))
        text_at(d, (940, y), v, F_VERB, WHITE + (A,), anchor="r")
    return img

def frame(t):
    if t >= 45.0:
        img = end_frame(t)
    else:
        img = Image.new("RGB", (W, H), BG)
        img.paste(view_at(t), (0, VIEW[0]))
        head = next((h for a, b, h in HEADS if a <= t < b), None)
        draw_band(img, head)
    s = next(((tx, r) for a, b, tx, r in SUBS if a <= t < b), None)
    if s: draw_sub(img, *s)
    return img

if __name__ == "__main__":
    out = sys.stdout.buffer
    n0, n1 = round(T0 * FPS), round(T1 * FPS)
    only = [float(x) for x in sys.argv[3:]]
    if only:  # preview stills: render_frames.py root page t1 t2 ... -> preview_<t>.png
        for t in only: frame(t).save(f"preview_{t:05.2f}.png")
        sys.exit()
    for n in range(n0, n1):
        t = n / FPS
        if t < 5.25: out.write(Image.new("RGB", (W, H), (0, 0, 0)).tobytes())  # brief black after the burn-out
        else: out.write(frame(t).tobytes())
