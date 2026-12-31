# dung.py – dựng video cắt ghép theo giọng đọc từ ke-hoach.json (phong cách hook-noi-dau-phu-de-hop-xam trở xuống)
# Dùng: python dung.py <thư mục làm việc>\ke-hoach.json [--reseg] [--chi-am-thanh]
# Đầu ra: <out> trong thư mục làm việc. File trung gian ở <thư mục làm việc>\_tmp.
#
# Ý nghĩa các khóa trong ke-hoach.json: xem SKILL.md mục "ke-hoach.json".
import json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from fx import El, WHITE, YELLOW, RED_BG, BLACK
from PIL import Image

CFG_PATH = os.path.abspath(sys.argv[1])
WD = os.path.dirname(CFG_PATH)
CFG = json.load(open(CFG_PATH, encoding="utf-8"))
T = os.path.join(WD, "_tmp")
for d in ("seg", "ov"):
    os.makedirs(os.path.join(T, d), exist_ok=True)
LIB = CFG.get("library", "")
KHO = CFG.get("scene_bank", "")
TOTAL = CFG["scenes"][-1]["end"]
XD = CFG.get("transition_dur", 0.30)
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = CFG.get("size", [1080, 1920])   # 3:4 -> [1080, 1440]
fx.set_size(W, H)
PODC = CFG.get("podcast")          # khung podcast (podcast-loi-khuyen-nen-toi): cảnh nằm trong khung bo góc
if PODC:
    import pod
    pod.setup(PODC, WD)
    SW, SH = pod.PANEL[2], pod.PANEL[3]
else:
    SW, SH = W, H
NEON = CFG.get("neon")             # phong cách neon-do-hoa-chia-phan: nền neon, cảnh trong khung theo "box" từng cảnh
if NEON:
    import neo
    neo.setup(NEON, WD)
    NEO_BG = os.path.join(T, "neo_bg.png")
    neo.background(NEON, NEO_BG)
EXP = CFG.get("explainer")         # phong cách do-hoa-giai-thich-nen-xanh-tim: nền xanh tím, cảnh trong khung bo góc (mặc định kk.BOX)
if EXP:
    import kk
    kk.setup(EXP, WD)
    NEO_BG = os.path.join(T, "kk_bg.png")
    kk.background(EXP, NEO_BG)
BOXED = NEON or EXP


def P(f):
    if f.startswith("lib:"):
        return os.path.join(LIB, f[4:])
    if f.startswith("kho:"):
        return os.path.join(KHO, f[4:])
    return f if os.path.isabs(f) else os.path.join(WD, f)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print(r.stderr[-2500:]); sys.exit(1)
    return r.stdout


def clipdur(f):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).strip())


def is_hdr(f):
    out = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
               "-of", "csv=p=0", f]).strip()
    return out in ("arib-std-b67", "smpte2084")


S = CFG["scenes"]
AUDIO_ONLY = "--chi-am-thanh" in sys.argv

