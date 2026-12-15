# V2 edit (CLAUDE-EDIT-V2.md): renders the picture for 4.50–50.00 s as raw RGB frames on stdout (24 fps, 1080x1920).
# 0–4.50 s is the original hook footage (assets/new-footage/hook.mp4), cut in build-v2.sh.
# Sources used here: the original label photo, the two original logos, a real capture of the EOS product page,
# and drawn motion graphics (cutaway bulbs, lamp comparison, lab meters) that are labelled as illustrations.
# Usage: python3 render_v2.py <repo_root> <page.png> <hook_last_frame.png> [t1 t2 ... -> preview PNGs]
import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

ROOT, PAGE, HOOK_LAST = sys.argv[1], sys.argv[2], sys.argv[3]
FPS, W, H = 24, 1080, 1920
T0, T1 = 4.5, 50.0

# ---------------- timing (seconds, output timeline) ----------------
# VO placements (must match build-v2.sh). Word offsets were measured on the recordings.
VO = {"01": 4.95, "07": 7.05, "02": 11.75, "03": 15.35, "08": 20.30, "04": 23.40, "09": 28.50, "05": 35.80, "06": 43.00}
W_LUMEN   = VO["02"] + 1.36   # «اللومن»
W_COMPARE = VO["03"] + 2.02   # «قارن»
W_GRADE   = VO["08"] + 1.00   # «درجة»
W_EC      = VO["04"] + 0.00   # «وهنا استهلاك»
W_1000    = VO["04"] + 1.32   # «لكل ١٠٠٠ ساعة»
W_SCAN    = VO["09"] + 0.00   # «امسح الكود»
W_OPEN    = VO["09"] + 1.22   # «لما صفحة الهيئة تفتح»
W_BRAND   = VO["09"] + 2.94   # «الماركة»
W_MODEL   = VO["09"] + 3.72   # «ورقم الموديل»
W_LIGHT   = VO["05"] + 1.62   # «بتطلّع نور»
W_POWER   = VO["05"] + 2.62   # «وبتسحب كهربا»
W_STD     = VO["05"] + 4.06   # «حسب المواصفات القياسية»
W_V1, W_V2, W_V3 = VO["06"] + 1.02, VO["06"] + 1.98, VO["06"] + 3.08  # قارن النور / شوف البطاقة / واتأكد من الموديل

BLOOM = (4.50, 4.68)          # existing white flash blooms, then the cutaway resolves from white
CUT = (4.68, 6.40)            # burned vs intact cutaway (illustration)
WIPE = (6.05, 6.42)           # intact bulb's circle opens onto the card
S_CARD1 = (6.40, 11.40)
S_LAMPS = (11.40, 19.90)
S_GRADE = (19.90, 23.40)
S_EC = (23.40, 27.60)
S_QR = (27.60, W_OPEN)
S_PAGE = (W_OPEN, 35.30)
S_LAB = (35.30, 42.50)
S_END = (42.50, 50.0)

# ---------------- palette / fonts ----------------
BG = (238, 243, 248); VIEW_BG = (221, 230, 239); NAVY = (11, 37, 69); AMBER = (255, 159, 28)
GREEN = (22, 150, 80); RED = (214, 64, 52); WHITE = (255, 255, 255); DARK = (9, 20, 36)
NOTO = "/usr/share/fonts/truetype/noto/"
_FC = {}
def font(size, bold=True):
    k = (size, bold)
    if k not in _FC: _FC[k] = ImageFont.truetype(NOTO + ("NotoSansArabic-Bold.ttf" if bold else "NotoSansArabic-Regular.ttf"), size)
    return _FC[k]
F_URL = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)
AR = dict(direction="rtl", language="ar")

def tsize(d, text, f):
    b = d.textbbox((0, 0), text, font=f, **AR); return b, b[2] - b[0], b[3] - b[1]
def text_at(d, xy, text, f, fill, anchor="c"):
    b, w, h = tsize(d, text, f); x, y = xy
    if anchor == "c": x -= w / 2
    elif anchor == "r": x -= w
    d.text((x - b[0], y - h / 2 - b[1]), text, font=f, fill=fill, **AR)

def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def back(u):  # ease-out with slight overshoot
    u = clamp(u); c = 1.6; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
def lerp(a, b, u): return a + (b - a) * u

# ---------------- layout ----------------
VIEW = (280, 1440); VW, VH = W, VIEW[1] - VIEW[0]; SUBY = 1560; SUB_MAXW = 800

