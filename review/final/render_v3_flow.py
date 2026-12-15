# V3 edit with Flow clip 98 (CLAUDE-EDIT-V3-STORY.md, latest update): renders the picture after the hook
# (from 5.0833 s) to 50 s as raw RGB frames. Same narration timing as render_v3.py; the «لقطة ناقصة» slates are
# replaced by cuts from assets/new-footage/flow-98.mp4 (built by flow_inserts.py, original label tracked onto the box).
# End card: Ministry logo right (outer white removed), EOS logo left, two text lines, small original label, EOS QR.
# Usage: python3 render_v3_flow.py <repo_root> <page.png> <cart_frames_dir> <inserts_dir> [t1 t2 ... -> preview PNGs]
import sys, math, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT, PAGE, CART, INS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
FPS, W, H = 24, 1080, 1920
T0, T1 = 122 / 24, 50.0          # hook ends after frame 121 (lamp has actually gone out)

# ---------- narration placement (must match build-v3.sh) ----------
# segment: (src_cut_start, src_cut_end, src_first_word, out_time_of_first_word)
VO = {"A": (0.00, 5.40, 0.00, 4.95), "B": (5.78, 12.40, 5.89, 11.00), "C": (12.70, 19.20, 12.82, 18.60),
      "D": (19.35, 27.95, 19.47, 25.60), "E": (28.05, 35.30, 28.22, 35.00), "F": (35.42, 38.43, 35.60, 43.50)}
def at(seg, src):  # output time of a word measured in the source recording
    s = VO[seg]; return s[3] + (src - s[2])
T_HELW, T_BAZET, T_RAGAAT = at("A", 1.42), at("A", 2.98), at("A", 3.86)
T_PAY2 = at("B", 7.34)            # «هتدفع تالت»
T_KOLLO = at("B", 8.80)           # «ساعتها احسب اللي دفعته كله»
T_TEESH = at("C", 14.46)          # «في لمبة تعيش معاك أطول»
T_ADOL = at("D", 20.72)           # «قول للبياع»
T_WARRINI = at("D", 21.96)        # «ورّيني بطاقة كفاءة الطاقة»
T_ANHI = at("D", 24.32)           # «أنهي لمبة…»
T_YEMSAH = at("E", 28.74)         # «يمسح المربع»
T_YEFTAH = at("E", 31.10)         # «هيفتح موقع الهيئة»
T_BAYANAT = at("E", 33.56)        # «البيانات بتاعة نفس اللمبة»

# ---------- scene plan ----------
S_CUT = (T0, 10.30)
S_M1 = (10.30, T_PAY2)            # missing: dead bulb down on counter + pay
S_M2 = (T_PAY2, T_KOLLO)          # missing: pays again (match cut)
S_M3 = (T_KOLLO, 18.20)           # missing: everything paid, laid out
S_M4 = (18.20, T_TEESH)           # missing: compare two boxes in a lighting shop
S_M5 = (T_TEESH, 24.90)           # missing: new lamp lights a home desk
S_CART = (24.90, 26.70)           # real: back at the cart (hook footage)
S_M6 = (26.70, T_WARRINI)         # missing: customer points at box, vendor flips it
S_LABEL = (T_WARRINI, T_ANHI)     # real: original label, flips into view
S_M7 = (T_ANHI, 34.30)            # missing: two boxes side by side, labels compared
S_M8 = (34.30, T_YEFTAH)          # missing: vendor's phone camera frames the label code
S_PAGE = (T_YEFTAH, 41.95)        # real: EOS product page opens from the code position
S_M9 = (41.95, 46.60)             # missing: at home, the new lamp is switched on
S_END = (46.50, 50.0)             # real: Ministry (right) + EOS (left) logos

MISSING = {  # id: (scene, short description shown on the slate)
    1: (S_M1, "إيد بتحط اللمبة البايظة على الترابيزة، وبتدفع تمن لمبة جديدة"),
    2: (S_M2, "نفس الكادر: الإيد بتدفع تاني (قطع مطابق)"),
    3: (S_M3, "اللمبتين البايظين جنب علبة جديدة، والإيد بتحط الفلوس اللي اتدفعت جنبهم"),
    4: (S_M4, "في محل إضاءة: الإيد بتقارن علبتين وتاخد واحدة"),
    5: (S_M5, "في البيت: اللمبة الجديدة بتنوّر المكتب"),
    6: (S_M6, "الزبون بيشاور على العلبة، والبياع بيقلبها"),
    7: (S_M7, "البياع ماسك علبتين جنب بعض، والزبون بيبص على بطاقة كل واحدة"),
    8: (S_M8, "البياع بيفتح كاميرا الموبايل على المربع اللي على البطاقة"),
    9: (S_M9, "في البيت: الزبون بيشغّل اللمبة الجديدة والأوضة تنوّر أبيض"),
}