# ---------- 1. cảnh + chuyển cảnh ----------
segs = []
for i, sc in enumerate(S):
    out = os.path.join(T, "seg", f"x{i:02d}.mp4")
    segs.append(out)
    if AUDIO_ONLY or (os.path.exists(out) and "--reseg" not in sys.argv):
        continue
    nxt = S[i + 1] if i + 1 < len(S) else None
    if BOXED and not sc.get("file"):   # cảnh chỉ có đồ họa: nền neon / nền xanh tím
        D = sc["end"] - sc["start"] + (XD if (nxt and nxt.get("trans")) else 0.0)
        run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", NEO_BG, "-t", f"{D:.3f}", "-r", "30", "-c:v", "libx264",
             "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", out])
        print("cảnh", i, flush=True); continue
    if BOXED:
        bx = sc.get("box") or kk.BOX; SW, SH = (bx[2] - bx[0]) // 2 * 2, (bx[3] - bx[1]) // 2 * 2
    f = P(sc["file"]); sa, sb = sc["src"]
    D, L = sc["end"] - sc["start"], sb - sa
    k = D / L
    ext = XD if (nxt and nxt.get("trans")) else 0.0
    src_end = min(sb + ext / k, sc.get("src_max", clipdur(f) - 0.02))
    cyf = sc.get("crop_y", 0.5)   # vị trí cắt dọc khi clip cao hơn khung: 0 = giữ phần trên, 1 = phần dưới
    vf = (f"setpts=(PTS-STARTPTS)*{k:.5f},fps=30,scale={SW}:{SH}:force_original_aspect_ratio=increase,"
          f"crop={SW}:{SH}:(iw-{SW})/2:(ih-{SH})*{cyf},setsar=1,tpad=stop_mode=clone:stop_duration=2")
    if sc.get("zoom"):  # phóng cố định để giấu chi tiết lạ (cờ, băng rôn): zoom, zoom_x/zoom_y 0..1 = vị trí giữ lại
        z = sc["zoom"]
        vf += (f",scale=trunc({SW}*{z}/2)*2:-2,crop={SW}:{SH}:(iw-{SW})*{sc.get('zoom_x', 0.5)}:"
               f"(ih-{SH})*{sc.get('zoom_y', 0.5)}")
    if is_hdr(f):  # iPhone HDR (HLG/Dolby Vision) -> SDR BT.709, nếu không sẽ bạc/nhòe sáng
        vf = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,"
              "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,unsharp=5:5:0.6," + vf)
    if sc.get("pushin"):
        vf += f",scale=w='trunc({SW}*(1+0.03*t)/2)*2':h=-2:eval=frame,crop={SW}:{SH}"
    dim = sc.get("dim", PODC.get("dim", 0.45) if PODC else 1.0)   # làm tối cảnh trong khung podcast
    if dim != 1:   # <1 làm tối (khung podcast), >1 làm sáng cảnh quá tối
        vf += f",colorchannelmixer=rr={dim}:gg={dim}:bb={dim}"   # phủ đen trung tính (lutyuv chỉ tối độ sáng -> màu bị đỏ/ngả)
    if BOXED:   # cảnh nằm trong khung bo góc trên nền neon / xanh tím
        mk = os.path.join(T, f"neo_mask{i:02d}.png"); (neo.mask(SW, SH, mk) if NEON else kk.mask(SW, SH, mk))
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{sa}", "-t", f"{src_end - sa + 0.05}", "-i", f, "-loop", "1", "-i", NEO_BG,
             "-loop", "1", "-i", mk, "-filter_complex",
             f"[0:v]{vf},format=rgba[c];[2:v]format=gray[m];[c][m]alphamerge[cm];[1:v][cm]overlay={bx[0]}:{bx[1]}:shortest=1,format=yuv420p[v]",
             "-map", "[v]", "-an", "-t", f"{D + ext:.3f}", "-r", "30", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast",
             "-pix_fmt", "yuv420p", out])
    else:
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{sa}", "-t", f"{src_end - sa + 0.05}", "-i", f, "-an",
             "-vf", vf, "-t", f"{D + ext:.3f}", "-r", "30", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast",
             "-pix_fmt", "yuv420p", out])
    got = clipdur(out)
    if got < D + ext - 0.06:   # nguồn ngắn hơn danh mục ghi -> xfade sau đó sẽ cắt cụt cả video
        print(f"LỖI cảnh {i}: {sc['file']} chỉ ra {got:.2f}s, cần {D + ext:.2f}s – nguồn thiếu, chọn đoạn src khác"); sys.exit(1)
    print("cảnh", i, flush=True)

