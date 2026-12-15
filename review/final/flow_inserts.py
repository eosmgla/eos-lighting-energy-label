"""Build the Flow-98 inserts for the V3 50 s edit (1080x1920 JPG frame sequences).

Usage: python3 flow_inserts.py <repo_root> <tracks_dir> <out_dir>
  tracks_dir holds the per-frame quads (JSON, source pixel coords of flow-98.mp4, 720x1280):
    h.json   box face, label close-up (src frames 546-602)   - flood-fill face detection
    fh.json  box face, scan shot (348-407)                    - planar homography tracking
    phone.json phone camera preview area (366-407)            - planar homography tracking
    esq_b.json printed square on the box face, flip (250-270)  - planar homography tracking
Slow-motion pieces are retimed with ffmpeg minterpolate (motion compensated), never the narration.
"""
import json, os, subprocess, sys
import cv2, numpy as np

ROOT, TRK, OUT = sys.argv[1:4]
SRC = os.path.join(ROOT, "assets/new-footage/flow-98.mp4")
LABEL = cv2.imread(os.path.join(ROOT, "Screenshot_2026-12-13-13-46-53-819_cn.wps.moffice_eng~2.jpg"))
LH, LW = LABEL.shape[:2]
W, H, FPS = 1080, 1920, 24

# name: (out_start, out_end, src_first_frame, src_last_frame)
INSERTS = {
    "pay1":    (10.30, 12.45, 0, 51),
    "pay2":    (12.45, 13.91, 53, 88),
    "top":     (13.91, 18.20, 90, 138),
    "shop":    (18.20, 20.24, 139, 179),
    "desk":    (20.24, 24.90, 180, 239),
    "flip":    (26.70, 28.09, 240, 270),
    "hold":    (28.09, 30.45, 546, 602),
    "compare": (30.45, 34.30, 275, 347),
    "scan":    (34.30, 37.88, 348, 407),
    "home":    (41.95, 46.60, 408, 482),
}

def nframes(a, b): return round(b * FPS) - round(a * FPS)

def source_frames(name, f0=None, f1=None, n_out=None):
    """frames for an insert at the output rate; minterpolate when the piece is slowed down."""
    a, b, g0, g1 = INSERTS[name]
    f0 = g0 if f0 is None else f0; f1 = g1 if f1 is None else f1
    n_out = nframes(a, b) if n_out is None else n_out; n_in = f1 - f0 + 1
    tmp = os.path.join(OUT, "_" + name + str(f0)); os.makedirs(tmp, exist_ok=True)
    vf = f"trim=start_frame={f0}:end_frame={f1 + 1},setpts=PTS-STARTPTS"
    if n_out > n_in + 2:
        vf += f",setpts={n_out / n_in:.5f}*PTS,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-vf", vf, "-frames:v", str(n_out),
                    os.path.join(tmp, "%04d.png")], check=True)
    fs = sorted(os.listdir(tmp)); frames = [cv2.imread(os.path.join(tmp, f)) for f in fs]
    while len(frames) < n_out: frames.append(frames[-1])
    # source frame position (fractional) of each output frame, for the tracked quads
    pos = [f0 + k * (n_in - 1) / max(1, n_out - 1) for k in range(n_out)] if n_out != n_in else [f0 + k for k in range(n_out)]
    subprocess.run(["rm", "-rf", tmp])
    return frames, pos

def load_track(fn, smooth=1.2):
    d = {int(k): np.float32(v) for k, v in json.load(open(os.path.join(TRK, fn))).items() if v}
    ks = sorted(d); arr = np.stack([d[k] for k in ks])
    if smooth:  # light temporal smoothing against flood-fill / tracking jitter
        r = int(3 * smooth) + 1; kx = np.exp(-0.5 * (np.arange(-r, r + 1) / smooth) ** 2); kx /= kx.sum()
        pad = np.concatenate([np.repeat(arr[:1], r, 0), arr, np.repeat(arr[-1:], r, 0)])
        arr = np.stack([sum(kx[j] * pad[i + j] for j in range(2 * r + 1)) for i in range(len(arr))])
    return ks, arr

def quad_at(track, p):
    ks, arr = track
    if p <= ks[0]: return arr[0]
    if p >= ks[-1]: return arr[-1]
    i = int(np.searchsorted(ks, p)) - 1; u = (p - ks[i]) / (ks[i + 1] - ks[i])
    return arr[i] * (1 - u) + arr[i + 1] * u

def uv_quad(q, u0, u1, v0, v1):
    """points at (u, v) in the projective frame of quad q (TL, TR, BR, BL = unit square)."""
    Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [1, 0], [1, 1], [0, 1]]), np.float32(q))
    pts = np.float32([[u0, v0], [u1, v0], [u1, v1], [u0, v1]]).reshape(-1, 1, 2)
    return cv2.perspectiveTransform(pts, Hm).reshape(4, 2)