SUBS = [
    (at("A", 0.00), at("A", 1.75) + 0.15, "كانت بعشرة جنيه، حلو."),
    (at("A", 2.44), 10.30, "بس لما باظت، رجعت تشتري لمبة تاني."),
    (at("B", 5.89), at("B", 8.36) + 0.1, "ولو التانية باظت، هتدفع تالت."),
    (at("B", 8.80), at("B", 12.14) + 0.4, "ساعتها احسب اللي دفعته كله، مش سعر أول لمبة."),
    (at("C", 12.82), at("C", 15.58) + 0.1, "ممكن تدفع زيادة بسيطة في لمبة تعيش معاك أطول،"),
    (at("C", 15.88), at("C", 19.00) + 0.1, "وتوفّر على نفسك مشوار وتغيير كل شوية."),
    (at("D", 19.47), at("D", 23.77) + 0.1, "قبل ما تدفع، قول للبياع: ورّيني بطاقة كفاءة الطاقة."),
    (at("D", 24.32), at("D", 27.71) + 0.1, "أنهي لمبة تدي نفس النور وتستهلك كهربا أقل؟"),
    (at("E", 28.22), at("E", 30.92) + 0.1, "وخليه يمسح المربّع اللي على البطاقة قدّامك."),
    (at("E", 31.10), at("E", 35.07) + 0.2, "هيفتح موقع الهيئة، ويورّيك إن البيانات بتاعة نفس اللمبة."),
    (at("F", 35.60), at("F", 38.34) + 0.2, "قبل ما تشتري لمبة، اطلب تشوف بطاقتها."),
]
TITLES = [(T_KOLLO, 18.10, "كام مرة هتشتريها؟"), (S_LABEL[0] + 0.25, S_LABEL[1], "بصّ على البطاقة")]
# on-screen text style: no commas, no full stop at the end, no shadda
def clean(x):
    x = x.replace("\u0651", "").replace("،", "").replace(",", "")
    x = " ".join(x.split()); return x.rstrip(".").rstrip()
SUBS = [(a, b, clean(x)) for a, b, x in SUBS]
TITLES = [(a, b, clean(x)) for a, b, x in TITLES]

# ---------- helpers ----------
NAVY = (11, 37, 69); AMBER = (255, 159, 28); GREEN = (22, 150, 80); WHITE = (255, 255, 255); BG = (238, 243, 248)
NOTO = "/usr/share/fonts/truetype/noto/"; _FC = {}
def font(s):
    if s not in _FC: _FC[s] = ImageFont.truetype(NOTO + "NotoSansArabic-Bold.ttf", s)
    return _FC[s]
F_URL = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
AR = dict(direction="rtl", language="ar")
def tsize(d, t, f): b = d.textbbox((0, 0), t, font=f, **AR); return b, b[2] - b[0], b[3] - b[1]
def text_at(d, xy, t, f, fill, anchor="c"):
    b, w, h = tsize(d, t, f); x, y = xy
    if anchor == "c": x -= w / 2
    elif anchor == "r": x -= w
    d.text((x - b[0], y - h / 2 - b[1]), t, font=f, fill=fill, **AR)
def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def lerp(a, b, u): return a + (b - a) * u
def wrap(d, text, f, maxw):
    words, lines, cur = text.split(" "), [], ""
    for w_ in words:
        c = (cur + " " + w_).strip()
        if tsize(d, c, f)[1] <= maxw or not cur: cur = c
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines

# ---------- assets ----------
label = Image.open(ROOT + "/Screenshot_2026-12-13-13-46-53-819_cn.wps.moffice_eng~2.jpg").convert("RGB")
LW, LH = label.size
page = Image.open(PAGE).convert("RGB")
# blur the manufacturer's data and every number on the page (field names stay readable)
PAGE_BLUR = [(470, 1240, 765, 1305),    # company name
             (110, 1365, 840, 1432), (860, 1432, 990, 1498),   # address (two lines)
             (600, 1560, 825, 1625),    # phone
             (605, 1690, 830, 1755),    # fax
             (280, 1815, 660, 1885),    # website
             (435, 1945, 730, 2010),    # tax number
             (440, 3212, 710, 3280)]    # brand value