if not AUDIO_ONLY:
    inp, fc = [], []
    for sp in segs:
        inp += ["-i", sp]
    fc.append("[0:v]settb=1/30,setpts=PTS-STARTPTS[s0]")
    last = "[s0]"
    for j in range(1, len(S)):
        fc.append(f"[{j}:v]settb=1/30,setpts=PTS-STARTPTS[s{j}]")
        tr = S[j].get("trans")
        if tr:
            fc.append(f"{last}[s{j}]xfade=transition={tr}:duration={XD}:offset={S[j]['start']:.3f}[c{j}]")
        else:
            fc.append(f"{last}[s{j}]concat=n=2:v=1:a=0,settb=1/30[c{j}]")
        last = f"[c{j}]"
    with open(os.path.join(T, "xf.txt"), "w") as fh:
        fh.write(";".join(fc))
    run(["ffmpeg", "-y", "-v", "error", *inp, "-/filter_complex", os.path.join(T, "xf.txt"), "-map", last,
         "-r", "30", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p",
         "-t", f"{TOTAL}", os.path.join(T, "video.mp4")])
    if PODC:
        vp = os.path.join(T, "video.mp4"); pp = os.path.join(T, "panel.mp4")
        os.replace(vp, pp)
        bgp, mkp = os.path.join(T, "pod_bg.png"), os.path.join(T, "pod_mask.png")
        pod.background(PODC, bgp, mkp)
        x0, y0 = pod.PANEL[0], pod.PANEL[1]
        run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", bgp, "-i", pp, "-loop", "1", "-i", mkp, "-filter_complex",
             f"[1:v]format=rgba[p];[2:v]format=gray[m];[p][m]alphamerge[pm];[0:v][pm]overlay={x0}:{y0}:shortest=1,format=yuv420p[v]",
             "-map", "[v]", "-r", "30", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-t", f"{TOTAL}", vp])
    print("nối cảnh xong", flush=True)

# ---------- 2. lớp chữ ----------
E, SFX = [], []


def add(el, sfx="pop"):
    E.append(el)
    if sfx:
        SFX.append((el.start, sfx))


HK = CFG.get("hook")
if HK:
    im, bx = fx.pill(HK["top"], RED_BG, WHITE, 124, cy=470)
    add(El(im, bx, 0.05, HK["end"], "pop"), "whoosh")
    im, bx = fx.pill(HK["main"], YELLOW, BLACK, 104, cy=660)
    add(El(im, bx, 0.50, HK["end"], "pulse"))
    for st, en, txt in HK.get("lines", []):
        im, bx = fx.outline_text(txt, 82, 1180)
        add(El(im, bx, st, en, "pop"))
    if HK.get("drop_sfx", True):
        SFX += [(max(0.5, HK["end"] - 1.37), "riser"), (HK["end"], "impact")]

C = CFG.get("captions", [])
CTA = CFG.get("cta_from", 1e9)
CS = CFG.get("caption_style", {})   # {"style": "light", "size": 40, "cy": 1120, "cy_cta": 1300}
fx.POP_WEIGHT = CS.get("weight", "Bold").encode()
for i, (st, lines, *o) in enumerate(C):   # o = [kiểu riêng, cy riêng, cỡ riêng] (bỏ trống/null = theo caption_style)
    en = C[i + 1][0] if i + 1 < len(C) else CFG.get("caption_end", TOTAL)
    o = o + [None] * (3 - len(o))
    cy = o[1] or (CS.get("cy_cta", 1640) if st >= CTA else CS.get("cy", 1300))
    if lines: E.append(El(fx.subtitle(lines, cy=cy, size=o[2] or CS.get("size", 58), style=o[0] or CS.get("style", "dark")), None, st, en))

# nhãn trên đầu cảnh: [start, end, text, "vang"|"do", cy, size?]
for lb in CFG.get("labels", []):
    st, en, txt, kind, cy = lb[:5]
    im, bx = fx.label(txt, kind, cy, lb[5] if len(lb) > 5 else 56)
    add(El(im, bx, st, en, "pop"))
# dấu X đỏ: [start, end, cx, cy, r]
for st, en, cx, cy, r in CFG.get("x_marks", []):
    im, bx = fx.big_x(cx, cy, r)
    add(El(im, bx, st, en, "pop"), "impact_s")

# --- phong cách hook-phat-sang-canh-dai ---
# chữ hook phát sáng: [start, end, [dòng...], cy, size?]  (+ vệt sáng lướt qua lúc hiện)
for g in CFG.get("glow_texts", []):
    st, en, lines, cy = g[:4]
    im, bx = fx.glow_text(lines, cy, g[4] if len(g) > 4 else 74)
    add(El(im, bx, st, en, "fade", dur=0.35), "whoosh")
    E.append(fx.Streak(st + 0.1, cy + 10))