# ---------------- assets ----------------
label = Image.open(ROOT + "/Screenshot_2026-12-13-13-46-53-819_cn.wps.moffice_eng~2.jpg").convert("RGB")
LW, LH = label.size
FUP, PAD = 4, 1400
big = Image.new("RGB", (LW * FUP + 2 * PAD, LH * FUP + 2 * PAD), VIEW_BG)
_sh = Image.new("L", big.size, 0)
ImageDraw.Draw(_sh).rectangle([PAD + 10, PAD + 18, PAD + LW * FUP + 10, PAD + LH * FUP + 18], fill=110)
big.paste((150, 165, 185), (0, 0), _sh.filter(ImageFilter.GaussianBlur(28)))
big.paste(label.resize((LW * FUP, LH * FUP), Image.LANCZOS), (PAD, PAD))

eos_logo = Image.open(ROOT + "/assets/branding/48774(1).png").convert("RGB")
min_logo = Image.open(ROOT + "/assets/branding/52986.jpg").convert("RGB")
LOGO_SMALL = eos_logo.resize((150, 150), Image.LANCZOS)
page = Image.open(PAGE).convert("RGB")
hook_last = Image.open(HOOK_LAST).convert("RGB")

R_INDICATOR = (305, 318, 512, 384); R_ROW = (40, 316, 512, 388)
R_EC_BLOCK = (30, 948, 512, 1050); R_EC_1000 = (270, 1010, 512, 1050)
R_QR = (360, 36, 502, 175); R_MODEL = (70, 226, 255, 262)
P_BRAND = (430, 3212, 1005, 3280); P_MODEL = (590, 3340, 1005, 3410)
PAGE_BOTTOM_LIMIT = 3450  # never show the page's own consumption line (starts ~3475)
PAGE_TOP_FINAL = PAGE_BOTTOM_LIMIT - (VH - 64)

# ---------------- card camera ----------------
def card_view(cx, cy, hv, boxes=(), spot=None, spot_a=0.0, scan=None, brackets=0.0, ripple=None):
    wv = hv * VW / VH
    x0 = (cx - wv / 2) * FUP + PAD; y0 = (cy - hv / 2) * FUP + PAD
    img = big.resize((VW, VH), Image.BICUBIC, box=(x0, y0, x0 + wv * FUP, y0 + hv * FUP)).convert("RGBA")
    sc = VW / wv
    def m(x, y): return ((x - (cx - wv / 2)) * sc, (y - (cy - hv / 2)) * sc)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if spot and spot_a > 0:  # isolate one region: dim everything else
        mask = Image.new("L", img.size, int(150 * spot_a)); md = ImageDraw.Draw(mask)
        p0, p1 = m(spot[0], spot[1]), m(spot[2], spot[3])
        md.rounded_rectangle([p0[0] - 14, p0[1] - 14, p1[0] + 14, p1[1] + 14], 20, fill=0)
        img = Image.composite(Image.new("RGBA", img.size, (9, 20, 36, 255)), img, mask.filter(ImageFilter.GaussianBlur(6)))
    for r, a in boxes:
        if a <= 0: continue
        p0, p1 = m(r[0], r[1]), m(r[2], r[3])
        d.rounded_rectangle([p0[0] - 10, p0[1] - 10, p1[0] + 10, p1[1] + 10], 18, outline=AMBER + (int(255 * a),), width=9)
    if brackets > 0:
        p0, p1 = m(R_QR[0] - 6, R_QR[1] - 6), m(R_QR[2] + 6, R_QR[3] + 6); L = 70; A = int(255 * brackets)
        for (x, y, sx, sy) in ((p0[0], p0[1], 1, 1), (p1[0], p0[1], -1, 1), (p0[0], p1[1], 1, -1), (p1[0], p1[1], -1, -1)):
            d.line([x, y, x + sx * L, y], fill=AMBER + (A,), width=10); d.line([x, y, x, y + sy * L], fill=AMBER + (A,), width=10)
    if scan is not None and 0 <= scan <= 1:
        p0, p1 = m(R_QR[0], R_QR[1]), m(R_QR[2], R_QR[3]); y = lerp(p0[1], p1[1], scan)
        for k in range(14):
            d.line([p0[0], y - k * 3, p1[0], y - k * 3], fill=(255, 190, 60, int(120 * (1 - k / 14))), width=3)
        d.line([p0[0] - 10, y, p1[0] + 10, y], fill=AMBER + (255,), width=6)
    if ripple:
        rx, ry, ph = ripple; c = m(rx, ry)
        for k in range(2):
            q = ph - k * 0.3
            if 0 <= q <= 1:
                rad = 30 + 160 * q
                d.ellipse([c[0] - rad, c[1] - rad, c[0] + rad, c[1] + rad], outline=AMBER + (int(255 * (1 - q)),), width=9)
    return Image.alpha_composite(img, ov).convert("RGB")