for _b in PAGE_BLUR:
    _c = page.crop(_b); _c = _c.resize((max(1, _c.width // 10), max(1, _c.height // 10)), Image.BILINEAR).resize(_c.size, Image.BILINEAR)
    page.paste(_c.filter(ImageFilter.GaussianBlur(10)), _b[:2])
eos_logo = Image.open(ROOT + "/assets/branding/48774(1).png").convert("RGB")
min_logo = Image.open(ROOT + "/assets/branding/52986.jpg").convert("RGB")
cart_frames = sorted(glob.glob(CART + "/*.png"))
R_MODEL = (70, 226, 255, 262); R_QR = (360, 36, 502, 175)
P_BRAND = (430, 3212, 1005, 3280); P_MODEL = (590, 3340, 1005, 3410); PAGE_BOTTOM_LIMIT = 3450

# ---------- 2.5D macro: burned bulb, then the new one lights ----------
def radial(size, col, a_in, blur):
    g = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([size * 0.25, size * 0.25, size * 0.75, size * 0.75], fill=col + (a_in,))
    return g.filter(ImageFilter.GaussianBlur(blur))
BOKEH = Image.new("RGBA", (2200, 1920), (0, 0, 0, 0))
_bd = ImageDraw.Draw(BOKEH)
import random; random.seed(7)
for _ in range(26):
    x, y, r = random.randint(0, 2200), random.randint(150, 1100), random.randint(30, 90)
    _bd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 196, 120, random.randint(25, 60)))
BOKEH = BOKEH.filter(ImageFilter.GaussianBlur(18))
TABLE = Image.new("RGBA", (2600, 900), (0, 0, 0, 0))
_td = ImageDraw.Draw(TABLE)
for k in range(900):
    c = int(lerp(70, 28, k / 900)); _td.line([0, k, 2600, k], fill=(c + 18, c + 8, c, 255))
for k in range(14):
    y = 40 + k * 64; _td.line([0, y, 2600, y + 6], fill=(0, 0, 0, 30), width=2)  # wood grain hint

def bulb_layer(r, burned, glow_amt, smoke_t):
    S = int(r * 6); L = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(L, "RGBA")
    ox, oy = S / 2, S * 0.40
    if glow_amt > 0:
        g = radial(int(r * 5.5), (255, 250, 235) if not burned else (255, 170, 90), int(230 * glow_amt), r * 0.9)
        L.alpha_composite(g, (int(ox - g.width / 2), int(oy - g.height / 2)))
    # base
    d.polygon([(ox - r * .55, oy + r * .78), (ox + r * .55, oy + r * .78), (ox + r * .42, oy + r * 1.22), (ox - r * .42, oy + r * 1.22)],
              fill=(232, 232, 234, 255) if not burned else (176, 170, 164, 255))
    for k in range(5):
        y = oy + r * (1.25 + .11 * k)
        d.rounded_rectangle([ox - r * .36, y, ox + r * .36, y + r * .08], 6, fill=(182, 182, 188, 255) if not burned else (128, 120, 112, 255))
    d.ellipse([ox - r * .14, oy + r * 1.8, ox + r * .14, oy + r * 1.95], fill=(60, 60, 64, 255))
    # interior seen through the glass (simple visual reveal, no technical labels)
    board = (245, 245, 248, 255) if not burned else (70, 58, 48, 255)
    d.rectangle([ox - r * .14, oy + r * .2, ox + r * .14, oy + r * .8], fill=(200, 200, 205, 255) if not burned else (60, 50, 42, 255))
    d.rounded_rectangle([ox - r * .6, oy + r * .05, ox + r * .6, oy + r * .24], 10, fill=board)
    for k in range(5):
        x = ox - r * .46 + k * r * .23
        d.rectangle([x - 11, oy + r * .05 - 12, x + 11, oy + r * .05 + 2],
                    fill=(255, 252, 225, 255) if (not burned and glow_amt > 0.3) else ((22, 18, 15, 255) if burned else (225, 222, 205, 255)))
    glass = Image.new("RGBA", (S, S), (0, 0, 0, 0)); gd = ImageDraw.Draw(glass)
    if burned:
        gd.ellipse([ox - r, oy - r, ox + r, oy + r * .95], fill=(150, 140, 130, 120))
        soot = Image.new("RGBA", (S, S), (0, 0, 0, 0)); sd = ImageDraw.Draw(soot)
        sd.ellipse([ox - r * .75, oy - r * .98, ox + r * .75, oy + r * .05], fill=(18, 14, 11, 220))
        sd.ellipse([ox - r * .3, oy - r * .1, ox + r * .38, oy + r * .38], fill=(8, 6, 5, 235))
        glass.alpha_composite(soot.filter(ImageFilter.GaussianBlur(r * .1)))
        m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).ellipse([ox - r, oy - r, ox + r, oy + r * .95], fill=255)
        glass.putalpha(Image.composite(glass.getchannel("A"), Image.new("L", (S, S), 0), m))
    else:
        gd.ellipse([ox - r, oy - r, ox + r, oy + r * .95], fill=(255, 255, 252, int(lerp(120, 200, glow_amt))))
    L.alpha_composite(glass)
    d = ImageDraw.Draw(L, "RGBA")
    d.ellipse([ox - r, oy - r, ox + r, oy + r * .95], outline=(200, 200, 205, 200) if not burned else (90, 82, 76, 220), width=4)
    d.arc([ox - r * .7, oy - r * .8, ox - r * .1, oy - r * .1], 200, 260, fill=(255, 255, 255, 120), width=6)  # glass highlight
    if burned and smoke_t is not None:  # thin smoke wisps drifting up
        sm = Image.new("RGBA", (S, S), (0, 0, 0, 0)); smd = ImageDraw.Draw(sm)
        for j in range(3):
            ph = smoke_t * 0.9 + j * 0.33
            pts = []
            for k in range(40):
                yy = oy - r * .9 - k * r * .055 - (ph % 1) * r * .3
                xx = ox + (j - 1) * r * .18 + math.sin(k * .25 + smoke_t * 2 + j) * r * (.05 + k * .006)
                pts.append((xx, yy))
            a = int(90 * max(0, 1 - smoke_t / 6))
            smd.line(pts, fill=(200, 200, 205, a), width=int(r * .09), joint="curve")
        L.alpha_composite(sm.filter(ImageFilter.GaussianBlur(r * .07)))
    return L, (ox, oy)