# chữ khóa vàng: [start, end, text, cy, size?]
for k in CFG.get("keywords", []):
    st, en, txt, cy = k[:4]
    im, bx = fx.keyword(txt, cy, k[4] if len(k) > 4 else 60)
    add(El(im, bx, st, en, "fade", dur=0.3), None)
# vòng sáng: [start, end, cx, cy, rx, ry]
for st, en, cx, cy, rx, ry in CFG.get("rings", []):
    im, bx = fx.ring(cx, cy, rx, ry)
    add(El(im, bx, st, en, "pulse"), "pop")
# nhãn kiểu vlog-goc-hoc-tap-tuyet-chieu: [start, end, text, cx, cy, size?, "white"|"red"|"orange"|"glow", anim?]
for tg in CFG.get("tags", []):
    st, en, txt, cx, cy = tg[:5]
    im, bx = fx.tag(txt, tg[6] if len(tg) > 6 else "white", cx, cy, tg[5] if len(tg) > 5 else 46)
    add(El(im, bx, st, en, tg[7] if len(tg) > 7 else "pop"), "pop")
# mũi tên vẽ tay: [start, end, x1, y1, x2, y2]
for da in CFG.get("doodles", []):
    im, bx = fx.doodle_arrow(*da[2:6])
    add(El(im, bx, da[0], da[1], "fade", dur=0.35), None)
# sticker emoji viền trắng: [start, end, emoji, cx, cy, size?, angle?, "pulse"|"bob"|"pop"?]
for sk in CFG.get("stickers", []):
    st, en, ch, cx, cy = sk[:5]
    im, bx = fx.sticker(ch, cx, cy, sk[5] if len(sk) > 5 else 150, sk[6] if len(sk) > 6 else 0)
    an = sk[7] if len(sk) > 7 else "pulse"
    add(El(im, bx, st, en, an, dur=0.45 if an == "drop" else 0.22), sk[8] if len(sk) > 8 else "pop")
# ảnh rời (bìa sổ…): [start, end, file, cx, cy, w, h, anim?, sfx?, viền?] – anim pop|slide|drop|fade, viền vàng (null = không viền, ảnh PNG trong suốt)
for ig in CFG.get("images", []):
    fp = ig[2] if os.path.isabs(ig[2]) else os.path.join(WD, ig[2])
    im, bx = fx.thumb(fp, ig[3], ig[4], ig[5], ig[6], ig[9] if len(ig) > 9 else (255, 205, 0))
    add(El(im, bx, ig[0], ig[1], ig[7] if len(ig) > 7 else "pop", dur=0.45 if (len(ig) > 7 and ig[7] == "drop") else 0.3),
        ig[8] if len(ig) > 8 else "pop")
# chữ trơn viền đen (không hộp): [start, end, text, cx, cy, size, [r,g,b], anim?]
for tx in CFG.get("texts", []):
    im, bx = fx.chart_text(tx[2], tx[3], tx[4], tx[5], tx[6])
    add(El(im, bx, tx[0], tx[1], tx[7] if len(tx) > 7 else "pop"), "pop")
# chữ Montserrat (bang-xanh-anh-dan-phu-de-nhay-chu): [start, end, text, cx, cy, size, "trang"|"vang"|"dai-vang"|"dai-do"|"dai-cam", anim?, sfx?]
for mt in CFG.get("mtexts", []):
    im, bx = fx.mtext(mt[2], mt[6], mt[3], mt[4], mt[5])
    add(El(im, bx, mt[0], mt[1], mt[7] if len(mt) > 7 else "pop"), mt[8] if len(mt) > 8 else "pop")
# chữ ưu đãi 3D lớn (quay-tay-lien-mach-uu-dai-3d): [start, end, text, cx, cy, size, "blue3d"|"white"]
for st, en, txt, cx, cy, sz, kind in CFG.get("offer_texts", []):
    im, bx = fx.offer_big(txt, cx, cy, sz, kind)
    add(El(im, bx, st, en, "pop", dur=0.3), "pop")