def upscale(frame, crop=None):
    """frame (720x1280) -> 1080x1920; crop = (cx, cy, zoom) in source pixels. returns image, (scale, ox, oy)."""
    if crop is None:
        return cv2.resize(frame, (W, H), interpolation=cv2.INTER_LANCZOS4), (1.5, 0.0, 0.0)
    cx, cy, z = crop; w, h = 720 / z, 1280 / z
    x0 = min(max(cx - w / 2, 0), 720 - w); y0 = min(max(cy - h / 2, 0), 1280 - h)
    M = np.float32([[W / w, 0, -x0 * W / w], [0, H / h, -y0 * H / h]])
    return cv2.warpAffine(frame, M, (W, H), flags=cv2.INTER_LANCZOS4), (W / w, x0, y0)

def to_out(q, tf):
    s, ox, oy = tf; return (np.float32(q) - [ox, oy]) * s

def stick(img, quad, face, label=LABEL, alpha=1.0, screen=False):
    """print the original label onto the box face: perspective warp, box shading, fingers/phone stay in front."""
    src = np.float32([[0, 0], [LW, 0], [LW, LH], [0, LH]])
    Hm = cv2.getPerspectiveTransform(src, np.float32(quad))
    warped = cv2.warpPerspective(label, Hm, (W, H), flags=cv2.INTER_AREA if screen else cv2.INTER_CUBIC,
                                 borderMode=cv2.BORDER_CONSTANT)
    m = cv2.warpPerspective(np.full((LH, LW), 255, np.uint8), Hm, (W, H), flags=cv2.INTER_LINEAR)
    # reference brightness of the plain box face
    fm = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(fm, np.int32(face), 255)
    lum = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    med = np.median(lum[fm > 0]) if (fm > 0).any() else 200.0
    b, g, r = [c.astype(np.float32) for c in cv2.split(img)]
    occ = ((lum < 0.70 * med) | ((r - b) > 38)).astype(np.uint8) * 255   # skin / phone / shadows in front
    occ = cv2.dilate(occ, np.ones((5, 5), np.uint8)); occ = cv2.GaussianBlur(occ, (7, 7), 0)
    shade = cv2.GaussianBlur(np.clip(lum / max(med, 1), 0.55, 1.08), (0, 0), 9)
    lab = warped.astype(np.float32) * (shade[..., None] * (0.87 if not screen else 0.85))
    # match the footage softness; a little grain so the print sits in the plate
    sig = 0.9 if not screen else 1.4
    lab = cv2.GaussianBlur(lab, (0, 0), sig) + np.random.normal(0, 2.2, lab.shape).astype(np.float32)
    if screen:  # seen through the phone camera: lower contrast, slightly cool
        lab = lab * 0.82 + 30; lab[..., 0] += 6
    a = (m.astype(np.float32) / 255) * (1 - occ.astype(np.float32) / 255) * alpha
    a = cv2.GaussianBlur(a, (3, 3), 0)[..., None]
    return (img.astype(np.float32) * (1 - a) + np.clip(lab, 0, 255) * a).astype(np.uint8)

# MOTION=1: review variant with motion graphics (CLAUDE-V3-PREHOOK-MOTION.md): a short edge flash around the
# label in the close-up, and the yellow scan frame locking on the code once with a single light pulse.
MOTION = os.environ.get("MOTION") == "1"

def _env(k, a, b, fin=6, fout=7):
    """0..1 envelope for output frame k over [a, b) with fin / fout frame ramps."""
    if k < a or k >= b: return 0.0
    u = min(1.0, (k - a + 1) / fin, (b - k) / fout); return u * u * (3 - 2 * u)

def glow_outline(img, quad, color, alpha, width=5, blur=9, grow=1.0):
    c = quad.mean(0); q = (quad - c) * grow + c
    layer = np.zeros_like(img); cv2.polylines(layer, [np.int32(q)], True, color, width, cv2.LINE_AA)
    soft = cv2.GaussianBlur(layer, (0, 0), blur)
    out = img.astype(np.float32) + (soft.astype(np.float32) * 1.6 + layer.astype(np.float32) * 0.8) * alpha
    return np.clip(out, 0, 255).astype(np.uint8)

# label placement on the face (face uv) and relative to the printed square (square uv)
FACE_UV = (0.165, 0.835, 0.04, 0.96)
SQ_UV = (-0.10, 1.10, -0.445, 1.955)