def macro(t):
    u = (t - S_CUT[0]) / (S_CUT[1] - S_CUT[0])
    cam = lerp(0, 1, ease(u))                      # camera dolly to the right (sideways)
    zoom = lerp(1.08, 1.0, eout(u))
    img = Image.new("RGBA", (W, H), (12, 14, 18, 255))
    img.alpha_composite(BOKEH, (int(-200 - 380 * cam * 0.35), 0))
    img.alpha_composite(TABLE, (int(-300 - 380 * cam * 0.7), 1180))
    on = ease((t - T_RAGAAT) / 0.3)               # the new lamp lights once, on «رجعت تشتري لمبة تاني»
    if on > 0:  # its light spills on the table
        spill = radial(1400, (255, 248, 230), int(110 * on), 140)
        img.alpha_composite(spill, (int(820 - 380 * cam - 700), 1180 - 700))
    # burned bulb (left), in focus first; its last orange glow dies right after the pop
    dying = 1 - eout((t - T0) / 0.6)
    L, (ox, oy) = bulb_layer(230, True, 0.55 * dying, t - T0)
    rack = ease((t - (T_BAZET + 0.2)) / 0.6)       # focus moves to the new bulb
    if rack > 0: L = L.filter(ImageFilter.GaussianBlur(6 * rack))
    bx = 330 - 380 * cam
    img.alpha_composite(L, (int(bx - ox), int(860 - oy)))
    # new bulb (right), slightly out of focus until the rack
    L2, (ox2, oy2) = bulb_layer(230, False, on, None)
    if rack < 1: L2 = L2.filter(ImageFilter.GaussianBlur(6 * (1 - rack)))
    nx = 1080 + 140 - 380 * cam
    img.alpha_composite(L2, (int(nx - ox2), int(860 - oy2)))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([430, 120, 650, 172], 16, fill=(255, 255, 255, 150))
    text_at(d, (540, 146), "مشهد توضيحي", font(28), (20, 30, 45, 255))
    img = img.convert("RGB")
    if zoom != 1.0:
        w2, h2 = W / zoom, H / zoom
        img = img.resize((W, H), Image.BICUBIC, box=((W - w2) / 2, (H - h2) / 2, (W + w2) / 2, (H + h2) / 2))
    return img

# ---------- missing-shot slate ----------
def slate(t, n):
    (a, b), desc = MISSING[n]
    img = Image.new("RGB", (W, H), (20, 32, 46)); d = ImageDraw.Draw(img, "RGBA")
    u = (t - a) / max(b - a, 0.01)
    # slow moving light bar so reviewers can tell time is passing
    x = lerp(-300, 1380, u); d.polygon([(x - 120, 0), (x + 40, 0), (x - 260, H), (x - 420, H)], fill=(255, 255, 255, 10))
    pulse = 0.6 + 0.4 * math.sin(t * 4)
    d.rounded_rectangle([90, 560, 990, 1140], 36, outline=AMBER + (int(255 * pulse),), width=6)
    text_at(d, (540, 650), f"لقطة ناقصة {'١٢٣٤٥٦٧٨٩'[n - 1]}", font(64), AMBER)
    lines = wrap(d, desc, font(46), 760); y = 800 - (len(lines) - 1) * 34
    for ln in lines: text_at(d, (540, y), ln, font(46), WHITE); y += 70
    text_at(d, (540, 1070), "البرومبت في ملف اللقطات", font(30), (170, 185, 205))
    return img

# ---------- real inserts ----------
def cart(t):
    i = min(int((t - S_CART[0]) * FPS), len(cart_frames) - 1)
    return Image.open(cart_frames[i]).convert("RGB")

def box_flip(t):
    """the original label on the side of a plain box, flipping into view (the box turns in the vendor's hand)."""
    img = Image.new("RGB", (W, H), (36, 44, 56)); d = ImageDraw.Draw(img, "RGBA")
    for k in range(40): d.ellipse([540 - 900 + k * 20, 900 - 900 + k * 20, 540 + 900 - k * 20, 900 + 900 - k * 20], fill=(80, 100, 125, 4))
    u = eout((t - S_LABEL[0]) / 0.55)
    ang = lerp(80, 0, u)                           # degrees around the vertical axis
    ch = 1060; cw = int(ch * LW / LH)
    face = Image.new("RGB", (cw + 120, ch + 120), (214, 220, 228))
    face.paste(label.resize((cw, ch), Image.LANCZOS), (60, 60))
    fw, fh = face.size; cs = math.cos(math.radians(ang)); sn = math.sin(math.radians(ang))
    vis_w = max(2, fw * cs); persp = 0.18 * sn * fh
    cx, cy = 540, 900
    quad = [(cx - vis_w / 2, cy - fh / 2 - persp), (cx + vis_w / 2, cy - fh / 2 + persp * .2),
            (cx + vis_w / 2, cy + fh / 2 - persp * .2), (cx - vis_w / 2, cy + fh / 2 + persp)]
    # perspective warp of the box face
    def coeffs(src, dst):
        import numpy as np
        A = []; B = []
        for (x, y), (X, Y) in zip(dst, src):
            A += [[x, y, 1, 0, 0, 0, -X * x, -X * y], [0, 0, 0, x, y, 1, -Y * x, -Y * y]]; B += [X, Y]
        return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()
    src = [(0, 0), (fw, 0), (fw, fh), (0, fh)]
    warped = face.transform((W, H), Image.PERSPECTIVE, coeffs(src, quad), Image.BICUBIC)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(quad, fill=255)
    shade = int(90 * sn)
    if shade: warped = Image.blend(warped, Image.new("RGB", (W, H), (0, 0, 0)), shade / 255)
    img.paste(warped, (0, 0), m)
    # one soft highlight ring around the label once it faces us, then it fades
    hl = ease((t - (S_LABEL[0] + 0.6)) / 0.25) * (1 - ease((t - (S_LABEL[0] + 1.6)) / 0.4))
    if hl > 0:
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle([cx - cw / 2 - 14, cy - ch / 2 - 14, cx + cw / 2 + 14, cy + ch / 2 + 14], 24, outline=AMBER + (int(255 * hl),), width=10)
    return img