# biểu đồ cột mọc (hook so sánh điểm): {"start","end","base","axis":[x1,x2],"unit","bar_w",
#   "bars": [[tên, giá trị, [r,g,b], giây bắt đầu mọc, giây hiện số, x]], "titles": [[giây, chữ, cy, cỡ, [r,g,b]]], "emoji": [giây, ký tự, cx, cy, cỡ]}
BC = CFG.get("bar_chart")
if BC:
    st0, en0, base = BC["start"], BC["end"], BC["base"]
    im, bx = fx.chart_axis(BC["axis"][0], BC["axis"][1], base)
    add(El(im, bx, st0, en0, "fade", dur=0.3), None)
    bw, unit = BC.get("bar_w", 170), BC.get("unit", 80)
    for name, val, col, gs, ls, x in BC["bars"]:
        E.append(fx.Bar(gs, en0, x, base, bw, val * unit, col)); SFX.append((gs, "whoosh"))
        im, bx = fx.chart_text(name, x + bw / 2, base + 50, 52)
        add(El(im, bx, gs, en0, "fade", dur=0.25), None)
        im, bx = fx.chart_text(str(val), x + bw / 2, base - val * unit - 55, 96, col)
        add(El(im, bx, ls, en0, "pop"), "pop")
    for t0, txt, cy, sz, col in BC.get("titles", []):
        im, bx = fx.chart_text(txt, 540, cy, sz, col)
        add(El(im, bx, t0, en0, "pop"), "pop")
    if BC.get("emoji"):
        t0, ch, cx, cy, sz = BC["emoji"]
        im, bx = fx.sticker(ch, cx, cy, sz, 0)
        add(El(im, bx, t0, en0, "pulse"), "pop")
# hook hành trình: {"start","end","y","x1","x2","stops":[[giây, nhãn, [r,g,b], x]],"titles":[[giây, chữ, cy, cỡ, [r,g,b]]],
#   "image": {"file", "w", "h", "dy"}} – ảnh (bìa sổ) trượt từ mốc này sang mốc kế theo giây của từng mốc
JR = CFG.get("journey")
if JR:
    st0, en0, y = JR["start"], JR["end"], JR["y"]
    im, bx = fx.chart_axis(JR["x1"], JR["x2"], y, 10)
    add(El(im, bx, st0 + 0.2, en0, "fade", dur=0.3), None)
    stops = JR["stops"]
    for t0, lab, col, x in stops:
        im, bx = fx.journey_dot(x, y, col, lab)
        add(El(im, bx, t0, en0, "pop"), "pop")
    IMG = JR.get("image")
    if IMG:
        fp = IMG["file"] if os.path.isabs(IMG["file"]) else os.path.join(WD, IMG["file"])
        for k, (t0, lab, col, x) in enumerate(stops):
            t1 = stops[k + 1][0] if k + 1 < len(stops) else en0
            im, bx = fx.thumb(fp, x, y - IMG.get("dy", 175), IMG["w"], IMG["h"])
            add(El(im, bx, t0, t1, "slide" if k else "pop", dur=0.3), "whoosh" if k else None)
    for t0, txt, cy, sz, col in JR.get("titles", []):
        im, bx = fx.chart_text(txt, 540, cy, sz, col)
        add(El(im, bx, t0, en0, "pop"), "pop")
# hộp ưu đãi cuối: {"start","end","lines","cy","size","arrow":[cx,cy,size]}
EC = CFG.get("end_card")
if EC:
    im, bx = fx.end_card(EC["lines"], EC["cy"], EC.get("size", 78))
    add(El(im, bx, EC["start"], EC["end"], "pop", dur=0.3), "pop")
    if EC.get("arrow"):
        ax, ay, asz = (EC["arrow"] + [150])[:3]
        im, bx = fx.arrow(ax, ay, asz)
        add(El(im, bx, EC["start"] + 0.3, EC["end"], "bob"), None)

CAP_STARTS = [c[0] for c in C]


def cap_start(t):
    c = [s for s in CAP_STARTS if s <= t + 1e-6]
    return max(c) if c else t