def build(name, fn):
    if name == "compare":   # two boxes side by side, then (cut-in) the one he points at; the handover (306-323) is dropped
        n = nframes(*INSERTS[name][:2]); n1 = round(n * 0.56)
        fa, pa = source_frames(name, 275, 305, n1); fb, pb = source_frames(name, 324, 347, n - n1)
        frames, pos = fa + fb, pa + pb
    else:
        frames, pos = source_frames(name)
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
    for k, (fr, p) in enumerate(zip(frames, pos)):
        img = fn(fr, p, k, len(frames))
        cv2.imwrite(os.path.join(d, f"{k:04d}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 94])
    print(name, len(frames), file=sys.stderr)

def plain(fr, p, k, n): return upscale(fr)[0]

TR_H = load_track("h.json", 1.0); TR_F = load_track("fh.json", 0.8)
TR_P = load_track("phone.json", 0.8); TR_E = load_track("esq_b.json", 0.6)

TR_CL = load_track("cL.json", 0.8); TR_CR = load_track("cR.json", 0.8); TR_CS = load_track("cS.json", 1.0)

def compare(fr, p, k, n):
    if p <= 306:
        img, tf = upscale(fr)
        for tr in (TR_CL, TR_CR):
            q = quad_at(tr, p); img = stick(img, to_out(uv_quad(q, *FACE_UV), tf), to_out(q, tf))
        return img
    q = quad_at(TR_CS, p); c = q.mean(0)
    img, tf = upscale(fr, (c[0] - 40, c[1] - 20, 1.3))
    return stick(img, to_out(uv_quad(q, *FACE_UV), tf), to_out(q, tf))

def flip(fr, p, k, n):
    img, tf = upscale(fr)
    if p < 255.5: return img
    q = quad_at(TR_E, p); lq = uv_quad(q, *SQ_UV)
    a = min(1.0, (p - 255.5) / 2.5)          # the face is still edge-on as it turns toward us
    return stick(img, to_out(lq, tf), to_out(q, tf), alpha=a)

def hold(fr, p, k, n):
    q = quad_at(TR_H, p); c = q.mean(0)
    z = 2.05 + 0.35 * (k / max(1, n - 1))      # slow push-in so the label reads when it is named
    img, tf = upscale(fr, (c[0], c[1] + 18, z))
    lq = uv_quad(q, *FACE_UV)
    img = stick(img, to_out(lq, tf), to_out(q, tf))
    if MOTION:   # edge flash around the label as it is named (under 1 s), label itself left uncovered
        a = _env(k, 3, 22)
        if a > 0: img = glow_outline(img, to_out(lq, tf), (205, 235, 255), 0.75 * a, width=4, blur=10, grow=1.035)
    return img

def scan(fr, p, k, n):
    img, tf = upscale(fr)
    q = quad_at(TR_F, p); lq = uv_quad(q, *FACE_UV)
    img = stick(img, to_out(lq, tf), to_out(q, tf))
    if p >= 366:
        # the phone's preview shows the same face: map the real face into the preview through the
        # preview-area homography measured on the last frame (camera and box move together here)
        pq = quad_at(TR_P, p)
        face_last = quad_at(TR_F, 407); prev_last = quad_at(TR_P, 407)
        # the box face as it appears in the preview at frame 407 (measured on the frame)
        face_prev_407 = np.float32([[386, 652], [452, 644], [466, 742], [394, 752]])
        Hp = cv2.getPerspectiveTransform(np.float32(prev_last), np.float32(pq))
        fp = cv2.perspectiveTransform(face_prev_407.reshape(-1, 1, 2), Hp).reshape(4, 2)
        lq2 = uv_quad(fp, *FACE_UV)
        clip = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(clip, np.int32(to_out(pq, tf)), 255)
        withlab = stick(img.copy(), to_out(lq2, tf), to_out(fp, tf), screen=True)
        cm = (cv2.GaussianBlur(clip, (3, 3), 0).astype(np.float32) / 255)[..., None]
        a = min(1.0, (p - 366) / 3)
        img = (img * (1 - cm * a) + withlab * cm * a).astype(np.uint8)
        # the camera finds the code: yellow bracket on the code in the preview (last second)
        t_hit = 393
        if p >= t_hit:
            qr = uv_quad(fp, FACE_UV[0] + (FACE_UV[1] - FACE_UV[0]) * 360 / LW, FACE_UV[0] + (FACE_UV[1] - FACE_UV[0]) * 502 / LW,
                         FACE_UV[2] + (FACE_UV[3] - FACE_UV[2]) * 36 / LH, FACE_UV[2] + (FACE_UV[3] - FACE_UV[2]) * 175 / LH)
            qo = to_out(qr, tf); c = qo.mean(0)
            if not MOTION:
                qo = (qo - c) * 1.25 + c
                cv2.polylines(img, [np.int32(qo)], True, (40, 210, 255), 3, cv2.LINE_AA)
            else:   # the frame closes in on the code once (~7 frames), one soft light pulse, then holds still
                u = min(1.0, (p - t_hit) / 5.0); e = u * u * (3 - 2 * u)
                q1 = (qo - c) * (1.25 + 0.55 * (1 - e)) + c
                lay = img.copy(); cv2.polylines(lay, [np.int32(q1)], True, (40, 210, 255), 3, cv2.LINE_AA)
                img = cv2.addWeighted(lay, e, img, 1 - e, 0)
                pu = (p - t_hit - 4.0) / 6.0
                if 0 <= pu <= 1:
                    img = glow_outline(img, (qo - c) * (1.25 + 0.25 * pu) + c, (60, 215, 255), 0.55 * (1 - pu) * min(1, pu * 4), width=3, blur=6)
    return img

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[4:] or list(INSERTS)
    for nm in only:
        build(nm, {"flip": flip, "hold": hold, "scan": scan, "compare": compare}.get(nm, plain))