def page_insert(t):
    """real page capture opening from the label's code position inside a plain phone frame; model matched to the label."""
    img = PAGE_BG.copy(); d = ImageDraw.Draw(img, "RGBA")
    u = eout((t - S_PAGE[0]) / 0.45)
    # phone frame grows from the code's on-screen position in the label shot
    qx, qy = 648, 985
    pw, ph = lerp(60, 700, u), lerp(60, 1332, u); cx, cy = lerp(qx, 540, u), lerp(qy, 850, u)
    x0, y0 = cx - pw / 2, cy - ph / 2
    d.rounded_rectangle([x0 - 22, y0 - 22, x0 + pw + 22, y0 + ph + 22], 60, fill=(15, 15, 18, 255))
    inner = (int(pw), int(ph))
    if inner[0] > 20 and inner[1] > 20:
        top = lerp(0, PAGE_BOTTOM_LIMIT - (1560 - 60) * 1080 / 820, ease((t - (S_PAGE[0] + 0.5)) / 1.2))
        top = min(top, PAGE_BOTTOM_LIMIT - (1560 - 60) * 1080 / 820)
        crop_h = int((1560 - 60) * 1080 / 820)
        scr = Image.new("RGB", (820, 1560), (250, 251, 253)); sd = ImageDraw.Draw(scr)
        pre = "eos.org.eg/ar/EnergyEfficiency/productDetails/"
        sd.text((24, 18), pre + "7839", font=F_URL, fill=(70, 78, 90))
        ux = 24 + int(sd.textlength(pre, font=F_URL)); box = (ux - 4, 10, ux + int(sd.textlength("7839", font=F_URL)) + 6, 52)
        scr.paste(scr.crop(box).filter(ImageFilter.GaussianBlur(7)), box[:2])
        scr.paste(page.crop((0, int(top), 1080, int(top) + crop_h)).resize((820, 1500), Image.LANCZOS), (0, 60))
        sd = ImageDraw.Draw(scr, "RGBA"); k = 820 / 1080
        for r, tt in ((P_MODEL, T_BAYANAT + 0.6),):
            a = ease((t - tt) / 0.3)
            if a > 0: sd.rounded_rectangle([r[0] * k - 8, (r[1] - top) * k + 60 - 8, r[2] * k + 8, (r[3] - top) * k + 60 + 8], 14, outline=AMBER + (int(255 * a),), width=6)
        m = Image.new("L", (820, 1560), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 819, 1559], 44, fill=255)
        img.paste(scr.resize(inner, Image.BICUBIC), (int(x0), int(y0)), m.resize(inner))
    # model line from the label, linked to the page's model row
    a = ease((t - (T_BAYANAT + (0.7 if MOTION else 1.0))) / 0.35)   # motion version: on «نفس اللمبة», held ~1 s
    if a > 0:
        A = int(255 * a)
        crop = label.crop(R_MODEL).resize(((R_MODEL[2] - R_MODEL[0]) * 3, (R_MODEL[3] - R_MODEL[1]) * 3), Image.LANCZOS)
        bx, by = (W - crop.width) // 2, 60
        card = Image.new("RGBA", (crop.width + 40, crop.height + 40), (255, 255, 255, A)); card.paste(crop, (20, 20))
        img.paste(card, (bx - 20, by - 20), card)
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse([bx + crop.width + 40, by + 10, bx + crop.width + 120, by + 90], fill=GREEN + (A,))
        d.line([bx + crop.width + 58, by + 52, bx + crop.width + 76, by + 70, bx + crop.width + 104, by + 34], fill=WHITE + (A,), width=9)
        top_final = PAGE_BOTTOM_LIMIT - (1560 - 60) * 1080 / 820
        my = 850 - 666 + ((P_MODEL[1] - top_final) * 820 / 1080 + 60) * 700 / 820
    return img


# ---------- Flow-98 inserts (built by flow_inserts.py) ----------
import os
FLOW = {"pay1": (10.30, 12.45), "pay2": (12.45, 13.91), "top": (13.91, 18.20), "shop": (18.20, 20.24),
        "desk": (20.24, 24.90), "flip": (26.70, 28.09), "hold": (28.09, 30.45), "compare": (30.45, 34.30),
        "scan": (34.30, 37.88), "home": (41.95, S_END[0])}
_FL = {k: sorted(glob.glob(os.path.join(INS, k, "*.jpg"))) for k in FLOW}
def _page_bg():
    from PIL import ImageEnhance
    im = Image.open(_FL["scan"][-1]).convert("RGB").filter(ImageFilter.GaussianBlur(22))
    return ImageEnhance.Brightness(im).enhance(0.45)