COLORS = {"vang": (YELLOW, BLACK), "do": (RED_BG, WHITE)}
for grp in CFG.get("chips", []):
    items, end = grp["items"], grp["end"]
    rows = grp.get("rows", [1030, 1140])
    for r in range(0, len(items), 2):
        pair = items[r:r + 2]
        ws = []
        for txt, _, col in pair:
            bg, fg = COLORS[col]
            b = fx.pill(txt, bg, fg, 50, cy=0)[1]
            ws.append(b[2] - b[0])
        gap = 24
        x = (W - (sum(ws) + gap * (len(ws) - 1))) / 2
        for (txt, ts, col), w in zip(pair, ws):
            bg, fg = COLORS[col]
            im, bx = fx.pill(txt, bg, fg, 50, cy=rows[r // 2], cx=x + w / 2)
            add(El(im, bx, max(ts, cap_start(ts)), end, "pop"))
            x += w + gap

if PODC:
    im, bx = pod.outline(); add(El(im, bx, 0, TOTAL, "static"), None)
    if PODC.get("mascot"):
        mc = PODC["mascot"]
        im, bx = pod.mascot(P(mc["file"]), mc.get("h", 260), mc.get("x"), mc.get("y"))
        add(El(im, bx, 0, TOTAL, mc.get("anim", "static")), None)
    # chữ đồ họa: [start, end, kind, {params}, anim?]
    for g in PODC.get("gfx", []):
        im, bx = pod.gfx(g[2], g[3])
        add(El(im, bx, g[0], g[1], g[4] if len(g) > 4 else "pop", dur=0.25), "pop" if g[2] != "arrow" else None)
    # phụ đề chạy chữ: {"start","end","lines":[[từ…],[từ…]],"times":[giây từng từ]}
    for kc in PODC.get("karaoke", []):
        E.append(pod.Karaoke(kc["lines"], kc["times"], kc["start"], kc["end"], PODC.get("cap_cy", 1630), PODC.get("cap_size", 50)))
if NEON:   # đồ họa neon: [st, en, kind, {params}, anim?, sfx?]
    for g in NEON.get("gfx", []):
        im, bx = neo.gfx(g[2], g[3])
        anim = g[4] if len(g) > 4 else "pop"
        sf = g[5] if len(g) > 5 else ("pop" if anim in ("pop", "pulse") else None)
        add(El(im, bx, g[0], g[1], anim, dur=0.25), sf)
if EXP:   # đồ họa do-hoa-giai-thich-nen-xanh-tim: [st, en, kind, {params}, anim?, sfx?]; phụ đề = "bubbles": [[st, chữ]]
    for g in EXP.get("gfx", []):
        if g[2] == "image" and not os.path.isabs(g[3]["file"]): g[3]["file"] = P(g[3]["file"])
        im, bx = kk.gfx(g[2], g[3])
        anim = g[4] if len(g) > 4 else "pop"
        sf = g[5] if len(g) > 5 else ("pop" if anim in ("pop", "pulse", "up") else None)
        add(El(im, bx, g[0], g[1], anim, dur=0.35 if anim == "up" else 0.25), sf)
    BB = EXP.get("bubbles", [])
    for k, (st, txt) in enumerate(BB):
        en = BB[k + 1][0] if k + 1 < len(BB) else TOTAL
        im, bx = kk.gfx("bubble", {"text": txt, **EXP.get("bubble", {})})
        E.append(El(im, bx, st, en, "static"))
for j in range(1, len(S)):
    kind = S[j].get("sfx", None if S[j].get("trans") else "tick_t")
    if kind:
        SFX.append((S[j]["start"], kind))
SFX += [tuple(e) for e in CFG.get("sfx_extra", [])]
json.dump(sorted(SFX), open(os.path.join(T, "sfx.json"), "w"))

if not AUDIO_ONLY:
    MIX = os.path.join(T, "ov", "mix")
    os.makedirs(MIX, exist_ok=True)
    for fn in os.listdir(MIX):
        os.remove(os.path.join(MIX, fn))
    NF = int(round(TOTAL * 30))
    intervals, cache, prev = [], {}, None
    for n in range(NF):
        t = n / 30
        key = tuple((j, e.state(t, n)) for j, e in enumerate(E) if e.state(t, n) is not None)
        if key != prev:
            if key not in cache:
                img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                for j, _ in key:
                    img.alpha_composite(E[j].render(t))
                name = f"f{len(cache):04d}.png"
                img.save(os.path.join(MIX, name), compress_level=1)
                cache[key] = name
            intervals.append([cache[key], n, n + 1])
            prev = key
        else:
            intervals[-1][2] = n + 1
    lines = ["ffconcat version 1.0"]
    for name, a, b in intervals:
        lines += [f"file '{name}'", f"duration {(b - a) / 30:.5f}"]
    lines.append(f"file '{intervals[-1][0]}'")
    with open(os.path.join(MIX, "list.ffconcat"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    OVM = os.path.join(T, "ov", "ov.mov")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(MIX, "list.ffconcat"),
         "-vf", "fps=30,format=rgba", "-t", f"{TOTAL}", "-c:v", "qtrle", OVM])
    run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(T, "video.mp4"), "-i", OVM, "-filter_complex",
         "[0:v][1:v]overlay=0:0:eof_action=pass,format=yuv420p[v]", "-map", "[v]",
         "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-r", "30", "-an", os.path.join(T, "hinh.mp4")])
    print("lớp chữ xong", len(cache), "khung", flush=True)