def page_view(top, boxes=(), inset_a=0.0):
    bar = 64
    img = Image.new("RGB", (VW, VH), VIEW_BG); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, VW, bar], fill=(250, 251, 253)); d.line([0, bar, VW, bar], fill=(200, 208, 218), width=2)
    d.text((36, 18), "eos.org.eg/ar/EnergyEfficiency/productDetails/7839", font=F_URL, fill=(60, 70, 85))
    top = min(top, PAGE_TOP_FINAL)
    img.paste(page.crop((0, int(top), VW, int(top) + VH - bar)), (0, bar))
    img = img.convert("RGBA"); ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(ov)
    for r, a in boxes:
        if a <= 0: continue
        dd.rounded_rectangle([r[0] - 8, r[1] - top + bar - 8, r[2] + 8, r[3] - top + bar + 8], 16, outline=AMBER + (int(255 * a),), width=8)
    img = Image.alpha_composite(img, ov)
    if inset_a > 0:  # the same model line taken from the label, matched to the page
        A = int(255 * inset_a); y0 = int(lerp(520, 470, eout(inset_a)))
        crop = label.crop(R_MODEL).resize(((R_MODEL[2] - R_MODEL[0]) * 3, (R_MODEL[3] - R_MODEL[1]) * 3), Image.LANCZOS)
        box = Image.new("RGBA", (680, 330), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
        bd.rounded_rectangle([0, 0, 679, 329], 24, fill=(255, 255, 255, 250), outline=NAVY + (255,), width=4)
        text_at(bd, (340, 44), "على البطاقة", font(34), NAVY)
        box.paste(crop, ((680 - crop.width) // 2, 80))
        bd.rounded_rectangle([170, 214, 510, 296], 18, fill=GREEN + (255,))
        text_at(bd, (318, 254), "نفس الموديل", font(36), WHITE)
        bd.line([440, 256, 458, 274, 492, 236], fill=WHITE, width=9, joint="curve")
        box.putalpha(box.getchannel("A").point(lambda v: v * A // 255))
        img.alpha_composite(box, ((VW - 680) // 2, y0))
        # connector arrow down to the page's model row
        dd2 = ImageDraw.Draw(img)
        ty = P_MODEL[1] - top + bar - 16
        dd2.line([540, y0 + 330, 540, ty], fill=GREEN + (A,), width=6)
        dd2.polygon([(522, ty - 22), (558, ty - 22), (540, ty)], fill=GREEN + (A,))
    return img.convert("RGB")

# ---------------- drawn bulbs ----------------
_GLOW = {}
def glow(s, col=(255, 210, 90)):
    k = (s, col)
    if k not in _GLOW:
        g = Image.new("RGBA", (int(s * 4), int(s * 4)), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([s * 1.1, s * 1.1, s * 2.9, s * 2.9], fill=col + (200,))
        _GLOW[k] = g.filter(ImageFilter.GaussianBlur(s * 0.45))
    return _GLOW[k]
def simple_bulb(img, cx, cy, s, lit=True):
    d = ImageDraw.Draw(img, "RGBA")
    if lit: img.alpha_composite(glow(s), (int(cx - s * 2), int(cy - s * 2)))
    d.ellipse([cx - s * 0.5, cy - s * 0.5, cx + s * 0.5, cy + s * 0.5], fill=(255, 244, 200, 255) if lit else (245, 245, 245, 255), outline=(150, 150, 150, 255), width=3)
    d.rectangle([cx - s * 0.2, cy + s * 0.42, cx + s * 0.2, cy + s * 0.72], fill=(170, 170, 175, 255))
    for k in range(3):
        y = cy + s * (0.48 + 0.08 * k); d.line([cx - s * 0.2, y, cx + s * 0.2, y], fill=(120, 120, 125, 255), width=3)

def cut_bulb(cx, cy, r, burned, open_u, t):
    """Sectioned LED bulb, returns RGBA layer the size of the frame region (r*5 square) and its offset."""
    S = int(r * 5); L = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(L, "RGBA")
    ox, oy = S / 2, S * 0.42  # globe centre inside layer
    if not burned:
        g = glow(int(r * 0.9), (255, 255, 245)); L.alpha_composite(g, (int(ox - g.width / 2), int(oy - g.height / 2)))
    # neck + base (same for both)
    d.polygon([(ox - r * 0.55, oy + r * 0.78), (ox + r * 0.55, oy + r * 0.78), (ox + r * 0.42, oy + r * 1.22), (ox - r * 0.42, oy + r * 1.22)], fill=(236, 236, 238, 255), outline=(170, 170, 175, 255))
    for k in range(5):
        y = oy + r * (1.25 + 0.11 * k)
        d.rounded_rectangle([ox - r * 0.36, y, ox + r * 0.36, y + r * 0.08], 6, fill=(178, 178, 184, 255) if not burned else (150, 146, 140, 255))
    d.ellipse([ox - r * 0.14, oy + r * 1.8, ox + r * 0.14, oy + r * 1.95], fill=(70, 70, 75, 255))
    # interior: driver column + LED board with chips
    col_c = (205, 205, 210, 255) if not burned else (90, 78, 66, 255)
    d.rectangle([ox - r * 0.16, oy + r * 0.2, ox + r * 0.16, oy + r * 0.8], fill=col_c)
    board = (250, 250, 252, 255) if not burned else (96, 84, 72, 255)
    d.rounded_rectangle([ox - r * 0.62, oy + r * 0.05, ox + r * 0.62, oy + r * 0.25], 10, fill=board, outline=(150, 150, 150, 255) if not burned else (40, 34, 30, 255), width=3)
    for k in range(5):
        x = ox - r * 0.48 + k * r * 0.24
        if burned:
            d.rectangle([x - 12, oy + r * 0.06 - 14, x + 12, oy + r * 0.06 + 2], fill=(24, 20, 18, 255))
        else:
            d.rectangle([x - 12, oy + r * 0.06 - 14, x + 12, oy + r * 0.06 + 2], fill=(255, 250, 215, 255))
            d.ellipse([x - 22, oy + r * 0.06 - 26, x + 22, oy + r * 0.06 + 14], fill=(255, 255, 230, 90))
    if burned:  # scorch on board and soot inside the glass
        sc = Image.new("RGBA", (S, S), (0, 0, 0, 0)); sd = ImageDraw.Draw(sc)
        sd.ellipse([ox - r * 0.30, oy - r * 0.12, ox + r * 0.40, oy + r * 0.40], fill=(6, 5, 4, 245))
        sd.ellipse([ox - r * 0.70, oy - r * 0.98, ox + r * 0.70, oy + r * 0.10], fill=(22, 18, 15, 210))
        sd.ellipse([ox - r * 0.25, oy + r * 0.25, ox + r * 0.25, oy + r * 0.75], fill=(15, 12, 10, 200))
        L.alpha_composite(sc.filter(ImageFilter.GaussianBlur(r * 0.08)))
    # glass shell: milky; the front-left half slides away as open_u -> 1 (section view)
    shell = Image.new("RGBA", (S, S), (0, 0, 0, 0)); sd = ImageDraw.Draw(shell)
    gcol = (255, 255, 250, 170) if not burned else (78, 70, 64, 215)
    sd.ellipse([ox - r, oy - r, ox + r, oy + r * 0.95], fill=gcol)
    cutx = ox - r + 2 * r * 0.5 * ease(open_u)
    mask = Image.new("L", (S, S), 0); ImageDraw.Draw(mask).rectangle([cutx, 0, S, S], fill=255)
    shell.putalpha(ImageChops.multiply(shell.getchannel("A"), mask))
    L.alpha_composite(shell)
    d = ImageDraw.Draw(L, "RGBA")
    d.ellipse([ox - r, oy - r, ox + r, oy + r * 0.95], outline=(190, 190, 196, 255) if not burned else (70, 62, 56, 255), width=5)
    if open_u > 0.05:  # section edge line
        d.line([cutx, oy - r * 0.9, cutx, oy + r * 0.85], fill=(255, 255, 255, int(180 * ease(open_u))), width=4)
    return L, (int(cx - ox), int(cy - oy))

BACKDROP = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
ImageDraw.Draw(BACKDROP).ellipse([40, 260, 1040, 1260], fill=(30, 60, 98, 150))
BACKDROP = BACKDROP.filter(ImageFilter.GaussianBlur(160))
CUT_L = (290, 760); CUT_R = (790, 760); CUT_R_SIZE = 215
def cutaway(t):
    u = (t - CUT[0]) / (CUT[1] - CUT[0])
    push = lerp(1.0, 1.07, ease(u))
    img = Image.new("RGBA", (W, H), DARK + (255,)); d = ImageDraw.Draw(img, "RGBA")
    # subtle backdrop gradient
    img.alpha_composite(BACKDROP)
    open_u = (t - 4.85) / 0.55
    for (cx, cy), burned in ((CUT_L, True), (CUT_R, False)):
        L, off = cut_bulb(cx, cy, CUT_R_SIZE, burned, open_u, t)
        img.alpha_composite(L, off)
    a = ease((t - 5.05) / 0.25)
    if a > 0:
        A = int(255 * a)
        text_at(d, (CUT_L[0], 1300), "محروقة", font(72), (255, 120, 100, A))
        text_at(d, (CUT_R[0], 1300), "سليمة", font(72), (120, 230, 160, A))
    d.rounded_rectangle([380, 250, 700, 320], 20, fill=(255, 255, 255, 235))
    text_at(d, (540, 285), "مشهد توضيحي", font(36), NAVY)
    img = img.convert("RGB")
    if push != 1.0:  # gentle push-in around the intact bulb
        w2, h2 = W / push, H / push; fx, fy = 600, 860
        img = img.resize((W, H), Image.BICUBIC, box=(fx - w2 * fx / W, fy - h2 * fy / H, fx - w2 * fx / W + w2, fy - h2 * fy / H + h2))
    return img

def cut_point_on_screen(t):  # where the intact bulb's globe centre is after the push-in
    u = (t - CUT[0]) / (CUT[1] - CUT[0]); push = lerp(1.0, 1.07, ease(u)); fx, fy = 600, 860
    return (fx + (CUT_R[0] - fx) * push, fy + (CUT_R[1] - fy) * push)

# ---------------- illustrations ----------------
def gfx_lamps(t):
    img = Image.new("RGBA", (VW, VH), VIEW_BG + (255,)); d = ImageDraw.Draw(img, "RGBA")
    xs = (780, 300)  # right first (RTL)
    for i, x in enumerate(xs):
        d.rectangle([x - 200, 560, x + 200, 600], fill=(196, 170, 140, 255))
        d.polygon([(x - 40, 230), (x + 40, 230), (x + 190, 560), (x - 190, 560)], fill=(255, 226, 130, 70))
        d.ellipse([x - 190, 540, x + 190, 580], fill=(255, 226, 130, 120))
        d.line([x, 0, x, 130], fill=(90, 90, 95, 255), width=5)
        simple_bulb(img, x, 190, 110, True); d = ImageDraw.Draw(img, "RGBA")
        text_at(d, (x, 650), "اللمبة " + ("١" if i == 0 else "٢"), font(44), NAVY)
    a2 = ease((t - W_LUMEN) / 0.4)
    if a2 > 0:
        A = int(255 * a2)
        for x in xs:
            d.rounded_rectangle([x - 190, 720, x + 190, 790], 16, fill=(255, 255, 255, A))
            d.rounded_rectangle([x - 175, 742, x - 175 + 350 * eout((t - W_LUMEN) / 0.6), 768], 10, fill=(255, 200, 60, A))
        d.rectangle([515, 738, 565, 746], fill=NAVY + (A,)); d.rectangle([515, 762, 565, 770], fill=NAVY + (A,))
        text_at(d, (540, 850), "كمية النور: لومن", font(44), NAVY + (A,))
    a3 = ease((t - W_COMPARE) / 0.3)
    if a3 > 0:
        A = int(255 * a3); grow = eout((t - W_COMPARE) / 0.9)
        text_at(d, (540, 950), "الاستهلاك", font(44), NAVY + (A,))
        for x, frac, col in ((780, 0.95, RED), (300, 0.45, GREEN)):
            d.rounded_rectangle([x - 190, 1010, x + 190, 1070], 14, fill=(255, 255, 255, A))
            d.rounded_rectangle([x + 175 - 350 * frac * grow, 1024, x + 175, 1056], 10, fill=col + (A,))
        a4 = back((t - (W_COMPARE + 0.8)) / 0.35)
        if a4 > 0:
            s = 0.6 + 0.4 * a4
            text_at(d, (300, 1125), "استهلاك أقل", font(int(44 * s)), GREEN + (int(255 * clamp(a4)),))
    return img.convert("RGB")

def gauge(img, cx, cy, R, title, unit, v, col):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([cx - R - 40, cy - R - 40, cx + R + 40, cy + 170], 30, fill=(255, 255, 255, 255), outline=(200, 208, 218, 255), width=3)
    d.arc([cx - R, cy - R, cx + R, cy + R], 180, 360, fill=(220, 226, 234, 255), width=26)
    d.arc([cx - R, cy - R, cx + R, cy + R], 180, 180 + 180 * v, fill=col + (255,), width=26)
    for k in range(7):
        a = math.radians(180 + 30 * k)
        d.line([cx + (R - 46) * math.cos(a), cy + (R - 46) * math.sin(a), cx + (R - 30) * math.cos(a), cy + (R - 30) * math.sin(a)], fill=(120, 130, 145, 255), width=4)
    a = math.radians(180 + 180 * v)
    d.line([cx, cy, cx + (R - 40) * math.cos(a), cy + (R - 40) * math.sin(a)], fill=NAVY + (255,), width=10)
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=NAVY + (255,))
    text_at(d, (cx, cy + 60), unit, font(46), NAVY)
    text_at(d, (cx, cy + 125), title, font(34), (70, 85, 105))

def gfx_lab(t):
    img = Image.new("RGBA", (VW, VH), VIEW_BG + (255,)); d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([355, 30, 725, 100], 20, fill=NAVY + (255,)); text_at(d, (540, 65), "توضيح مبسّط", font(36), WHITE)
    simple_bulb(img, 540, 250, 140, True)
    d = ImageDraw.Draw(img, "RGBA")
    d.line([540, 350, 540, 420], fill=(90, 90, 95, 255), width=6)
    d.line([280, 420, 800, 420], fill=(90, 90, 95, 255), width=6)
    d.line([800, 420, 800, 500], fill=(90, 90, 95, 255), width=6); d.line([280, 420, 280, 500], fill=(90, 90, 95, 255), width=6)
    def needle(w0):
        u = (t - w0) / 0.9
        if u <= 0: return 0.04
        return 0.04 + 0.64 * back(u) if u < 1 else 0.68 + 0.015 * math.sin((t - w0) * 7)
    gauge(img, 800, 720, 200, "مقياس الضوء", "لومن", needle(W_LIGHT), (255, 190, 50))   # spoken first -> right
    gauge(img, 280, 720, 200, "عداد القدرة", "وات", needle(W_POWER), (60, 140, 220))
    d = ImageDraw.Draw(img, "RGBA")
    a = back((t - W_STD) / 0.4)
    if a > 0:
        s = 0.7 + 0.3 * a; A = int(255 * clamp(a)); f = font(int(44 * s))
        _, w_, _ = tsize(d, "حسب المواصفات القياسية", f)
        d.rounded_rectangle([540 - w_ / 2 - 34, 1010 - 44 * s, 540 + w_ / 2 + 34, 1010 + 44 * s], 26, fill=GREEN + (A,))
        text_at(d, (540, 1010), "حسب المواصفات القياسية", f, WHITE + (A,))
    return img.convert("RGB")

# ---------------- captions (actual spoken words) ----------------
SUBS = [
    (VO["01"], VO["07"] - 0.05, "اللمبة طفت؟ هتشتري غيرها؟"),
    (VO["07"], 10.2, "قبل ما تشتري، دوّر على بطاقة كفاءة الطاقة."),
    (VO["02"], VO["03"] - 0.05, "عايز نفس النور؟ اللومن بيقولك اللمبة بتنوّر قد إيه."),
    (VO["03"], 19.0, "ولو اللمبتين بيدّوك نفس النور، قارن استهلاك الكهربا."),
    (VO["08"], VO["04"] - 0.05, "البطاقة بتورّيك درجة كفاءة اللمبة."),
    (VO["04"], 26.9, "وهنا استهلاك الكهربا لكل ١٠٠٠ ساعة تشغيل."),
    (VO["09"], W_OPEN + 0.95, "امسح الكود بالموبايل، لما صفحة الهيئة تفتح،"),
    (W_OPEN + 0.95, 34.2, "طابق الماركة ورقم الموديل مع اللي مكتوب على العلبة."),
    (VO["05"], 42.2, "في معمل الهيئة بنقيس اللمبة بتطلّع نور قد إيه، وبتسحب كهربا قد إيه، حسب المواصفات القياسية."),
]
HEADS = [(S_CARD1, "بصّ على بطاقة كفاءة الطاقة"), (S_LAMPS, "نفس النور؟ قارن الاستهلاك"),
         ((S_GRADE[0], S_EC[1]), "درجة الكفاءة والاستهلاك"), ((S_QR[0], S_PAGE[1]), "امسح الكود، وطابق الموديل"),
         (S_LAB, "الكفاءة بتتقاس في المعمل")]

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(" "), [], ""
    for w_ in words:
        cand = (cur + " " + w_).strip()
        if tsize(d, cand, f)[1] <= maxw or not cur: cur = cand
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines

def draw_sub(img, text, dark=False):
    d = ImageDraw.Draw(img, "RGBA"); f = font(48)
    lines = wrap(d, text, f, SUB_MAXW)
    if len(lines) > 2: f = font(42); lines = wrap(d, text, f, SUB_MAXW + 60)
    lh = 72; y = SUBY - (len(lines) * lh) / 2
    for ln in lines:
        _, w_, _ = tsize(d, ln, f)
        d.rounded_rectangle([540 - w_ / 2 - 24, y - 4, 540 + w_ / 2 + 24, y + lh - 8], 14, fill=(11, 37, 69, 225) if not dark else (255, 255, 255, 40))
        text_at(d, (540, y + lh / 2 - 6), ln, f, WHITE); y += lh

def draw_band(img, head, with_logo):
    d = ImageDraw.Draw(img)
    if with_logo:
        img.paste(LOGO_SMALL, (W - 60 - 150, 65))
        x, anchor = W - 60 - 150 - 36, "r"
    else:
        x, anchor = 540, "c"
    f = font(50); size = 50
    while tsize(d, head, f)[1] > (760 if with_logo else 940) and size > 30: size -= 2; f = font(size)
    text_at(d, (x, 140), head, f, NAVY, anchor=anchor)

# ---------------- scene views ----------------
def view_at(t):
    if t < S_CARD1[1]:
        u = ease((t - S_CARD1[0]) / (S_CARD1[1] - S_CARD1[0]))
        return card_view(LW / 2, lerp(LH / 2, LH * 0.45, u), lerp(LH * 1.08, LH * 0.86, u))
    if t < S_LAMPS[1]: return gfx_lamps(t)
    if t < S_GRADE[1]:
        u = ease((t - S_GRADE[0]) / 1.1)
        return card_view(lerp(LW / 2, 276, u), lerp(LH / 2, 352, u), lerp(LH * 1.08, 620, u),
                         boxes=[(R_INDICATOR, ease((t - W_GRADE) / 0.3))], spot=R_ROW, spot_a=ease((t - W_GRADE) / 0.4))
    if t < W_1000:
        u = ease((t - S_EC[0]) / 0.5)
        return card_view(271, lerp(900, 1000, u), lerp(700, 560, u), boxes=[(R_EC_BLOCK, ease((t - W_EC - 0.1) / 0.3))],
                         spot=R_EC_BLOCK, spot_a=ease((t - W_EC - 0.1) / 0.4))
    if t < S_EC[1]:
        u = ease((t - W_1000) / 1.0)
        return card_view(lerp(392, 390, u), 1028, lerp(300, 270, u), boxes=[(R_EC_1000, ease((t - W_1000 - 0.1) / 0.3))])
    if t < S_QR[1]:
        u = ease((t - S_QR[0]) / 0.85)
        scan = (t - (W_SCAN + 0.05)) / 0.85
        ph = (t - (W_SCAN + 0.5)) / 0.7
        return card_view(lerp(390, 431, u), lerp(1028, 140, u), lerp(270, 300, u) + 520 * math.sin(math.pi * u),
                         scan=scan, brackets=ease((t - (S_QR[0] + 0.5)) / 0.3), ripple=(431, 105, ph) if 0 <= ph <= 1.3 else None)
    if t < S_PAGE[1]:
        u = ease((t - (S_PAGE[0] + 0.1)) / 1.1)
        top = lerp(0, PAGE_TOP_FINAL, u)
        pv = page_view(top, [(P_BRAND, ease((t - W_BRAND) / 0.3)), (P_MODEL, ease((t - W_MODEL) / 0.3))], inset_a=ease((t - (W_MODEL + 0.55)) / 0.4))
        m = (t - S_PAGE[0]) / 0.35
        if m < 1:  # match transition: the QR grows into the page
            qr = card_view(431, 140, 300, brackets=1.0)
            s = lerp(1.0, 1.8, ease(m)); qw, qh = int(VW * s), int(VH * s)
            qs = qr.resize((qw, qh), Image.BICUBIC).crop(((qw - VW) // 2, (qh - VH) // 2, (qw - VW) // 2 + VW, (qh - VH) // 2 + VH))
            ps = pv.resize((int(VW * lerp(0.85, 1, ease(m))), int(VH * lerp(0.85, 1, ease(m)))), Image.BICUBIC)
            base = Image.new("RGB", (VW, VH), VIEW_BG); base.paste(ps, ((VW - ps.width) // 2, (VH - ps.height) // 2))
            return Image.blend(qs, base, ease(m))
        return pv
    if t < S_LAB[1]: return gfx_lab(t)
    return None

def end_frame(t):
    img = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(img, "RGBA")
    # both original logos, equal visual size; ministry right, EOS left
    S = 300; fade = ease((t - S_END[0]) / 0.4)
    min_l = min_logo.resize((S, S), Image.LANCZOS).convert("RGBA"); eos_l = eos_logo.resize((S - 20, S - 20), Image.LANCZOS).convert("RGBA")
    clean = ease((t - 48.95) / 0.35)  # last second: clean hold of the two marks (after the phrases are gone)
    ly = int(lerp(170, 560, ease(clean)))
    for im_, x in ((min_l, 600), (eos_l, 190)):
        im2 = im_.copy(); im2.putalpha(int(255 * fade))
        img.alpha_composite(im2, (x + (S - im_.width) // 2, ly + (S - im_.height) // 2))
    text_at(d, (750, ly + S + 50), "وزارة الصناعة", font(34), NAVY + (int(255 * fade),))
    text_at(d, (330, ly + S + 50), "الهيئة المصرية العامة", font(34), NAVY + (int(255 * fade),))
    text_at(d, (330, ly + S + 95), "للمواصفات والجودة", font(34), NAVY + (int(255 * fade),))
    vis = 1 - ease((t - 48.55) / 0.35)
    if vis > 0:
        a0 = ease((t - VO["06"]) / 0.3) * vis
        text_at(d, (540, 700), "قبل ما تدفع:", font(52), NAVY + (int(255 * a0),))
        for i, (w0, txt) in enumerate(((W_V1, "قارن النور"), (W_V2, "شوف البطاقة"), (W_V3, "اتأكد من الموديل"))):
            a = back((t - w0) / 0.35)
            if a <= 0: continue
            s = 0.75 + 0.25 * a; A = int(255 * clamp(a) * vis); y = 860 + i * 190
            f = font(int(70 * s)); _, w_, _ = tsize(d, txt, f)
            cw = w_ + 120 + 90; x0, x1 = 540 - cw / 2, 540 + cw / 2
            d.rounded_rectangle([x0, y - 70 * s, x1, y + 70 * s], 30, fill=NAVY + (A,))
            d.ellipse([x1 - 50 - 56, y - 28, x1 - 50, y + 28], fill=AMBER + (A,))
            text_at(d, (x1 - 78, y), "١٢٣"[i], font(36), NAVY + (A,))
            text_at(d, (x1 - 50 - 56 - 30, y), txt, f, WHITE + (A,), anchor="r")
    return img.convert("RGB")

def explain_frame(t):
    img = Image.new("RGB", (W, H), BG)
    img.paste(view_at(t), (0, VIEW[0]))
    head = next((h for (a, b), h in HEADS if a <= t < b), None)
    if head: draw_band(img, head, with_logo=(S_CARD1[0] <= t < S_CARD1[1]))
    if S_CARD1[0] <= t < S_CARD1[0] + 0.3:  # single glint along the card edge as it lands
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        u = (t - S_CARD1[0]) / 0.3; x = lerp(200, 900, u)
        gd.polygon([(x - 30, VIEW[0] + 40), (x + 30, VIEW[0] + 40), (x - 60, VIEW[0] + 340), (x - 120, VIEW[0] + 340)], fill=(255, 255, 255, int(120 * math.sin(math.pi * u))))
        img = Image.alpha_composite(img.convert("RGBA"), g.filter(ImageFilter.GaussianBlur(8))).convert("RGB")
    return img

def frame(t):
    if t < BLOOM[1]:  # existing white flash blooms out of the last hook frame (no extra flashes)
        u = ease((t - BLOOM[0]) / (BLOOM[1] - BLOOM[0]))
        img = Image.blend(hook_last, Image.new("RGB", (W, H), (255, 255, 255)), u)
    elif t < WIPE[0]:
        img = cutaway(t)
        u = (t - BLOOM[1]) / 0.2
        if u < 1: img = Image.blend(Image.new("RGB", (W, H), (255, 255, 255)), img, ease(u))
    elif t < WIPE[1]:
        u = eout((t - WIPE[0]) / (WIPE[1] - WIPE[0]))
        a = cutaway(t); b = explain_frame(S_CARD1[0])
        cx, cy = cut_point_on_screen(t); R = lerp(CUT_R_SIZE * 1.07, 2300, u)
        mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
        img = Image.composite(b, a, mask.filter(ImageFilter.GaussianBlur(10)))
    elif t < S_END[0]:
        img = explain_frame(t)
    else:
        img = end_frame(t)
    s = next(((tx) for a, b, tx in SUBS if a <= t < b), None)
    if s: draw_sub(img, s, dark=False)
    return img

if __name__ == "__main__":
    only = [float(x) for x in sys.argv[4:]]
    if only:
        for t in only: frame(t).save(f"v2_{t:05.2f}.png")
        sys.exit()
    out = sys.stdout.buffer
    for n in range(round(T0 * FPS), round(T1 * FPS)):
        out.write(frame(n / FPS).tobytes())