PAGE_BG = None
def flow(t):
    for k, (a, b) in FLOW.items():
        if a <= t < b:
            fs = _FL[k]; i = min(max(0, int(round((t - a) * FPS))), len(fs) - 1)
            return Image.open(fs[i]).convert("RGB")
    return None

PAGE_BG = _page_bg()

# ---------- end card ----------
def knock_out_outer_white(im, tol=26):
    """alpha = 0 only for the white that is connected to the image border (the outer frame/background)."""
    import numpy as np
    from PIL import ImageChops
    rgb = im.convert("RGB"); w, h = rgb.size
    work = rgb.copy()
    for xy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        ImageDraw.floodfill(work, xy, (255, 0, 255), thresh=tol)
    a = np.array(work); m = ~((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255))
    alpha = Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    out = rgb.convert("RGBA"); out.putalpha(alpha); return out.crop(alpha.getbbox())
def circle_cut(im):
    """the seal is round: keep exactly the disc, drop the square white frame around it (inside untouched)."""
    import numpy as np
    a = np.array(im.convert("L")); ys, xs = np.nonzero(a < 235)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0 + y1 - y0) / 4 - 1.0
    ss = 4; m = Image.new("L", (im.width * ss, im.height * ss), 0)
    ImageDraw.Draw(m).ellipse([(cx - r) * ss, (cy - r) * ss, (cx + r) * ss, (cy + r) * ss], fill=255)
    m = m.resize(im.size, Image.LANCZOS)
    out = im.convert("RGBA"); out.putalpha(m); return out.crop(m.getbbox())
MIN_CUT = circle_cut(min_logo)
EOS_CUT = knock_out_outer_white(eos_logo)
EOS_QR = Image.open(ROOT + "/assets/branding/119954.jpg").convert("RGB")
def mini_label():
    """the original label as a small object; its product code is covered so only the EOS code can be scanned."""
    lab = label.copy(); qr = lab.crop(R_QR).filter(ImageFilter.GaussianBlur(14))
    lab.paste(qr, R_QR[:2]); d = ImageDraw.Draw(lab, "RGBA")
    d.rounded_rectangle([R_QR[0] - 4, R_QR[1] - 4, R_QR[2] + 4, R_QR[3] + 4], 10, fill=(225, 230, 238, 235))
    return lab
MINI = mini_label()

def ending(t):
    u = eout((t - S_END[0]) / 0.45)
    img = Image.new("RGB", (W, H), (246, 244, 239)); d = ImageDraw.Draw(img, "RGBA")
    g = radial(2400, (255, 238, 200), 110, 300); img.paste(g, (-660, -700), g)          # warm room light, top
    g = radial(1600, (210, 222, 238), 70, 260); img.paste(g, (-260, 700), g)            # cool depth behind the codes
    A = int(255 * u); dy = int(lerp(40, 0, u))
    # logos: Ministry right, EOS left
    S = 250
    for lg, cx in ((MIN_CUT, 760), (EOS_CUT, 320)):
        k = S / max(lg.size); sz = (int(lg.width * k), int(lg.height * k))
        im2 = lg.convert("RGBa").resize(sz, Image.LANCZOS).convert("RGBA")
        al = im2.getchannel("A").point(lambda v: v * A // 255); im2.putalpha(al)
        img.paste(im2, (cx - im2.width // 2, 330 - im2.height // 2 + dy), im2)
    d = ImageDraw.Draw(img, "RGBA")
    text_at(d, (540, 560 + dy), "وحدة كفاءة الطاقة", font(56), NAVY + (A,))
    text_at(d, (540, 640 + dy), "الهيئة المصرية العامة للمواصفات والجودة", font(42), NAVY + (A,))
    # the original label, small and slightly turned, on a soft shadow (its own code covered)
    lw = 230; lab = MINI.resize((lw, int(lw * LH / LW)), Image.LANCZOS).convert("RGBA")
    lab = lab.rotate(5, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", (lab.width + 60, lab.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([30, 40, lab.width + 30, lab.height + 40], 12, fill=(20, 30, 50, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    lx, ly = 140, 820
    img.paste(sh, (lx - 30, ly - 20), sh); img.paste(lab, (lx, ly), lab)
    # the EOS code: plain, white, quiet zone kept, not animated once on screen
    Q = 440; qx, qy = 470, 800
    d.rounded_rectangle([qx - 16, qy - 16, qx + Q + 16, qy + Q + 16], 26, fill=(255, 255, 255), outline=(215, 222, 232), width=2)
    img.paste(EOS_QR.resize((Q, Q), Image.LANCZOS), (qx, qy))
    text_at(d, (qx + Q / 2, qy + Q + 70), "امسح كود الهيئة", font(46), NAVY)
    return img

# ---------- motion graphics layer (MOTION=1, CLAUDE-V3-PREHOOK-MOTION.md) ----------
# Times are on this 50 s timeline (V3 Prehook time minus 3.2917 s). Abstract icons only: no prices, values, units or
# percentages. Every element eases in/out over 6–8 frames and sits in free picture space, clear of the subtitle zone.
MOTION = os.environ.get("MOTION") == "1"
FR = 1 / FPS
def env(t, a, b, fin=7 * FR, fout=7 * FR):
    if t < a or t >= b: return 0.0
    return ease(min((t - a) / fin, (b - t) / fout, 1.0))

def note_icon(scale=1.0):
    """abstract banknote: rounded card, ring and two strokes — no figures."""
    w, h = int(120 * scale), int(66 * scale); im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 12, w + 10, h + 12], int(10 * scale), fill=(0, 0, 0, 70))              # soft drop shadow
    d.rounded_rectangle([4, 4, w + 4, h + 4], int(10 * scale), fill=(222, 240, 224, 255), outline=(38, 112, 72, 255), width=max(2, int(4 * scale)))
    cx, cy, r = 4 + w / 2, 4 + h / 2, h * 0.26
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(38, 112, 72, 255), width=max(2, int(3 * scale)))
    for x0 in (4 + w * 0.12, 4 + w * 0.76):
        d.line([x0, cy - h * 0.12, x0 + w * 0.12, cy - h * 0.12], fill=(38, 112, 72, 255), width=max(2, int(3 * scale)))
        d.line([x0, cy + h * 0.12, x0 + w * 0.12, cy + h * 0.12], fill=(38, 112, 72, 255), width=max(2, int(3 * scale)))
    return im
NOTE = note_icon(0.88)

def paste_a(img, im, xy, a, angle=0.0):
    if a <= 0: return
    if angle: im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    img.paste(im, (int(xy[0] - im.width / 2), int(xy[1] - im.height / 2)), im)

def pill(img, center, text, size, a, fg=WHITE, bg=(8, 18, 32)):
    if a <= 0: return
    d = ImageDraw.Draw(img, "RGBA"); f = font(size); _, w_, h_ = tsize(d, text, f)
    x, y = center
    d.rounded_rectangle([x - w_ / 2 - 22, y - h_ / 2 - 16, x + w_ / 2 + 22, y + h_ / 2 + 18], 18, fill=bg + (int(200 * a),))
    text_at(d, (x, y), text, f, fg + (int(255 * a),))

def check_mark(d, cx, cy, r, a):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GREEN + (int(255 * a),))
    d.line([cx - r * .45, cy + r * .02, cx - r * .1, cy + r * .38, cx + r * .5, cy - r * .35], fill=WHITE + (int(255 * a),), width=max(3, int(r * .22)))