# ---------- 3. âm thanh ----------
V = CFG["voice"]
VW = os.path.join(T, "voice.wav")
cut = V.get("cut_end", TOTAL)
run(["ffmpeg", "-y", "-v", "error", "-i", P(V["file"]), "-af",
     f"atrim=0:{cut},afade=t=out:st={cut - 0.3}:d=0.3,apad=whole_dur={TOTAL},"
     "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-c:a", "pcm_s16le", VW])
M = CFG.get("music", {})
MW, SW = os.path.join(T, "music.wav"), os.path.join(T, "sfx.wav")
lifts = ",".join(str(x) for x in M.get("lifts", []))
run([sys.executable, "-I", os.path.join(HERE, "nhac.py"), "--total", f"{TOTAL}",
     "--drop", f"{M.get('drop', HK['end'] if HK else 0)}", "--lifts", lifts, "--events", os.path.join(T, "sfx.json"),
     "--music", MW, "--sfx", SW, "--style", M.get("style", "piano")])
FO = M.get("fade_out", 2.0)      # giây nhạc nhỏ dần ở cuối video
if M.get("file"):  # dùng nhạc có sẵn thay nhạc tự tạo
    # skip: bỏ đoạn lặng đầu bài (hy_vong.MP3 lặng ~1s – người dùng tự cắt 1.03s trên CapCut, TLH_26_v2)
    run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-ss", f"{M.get('skip', 0)}", "-i", P(M["file"]), "-t", f"{TOTAL}",
         "-af", f"afade=t=out:st={TOTAL - FO}:d={FO},aresample=48000", "-ac", "2", MW])
if M.get("off"):    # chưa thêm nhạc nền: chỉ giọng + hiệu ứng
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{TOTAL}", MW])
mlufs = M.get("lufs", -23.5)       # nhạc ~12–14 dB dưới giọng (người dùng: -31 là quá bé)
sfx_db = M.get("sfx_db", -17)      # hiệu ứng nhỏ, chỉ điểm xuyết (người dùng: -9 dB là quá to)
MIXW = os.path.join(T, "mix.wav")
run(["ffmpeg", "-y", "-v", "error", "-i", VW, "-i", MW, "-i", SW, "-filter_complex",
     ("[1:a]anull[m];" if M.get("off") else f"[1:a]loudnorm=I={mlufs}:TP=-4:LRA=11,aresample=48000[m];") +
     f"[0:a]asplit[v1][v2];"
     f"[m][v2]sidechaincompress=threshold={M.get('duck_threshold', 0.03)}:ratio={M.get('duck_ratio', 3)}:attack=20:release=450[md];"
     f"[2:a]volume={sfx_db}dB[s];[v1][md][s]amix=inputs=3:normalize=0:duration=first,"
     "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-c:a", "pcm_s16le", MIXW])
OUT = os.path.join(WD, CFG.get("out", os.path.basename(WD) + "-final.mp4"))
run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(T, "hinh.mp4"), "-i", MIXW, "-map", "0:v", "-map", "1:a",
     "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT])
print("XONG", OUT)