# 1) payments: one note per real hand-over, then (top shot) the same notes gather into a growing strip
PAY = [11.25, 12.55]                 # money changes hands (pay1 src 1.0 s, pay2 src 2.33 s)
STRIP_ADD = [14.80, 15.70]           # the strip keeps growing on «احسب اللي دفعته كله»
T_GATHER, T_STRIP_OUT = 13.91, 18.20
def strip_pos(i): return (840 - i * 135, 1388)
def payments(img, t):
    if not (PAY[0] <= t < T_STRIP_OUT): return
    if t < T_GATHER:
        for i, t0 in enumerate(PAY):
            if t >= t0:
                u = eout((t - t0) / (7 * FR)); a = env(t, t0, T_GATHER + 1, 7 * FR, 1)
                paste_a(img, NOTE, (470 + i * 150, lerp(250, 300, u)), a, angle=(-4 if i else 4))
        return
    g = eout((t - T_GATHER) / 0.42); out = env(t, T_GATHER - 1, T_STRIP_OUT, 1, 8 * FR)
    for i in range(2):
        x0, y0 = 470 + i * 150, 300; x1, y1 = strip_pos(i)
        paste_a(img, NOTE, (lerp(x0, x1, g), lerp(y0, y1, g)), out, angle=(-4 if i else 4))
    for j, t0 in enumerate(STRIP_ADD):
        if t >= t0:
            u = eout((t - t0) / (7 * FR)); x1, y1 = strip_pos(2 + j)
            paste_a(img, NOTE, (x1, lerp(y1 - 40, y1, u)), out * ease((t - t0) / (6 * FR)), angle=(4 if j % 2 == 0 else -4))
    pill(img, (900, 1306), "دفعات متكررة", 36, out * env(t, 14.30, T_STRIP_OUT + 1, 7 * FR, 1))

# 2) desk lamp on: fewer changes — a replacement-cycle icon with a short check (no counts, no prices)
def cycle_icon(d, cx, cy, r, a):
    A = int(255 * a); col = AMBER + (A,)
    for st in (200, 20):
        d.arc([cx - r, cy - r, cx + r, cy + r], st, st + 130, fill=col, width=9)
    for ang in (330, 150):           # arrow heads at the arc ends
        rad = math.radians(ang); x, y = cx + r * math.cos(rad), cy + r * math.sin(rad)
        tx, ty = -math.sin(rad), math.cos(rad)
        d.polygon([(x + tx * 22, y + ty * 22), (x - 16 * math.cos(rad) - tx * 4, y - 16 * math.sin(rad) - ty * 4),
                   (x + 16 * math.cos(rad) - tx * 4, y + 16 * math.sin(rad) - ty * 4)], fill=col)
    # a small bulb in the middle
    d.ellipse([cx - 18, cy - 24, cx + 18, cy + 12], fill=(255, 236, 170, A)); d.rectangle([cx - 9, cy + 10, cx + 9, cy + 24], fill=(200, 200, 205, A))
LESS_IN, LESS_OUT, LESS_CHECK = 23.15, 24.80, 23.50
def fewer_changes(img, t):
    a = env(t, LESS_IN, LESS_OUT, 7 * FR, 8 * FR)
    if a <= 0: return
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([60, 170, 470, 340], 30, fill=(8, 18, 32, int(190 * a)))
    cycle_icon(d, 140, 255, 50, a)
    text_at(d, (320, 255), "تغيير أقل", font(48), WHITE + (int(255 * a),))
    c = ease((t - LESS_CHECK) / (6 * FR))
    if c > 0: check_mark(d, 205, 210, 22 * (0.6 + 0.4 * c), a * c)

# 3) same light, less consumption: two illustrative meters from the same start, no values or units
M_IN, M_GROW, M_FULL, M_OUT = 30.55, 31.70, 33.10, 34.25
def meters(img, t):
    a = env(t, M_IN, M_OUT, 7 * FR, 8 * FR)
    if a <= 0: return
    A = int(255 * a); d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([470, 80, 1040, 520], 34, fill=(8, 18, 32, int(195 * a)))
    g = ease((t - M_GROW) / (M_FULL - M_GROW))
    for cx, rate, lab in ((890, 1.0, "استهلاك أعلى"), (620, 0.45, "استهلاك أقل")):
        # identical bulbs, identical glow: same light
        glow = radial(150, (255, 226, 150), int(150 * a), 22); img.paste(glow, (cx - 75, 70), glow)
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse([cx - 26, 108, cx + 26, 160], fill=(255, 240, 190, A)); d.rectangle([cx - 13, 158, cx + 13, 178], fill=(205, 205, 210, A))
        x0, x1, yb, yt = cx - 32, cx + 32, 400, 205
        d.rounded_rectangle([x0, yt, x1, yb], 14, fill=(255, 255, 255, int(40 * a)), outline=(255, 255, 255, int(110 * a)), width=2)
        hgt = (yb - yt - 8) * rate * g
        if hgt > 2:
            col = (232, 96, 60) if rate > 0.9 else (60, 190, 110)
            d.rounded_rectangle([x0 + 4, yb - 4 - hgt, x1 - 4, yb - 4], 10, fill=col + (A,))
        text_at(d, (cx, 436), lab, font(34), WHITE + (A,))
    text_at(d, (755, 488), "مقارنة توضيحية", font(26), (200, 210, 225, int(220 * a)))

# 4) model match on the EOS page (the check already exists): name what it confirms
def model_match_label(img, t):
    a = env(t, T_BAYANAT + 0.85, S_PAGE[1] + 1, 7 * FR, 1)
    if a > 0: pill(img, (540, 236), "مطابقة الموديل", 36, a, fg=WHITE, bg=(22, 120, 66))

def motion(img, t):
    payments(img, t); fewer_changes(img, t); meters(img, t)
    if S_PAGE[0] <= t < S_PAGE[1]: model_match_label(img, t)

# ---------- overlays ----------
def draw_sub(img, text):
    d = ImageDraw.Draw(img, "RGBA"); f = font(46)
    lines = wrap(d, text, f, 820); lh = 70; y = 1560 - len(lines) * lh / 2
    for ln in lines:
        _, w_, _ = tsize(d, ln, f)
        d.rounded_rectangle([540 - w_ / 2 - 22, y - 4, 540 + w_ / 2 + 22, y + lh - 8], 14, fill=(8, 18, 32, 200))
        text_at(d, (540, y + lh / 2 - 6), ln, f, WHITE); y += lh

def draw_title(img, t, a, b, txt):
    k = ease((t - a) / 0.25) * (1 - ease((t - (b - 0.25)) / 0.25))
    if k <= 0: return
    d = ImageDraw.Draw(img, "RGBA"); f = font(int(64 + 8 * k)); _, w_, _ = tsize(d, txt, f)
    d.rounded_rectangle([540 - w_ / 2 - 40, 140, 540 + w_ / 2 + 40, 260], 28, fill=AMBER + (int(240 * k),))
    text_at(d, (540, 200), txt, f, NAVY + (int(255 * k),))

def frame(t):
    if t < S_CUT[1]: img = macro(t)
    elif S_CART[0] <= t < S_CART[1]: img = cart(t)
    elif S_PAGE[0] <= t < S_PAGE[1]: img = page_insert(t)
    elif t >= S_END[0]: img = ending(t)
    else: img = flow(t)
    if MOTION: motion(img, t)
    for a, b, txt in TITLES:
        if a <= t < b: draw_title(img, t, a, b, txt)
    s = next((tx for a, b, tx in SUBS if a <= t < b), None)
    if s: draw_sub(img, s)
    return img

if __name__ == "__main__":
    only = [float(x) for x in sys.argv[5:]]
    if only:
        for t in only: frame(t).save(f"v3f_{t:05.2f}.png")
        sys.exit()
    out = sys.stdout.buffer
    for n in range(round(T0 * FPS), round(T1 * FPS)):
        out.write(frame(n / FPS).tobytes())
