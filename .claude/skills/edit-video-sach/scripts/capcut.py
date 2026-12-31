# Xuất ke-hoach.json thành DỰ ÁN CAPCUT (draft) để người dùng sửa trực tiếp trong CapCut.
#   python capcut.py <thư mục>/ke-hoach.json [--ten TLH_25] [--ghi-de]
# Chạy SAU dung.py (dùng _tmp/voice.wav, music.wav, sfx.wav). Tắt CapCut trước khi chạy.
# Track: cảnh (video) · sticker/ảnh (PNG) · giọng · nhạc nền (đã hạ sẵn khi có giọng) · hiệu ứng âm thanh
#        · phụ đề (chữ CapCut sửa được, tô màu từ khóa) · nhãn/chữ ưu đãi (chữ CapCut).
# Có mang: chuyển cảnh (đổi sang kiểu CapCut gần nhất, capcut/hieu-ung.json), zoom chậm (keyframe), nảy cho nhãn/chữ ưu đãi,
# rõ dần cho sticker, vạch đỏ PNG cho [gach:]. Chưa mang: lớp hook/labels/end_card… (script in tên).
import copy, json, os, shutil, subprocess, sys, time, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import fx
from PIL import Image, ImageDraw

ROOT = os.path.join(os.environ["LOCALAPPDATA"], "CapCut", "User Data", "Projects", "com.lveditor.draft").replace("\\", "/")
def _mau(ten):
    """đọc file mẫu, thay %LOCALAPPDATA% bằng thư mục thật của máy đang chạy"""
    t = open(os.path.join(HERE, "..", "capcut", ten), encoding="utf-8").read()
    return json.loads(t.replace("%LOCALAPPDATA%", os.environ["LOCALAPPDATA"].replace("\\", "/")))


TPL = _mau("mau-capcut-9.9.json")
CC = _mau("cau-hinh.json")
HU = _mau("hieu-ung.json")
# chuyển cảnh ffmpeg (ke-hoach.json) → chuyển cảnh CapCut gần nhất đã có trong máy người dùng
TRANS = {"fade": "Mờ đen", "fadeblack": "Mờ đen", "dissolve": "Chuyển đổi mờ dần", "fadewhite": "Chói lòa 2",
         "zoomin": "Hút vào", "squeezeh": "Kéo vào", "squeezev": "Kéo vào", "pixelize": "Chớp mắt", "glitch": "Chớp mắt",
         "slideleft": "Trượt mở", "slideright": "Trượt mở", "smoothup": "Trượt mở", "smoothleft": "Trượt mở",
         "smoothright": "Trượt mở", "smoothdown": "Trượt mở", "revealright": "Lau ảnh", "revealleft": "Lau ảnh",
         "wipeleft": "Lau ảnh", "wiperight": "Lau ảnh", "hlslice": "Chuyển cảnh kiểu lát cắt",
         "hrslice": "Chuyển cảnh kiểu lát cắt", "circleopen": "Mở rộng", "circlecrop": "Mở rộng",
         "diagtl": "Quét bóng", "diagtr": "Quét bóng", "radial": "Quét bóng", "hblur": "Độ mờ dọc ii",
         "distance": "Đám mây", "fadegrays": "Chuyển đổi mờ dần", "hrwind": "Quét chuyển cảnh mờ dần", "coverleft": "Lật trang"}


def set_anim(refs, kind):
    """hiệu ứng xuất hiện vào ô material_animations của đoạn: text → SpringIn (nảy), ảnh/sticker → Rõ dần"""
    a = copy.deepcopy(HU["anim_text_in" if kind == "text" else "anim_video_in"])
    for m in MAT["material_animations"]:
        if m["id"] in refs: m["animations"] = [a]; return
    m = {"id": uid(), "type": "sticker_animation", "animations": [a], "multi_language_current": "none"}
    MAT["material_animations"].append(m); refs.append(m["id"])
US = 1_000_000

args = sys.argv[1:]
KH = os.path.abspath(args[0]); WD = os.path.dirname(KH); T = os.path.join(WD, "_tmp")
CFG = json.load(open(KH, encoding="utf-8"))
NAME = args[args.index("--ten") + 1] if "--ten" in args else os.path.basename(WD)
CW, CH = CFG.get("size", [1080, 1920]); fx.set_size(CW, CH)
TOTAL = max(s["end"] for s in CFG["scenes"])
LIB, KHO = CFG.get("library", ""), CFG.get("scene_bank", "")
OUT = os.path.join(WD, "capcut"); os.makedirs(OUT, exist_ok=True)


def P(f):
    if f.startswith("lib:"): return os.path.join(LIB, f[4:])
    if f.startswith("kho:"): return os.path.join(KHO, f[4:])
    return f if os.path.isabs(f) else os.path.join(WD, f)


def uid(): return str(uuid.uuid4()).upper()
def us(t): return int(round(t * US))
def fwd(p): return os.path.abspath(p).replace("\\", "/")


def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                        "-of", "json", f], capture_output=True, text=True, encoding="utf-8")
    j = json.loads(r.stdout); s = (j.get("streams") or [{}])[0]
    return s.get("width", 0), s.get("height", 0), float(j["format"]["duration"])


def ff(*a):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", *a], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode: print(r.stderr[-1500:]); sys.exit(1)


# ---------- vật liệu ----------
MAT = {k: [] for k in TPL["materials_keys"]}
TRACKS = []


def clone_refs(refs, skip=("transitions",)):
    ids = []
    for k, lst in refs.items():
        if k in skip: continue
        for m in lst:
            m = copy.deepcopy(m); m["id"] = uid(); MAT.setdefault(k, []).append(m); ids.append(m["id"])
            if k == "speeds": last_speed = m
    return ids


def track(kind, name=""):
    t = {"attribute": 0, "flag": 0, "id": uid(), "is_default_name": not name, "name": name, "type": kind, "segments": []}
    TRACKS.append(t); return t


def seg_base(tpl, mid, st, dur, src=None, speed=1.0, refs=None):
    s = copy.deepcopy(tpl)
    s.update(id=uid(), material_id=mid, target_timerange={"start": us(st), "duration": us(dur)},
             source_timerange=None if src is None else {"start": us(src[0]), "duration": us(src[1])},
             speed=speed, extra_material_refs=refs or [], keyframe_refs=[], common_keyframes=[], group_id="")
    return s


def set_speed(refs, speed):
    for m in MAT["speeds"]:
        if m["id"] in refs: m["speed"] = speed


def media_mat(path, kind):
    w, h, d = probe(path) if kind == "video" else (*Image.open(path).size, 10800.0)
    m = copy.deepcopy(TPL["video" if kind == "video" else "photo"]["material"])
    m.update(id=uid(), path=fwd(path), material_name=os.path.basename(path), width=w, height=h, type=kind,
             duration=us(d), local_material_id=str(uuid.uuid4()), unique_id="", local_id="", md5="", has_audio=False)
    MAT["videos"].append(m); return m


def place(w, h, cx, cy, disp_w):
    """scale/transform CapCut để ảnh w×h hiện rộng disp_w px, tâm (cx,cy) trong khung CW×CH"""
    fit = min(CW / w, CH / h)
    return {"scale": {"x": disp_w / (w * fit), "y": disp_w / (w * fit)}, "rotation": 0.0, "rotation3d": [],
            "transform": {"x": (cx - CW / 2) / (CW / 2), "y": -(cy - CH / 2) / (CH / 2)},
            "flip": {"vertical": False, "horizontal": False}, "alpha": 1.0}


# 1. cảnh
VT = track("video")
for sc in CFG["scenes"]:
    f = P(sc["file"]); m = media_mat(f, "video"); w, h = m["width"], m["height"]
    sa, sb = sc["src"]; D = sc["end"] - sc["start"]; L = sb - sa; sp = L / D
    refs = clone_refs(TPL["video"]["refs"]); set_speed(refs, sp)
    s = seg_base(TPL["video"]["segment"], m["id"], sc["start"], D, (sa, L), sp, refs)
    cover = max(CW / w, CH / h) * sc.get("zoom", 1.0); fit = min(CW / w, CH / h)
    dispw, disph = w * cover, h * cover
    ox = (0.5 - sc.get("zoom_x", 0.5)) * (dispw - CW) if sc.get("zoom") else 0
    oy = (0.5 - sc.get("zoom_y", sc.get("crop_y", 0.5))) * (disph - CH)
    s["clip"] = place(w, h, CW / 2 + ox, CH / 2 + oy, dispw)
    s["volume"] = 0.0; s["last_nonzero_volume"] = 1.0; s["render_index"] = 0; s["track_render_index"] = 0
    if sc.get("pushin"):   # zoom chậm: keyframe phóng to dần như dung.py (+3%/giây)
        b = s["clip"]["scale"]["x"]
        s["common_keyframes"] = [{"id": uid(), "material_id": "", "property_type": "KFTypeScaleX", "keyframe_list": [
            {"id": uid(), "curveType": "Line", "time_offset": t, "left_control": {"x": 0.0, "y": 0.0},
             "right_control": {"x": 0.0, "y": 0.0}, "values": [v], "string_value": "", "graphID": ""}
            for t, v in ((0, b), (us(D), b * (1 + 0.03 * D)))]}]
    # cc_trans: tên chuyển cảnh CapCut chọn riêng (vd "Vuốt ngón tay", "Đũa phép" – người dùng chọn ở TLH_26_v2), ưu tiên hơn bảng TRANS
    tr = (sc.get("cc_trans") or TRANS.get(sc.get("trans"))) if VT["segments"] else None
    if tr and tr in HU["transitions"]:   # CapCut gắn chuyển cảnh vào cảnh ĐỨNG TRƯỚC
        m = copy.deepcopy(HU["transitions"][tr]); m.update(id=uid(), duration=us(sc.get("cc_dur", CFG.get("transition_dur", 0.3))))   # cc_dur: độ dài riêng (Xóa phim 0.8)
        MAT["transitions"].append(m); VT["segments"][-1]["extra_material_refs"].append(m["id"])
    VT["segments"].append(s)

# 2. sticker + ảnh rời → PNG
ov = []
for i, sk in enumerate(CFG.get("stickers", [])):
    st, en, ch, cx, cy = sk[:5]
    ov.append((st, en, *fx.sticker(ch, cx, cy, sk[5] if len(sk) > 5 else 150, sk[6] if len(sk) > 6 else 0), f"sticker{i:02d}"))
for i, ig in enumerate(CFG.get("images", [])):
    fp = ig[2] if os.path.isabs(ig[2]) else os.path.join(WD, ig[2])
    ov.append((ig[0], ig[1], *fx.thumb(fp, ig[3], ig[4], ig[5], ig[6], ig[9] if len(ig) > 9 else (255, 205, 0)),
               ("tinh" if len(ig) > 7 and ig[7] == "static" else "anh") + f"{i:02d}"))   # tinh = ảnh nối tiếp/lớp nền: không gắn rõ dần
# biểu đồ cột (hook bieu-do-cot-tut): trục, cột (hiện rõ dần, không mọc), tên môn, số, tiêu đề, emoji → PNG rời đúng giây
BC = CFG.get("bar_chart")
if BC:
    st0, en0, base = BC["start"], BC["end"], BC["base"]
    ov.append((st0, en0, *fx.chart_axis(BC["axis"][0], BC["axis"][1], base), "cot_truc"))
    bw, unit = BC.get("bar_w", 170), BC.get("unit", 80)
    for j, (name, val, col, gs, ls, x) in enumerate(BC["bars"]):
        b = fx.Bar(gs, en0, x, base, bw, val * unit, col)
        ov.append((gs, en0, b.render(gs + 10), b.box, f"cot{j}"))
        ov.append((gs, en0, *fx.chart_text(name, x + bw / 2, base + 50, 52), f"cot{j}_ten"))
        ov.append((ls, en0, *fx.chart_text(str(val), x + bw / 2, base - val * unit - 55, 96, col), f"cot{j}_so"))
    for j, (t0, txt, cy, sz, col) in enumerate(BC.get("titles", [])):
        ov.append((t0, en0, *fx.chart_text(txt, 540, cy, sz, col), f"cot_tieude{j}"))
    if BC.get("emoji"):
        t0, ch, cx, cy, sz = BC["emoji"]; ov.append((t0, en0, *fx.sticker(ch, cx, cy, sz, 0), "cot_emoji"))
# vạch gạch ngang cho [gach:…] (CapCut không có kiểu chữ gạch ngang): vạch đỏ PNG đè đúng chỗ chữ trong phụ đề.
# Đo bằng font CapCut (Oswald) ở cỡ phụ đề; sửa chữ trong CapCut thì phải kéo lại vạch.
from PIL import ImageFont
_C, _CS = CFG.get("captions", []), CFG.get("caption_style", {})
_sz = _CS.get("size", 58); _of = ImageFont.truetype(CC["font"]["path"], _sz) if os.path.exists(CC["font"]["path"]) else fx.font(_sz, b"Bold Condensed")
_mf = fx.font(_sz, b"SemiBold SemiCondensed"); _md = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
for i, (st, lines, *_) in enumerate(_C):
    if not any("[gach:" in l for l in lines): continue
    en = _C[i + 1][0] if i + 1 < len(_C) else CFG.get("caption_end", TOTAL)
    out = []
    for l in lines:
        out += fx._split_balanced(l) if fx.run_width(_md, fx.parse(l), _mf, int(_sz * .95)) > CW - 2 * int(_sz * .62) - 80 else [l]
    cy0 = _CS.get("cy_cta", 1640) if st >= CFG.get("cta_from", 1e9) else _CS.get("cy", 1300)
    lh = _sz * CC.get("line_h", 1.25)
    for j, l in enumerate(out):
        parts = fx.parse(l); tot = sum(_of.getlength(t) for _, t, _ in parts); x = CW / 2 - tot / 2
        y = cy0 + (j - (len(out) - 1) / 2) * lh
        for k, t, c in parts:
            w = _of.getlength(t)
            if isinstance(c, fx.Strike) and t.strip():
                lw = max(4, _sz // 11); im = Image.new("RGBA", (int(w) + 4, lw), (*fx.RED[:3], 255))
                full = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); full.paste(im, (int(x), int(y)))
                ov.append((st, en, full, [int(x), int(y), int(x + w) + 4, int(y) + lw], f"gach{i:02d}_{j}"))
            x += w
OT = []   # mỗi track không được chồng thời gian
for st, en, im, bx, nm in sorted(ov, key=lambda x: x[0]):
    bx = [max(0, int(bx[0])), max(0, int(bx[1])), min(CW, int(bx[2])), min(CH, int(bx[3]))]
    crop = im.crop(bx); bb = crop.getbbox()
    if bb: crop = crop.crop(bb); bx = [bx[0] + bb[0], bx[1] + bb[1], bx[0] + bb[2], bx[1] + bb[3]]
    p = os.path.join(OUT, nm + ".png"); crop.save(p)
    m = media_mat(p, "photo")
    t = next((t for t in OT if t["_end"] <= st + 1e-3), None)
    if not t: t = track("video", "sticker" if not OT else ""); OT.append(t)
    t["_end"] = en
    s = seg_base(TPL["photo"]["segment"], m["id"], st, en - st, (0, en - st), 1.0, clone_refs(TPL["photo"]["refs"]))
    if not nm.startswith(("gach", "tinh")): set_anim(s["extra_material_refs"], "video")
    s["clip"] = place(crop.width, crop.height, (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2, crop.width)
    s["render_index"] = 11000 + len(OT); s["track_render_index"] = len(OT)
    t["segments"].append(s)
for t in OT: t.pop("_end")
skipped = [k for k in ("hook", "labels", "x_marks", "glow_texts", "keywords", "rings", "doodles", "offer_texts",
                       "journey", "end_card", "chips") if CFG.get(k)]

# 3. âm thanh: giọng (đã chuẩn -14 LUFS), nhạc nền hạ sẵn khi có giọng, hiệu ứng
M = CFG.get("music", {})
for need in ("voice.wav", "music.wav", "sfx.wav"):
    if not os.path.exists(os.path.join(T, need)): sys.exit(f"Thiếu _tmp/{need} – chạy dung.py trước")
GW, NW, HW = (os.path.join(OUT, x) for x in ("giong.wav", "nhac-nen.wav", "hieu-ung.wav"))
shutil.copyfile(os.path.join(T, "voice.wav"), GW)
if not M.get("off"): ff("-i", os.path.join(T, "voice.wav"), "-i", os.path.join(T, "music.wav"), "-filter_complex",
   f"[1:a]loudnorm=I={M.get('lufs', -23.5)}:TP=-4:LRA=11,aresample=48000[m];"
   f"[m][0:a]sidechaincompress=threshold={M.get('duck_threshold', 0.03)}:ratio={M.get('duck_ratio', 3)}:attack=20:release=450",
   "-c:a", "pcm_s16le", NW)
# cc_sfx: [[giây, khóa am_thanh trong hieu-ung.json, âm lượng]] = âm thanh thư viện CapCut; tiếng tự tạo quanh đó bị tắt để không chồng
CCS = [x for x in CFG.get("cc_sfx", []) if x[1] in HU.get("am_thanh", {})]
_mute = "".join(f",volume=0:enable='between(t,{max(0, t - 0.35):.2f},{t + 1.0:.2f})'" for t, *_ in CCS)
ff("-i", os.path.join(T, "sfx.wav"), "-af", f"volume={M.get('sfx_db', -17)}dB{_mute}", "-c:a", "pcm_s16le", HW)
for path, nm in ((GW, "giọng"), (NW, "nhạc nền"), (HW, "hiệu ứng")):
    if path == NW and M.get("off"): continue   # người dùng tự thêm nhạc trên CapCut
    d = probe(path)[2]; d = min(d, TOTAL)
    m = copy.deepcopy(TPL["audio"]["material"])
    m.update(id=uid(), name=os.path.basename(path), path=fwd(path), duration=us(probe(path)[2]), type="extract_music",
             music_id=str(uuid.uuid4()), local_material_id=str(uuid.uuid4()), unique_id="", wave_points=[])
    MAT["audios"].append(m)
    t = track("audio", nm)
    t["segments"].append(seg_base(TPL["audio"]["segment"], m["id"], 0, d, (0, d), 1.0, clone_refs(TPL["audio"]["refs"])))
if CCS:
    t = track("audio", "âm thanh CapCut")
    for st, key, *v in sorted(CCS):
        m = copy.deepcopy(HU["am_thanh"][key]); m["id"] = uid(); MAT["audios"].append(m)
        d = min(m["duration"] / 1e6, TOTAL - st)
        sg = seg_base(TPL["audio"]["segment"], m["id"], st, d, (0, d), 1.0, clone_refs(TPL["audio"]["refs"]))
        sg["volume"] = v[0] if v else 0.2; t["segments"].append(sg)

# 4. chữ
F = CC["font"]
FM = {"path": fx.MONTSERRAT, "id": "7415664293070343429", "name": "Montserrat", "px": 51.2}   # bang-xanh-anh-dan-phu-de-nhay-chu; px đo từ TLH_28_v2 (scale 1 ≈ 51px)


def rgb(c): return [round(c[0] / 255, 4), round(c[1] / 255, 4), round(c[2] / 255, 4)]


def text_seg(trk, st, en, runs, cx, cy, size, bg=None, stroke=None, base_rgb=(255, 255, 255), anim=False, stroke_w=0.08, F=F, italic=False):
    """runs: [(chữ, (r,g,b))]; size = cỡ chữ px mong muốn trên khung CW×CH"""
    txt, styles, pos = "", [], 0
    for t, c in runs:
        n = len(t.encode("utf-16-le")) // 2
        stl = {"fill": {"content": {"render_type": "solid", "solid": {"color": rgb(c or base_rgb)}}},
               "font": {"path": F["path"], "id": F["id"]}, "size": CC["size"], "range": [pos, pos + n]}
        if italic: stl["italic"] = True
        if stroke: stl["strokes"] = [{"content": {"render_type": "solid", "solid": {"color": rgb(stroke)}}, "width": stroke_w, "mode": 0}]
        styles.append(stl); txt += t; pos += n
    m = copy.deepcopy(TPL["text_bg"]["material"])
    m.update(id=uid(), type="text", content=json.dumps({"text": txt, "styles": styles}, ensure_ascii=False),
             base_content="", recognize_task_id="", recognize_text="", words={"start_time": [], "end_time": [], "text": []},
             font_path=F["path"], font_id=F["id"], font_resource_id=F["id"], font_size=CC["size"],
             font_name=F.get("name", ""), font_title=F.get("name", "none"), text_color="#FFFFFF", alignment=1,
             text_to_audio_ids=[], has_shadow=False, line_spacing=0.02,
             border_color="#000000" if stroke else "", border_width=stroke_w)
    if italic: m["italic_degree"] = 10
    for x in m.get("fonts") or []: x.update(id=uid(), path=F["path"], resource_id=F["id"], effect_id=F["id"], title=F.get("name", ""))
    if bg:
        m.update(background_color=bg[0], background_alpha=bg[1], background_style=1, background_round_radius=bg[2],
                 background_width=0.14, background_height=0.14)
    else:
        m.update(background_color="", background_style=0)
    MAT["texts"].append(m)
    s = seg_base(TPL["text_bg"]["segment"], m["id"], st, en - st, None, 1.0, clone_refs(TPL["text_bg"]["refs"]))
    if anim: set_anim(s["extra_material_refs"], "text")
    k = size / F.get("px", CC["px_per_scale"])
    s["clip"] = {"scale": {"x": k, "y": k}, "rotation": 0.0, "rotation3d": [],
                 "transform": {"x": (cx - CW / 2) / (CW / 2), "y": -(cy - CH / 2) / (CH / 2)},
                 "flip": {"vertical": False, "horizontal": False}, "alpha": 1.0}
    s["render_index"] = 14000 + len(MAT["texts"]); s["track_render_index"] = len(TRACKS)
    trk["segments"].append(s)


def runs_of(line, base=(255, 255, 255)):
    out = []
    for kind, t, c in fx.parse(line, (*base, 255)):
        out.append((t, tuple(c[:3])) if kind == "t" else (t, base))
    return out


C, CS = CFG.get("captions", []), CFG.get("caption_style", {})
CTA = CFG.get("cta_from", 1e9); csz = CS.get("size", 58)
mf = fx.font(csz, b"SemiBold SemiCondensed"); md = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
TT = track("text", "phụ đề")
for i, (st, lines, *o) in enumerate(C):   # o = [kiểu, cy, cỡ] riêng của câu
    if not lines: continue
    o = o + [None] * (3 - len(o))
    en = C[i + 1][0] if i + 1 < len(C) else CFG.get("caption_end", TOTAL)
    out = []
    for l in lines:   # dòng quá rộng → 2 dòng cân nhau như fx.subtitle_box
        out += fx._split_balanced(l) if fx.run_width(md, fx.parse(l), mf, int(csz * .95)) > CW - 2 * int(csz * .62) - 80 else [l]
    runs = []
    for j, l in enumerate(out):
        runs += ([("\n", None)] if j else []) + runs_of(l)
    cy = o[1] or (CS.get("cy_cta", 1640) if st >= CTA else CS.get("cy", 1300)); sty = o[0] or CS.get("style")
    if sty == "hopvang":   # hộp vàng chữ đen (ba-y-nen-ke-o-hop-vang)
        text_seg(TT, st, en, [(t, (15, 15, 15)) for t, _ in runs], CW / 2, cy, o[2] or csz, bg=("#FFD800", 1.0, 0.35), base_rgb=(15, 15, 15))
        continue
    if sty in ("tin", "hoptrang", "vangdo"):   # ban-tin-de-thi-bay-sai
        z = o[2] or csz
        if sty == "vangdo": text_seg(TT, st, en, [(t, (255, 226, 40)) for t, _ in runs], CW / 2, cy, z, stroke=(150, 18, 22), stroke_w=0.12)
        elif sty == "tin": text_seg(TT, st, en, runs, CW / 2, cy, z, bg=("#0C2054", 0.94, 0.2))
        else: text_seg(TT, st, en, [(t, (15, 15, 15)) for t, _ in runs], CW / 2, cy, z, bg=("#FFFFFF", 1.0, 0.35), base_rgb=(15, 15, 15))
        continue
    osw = CS.get("style") == "oswald"   # phụ đề Oswald viền đen mảnh (người dùng đặt 0.056 ở TLH_26_v2)
    if CS.get("style") == "mont":   # Montserrat trắng viền xanh đen, không hộp
        text_seg(TT, st, en, runs, CW / 2, cy, o[2] or csz, stroke=(8, 12, 28), stroke_w=0.08, F=FM)
        continue
    if CS.get("style") == "nhay":
        text_seg(TT, st, en, runs, CW / 2, cy, csz, stroke=(0, 0, 0), stroke_w=0.1, F=FM, italic=True)
        continue
    text_seg(TT, st, en, runs, CW / 2, cy, csz, bg=CC["caption_bg"], stroke=(0, 0, 0) if osw else None, stroke_w=0.056)

LT = []
TAGBG = {"white": ("#FFFFFF", 0.95, 0.2), "red": ("#E1191F", 1.0, 0.2), "orange": ("#FFB400", 1.0, 0.2)}
items = [(tg[0], tg[1], "tag", tg) for tg in CFG.get("tags", [])] + [(tx[0], tx[1], "text", tx) for tx in CFG.get("texts", [])] \
    + [(mt[0], mt[1], "mont", mt) for mt in CFG.get("mtexts", [])]
for st, en, kind, it in sorted(items, key=lambda x: x[0]):
    t = next((t for t in LT if t["_end"] <= st + 1e-3), None)
    if not t: t = track("text", "nhãn" if not LT else ""); LT.append(t)
    t["_end"] = en
    if kind == "mont":
        fg, bgc = fx.MKIND[it[6]]
        if it[6].startswith("o-"):
            text_seg(t, st, en, runs_of(it[2], fg), it[3], it[4], it[5], bg=("#%02X%02X%02X" % bgc, 1.0, 0.3) if bgc else None,
                     stroke=None if bgc else (0, 0, 0), base_rgb=fg, anim=True)
            continue
        text_seg(t, st, en, runs_of(it[2], fg), it[3], it[4], it[5], bg=("#%02X%02X%02X" % bgc, 1.0, 0.0) if bgc else None,
                 stroke=None if it[6] == "dai-do" else (0, 60, 35), base_rgb=fg, anim=True, F=FM)
    elif kind == "tag":
        k = it[6] if len(it) > 6 else "white"
        base = (25, 25, 35) if k == "white" else (255, 255, 255)
        text_seg(t, st, en, runs_of(it[2], base), it[3], it[4], it[5] if len(it) > 5 else 46, bg=TAGBG.get(k, TAGBG["white"]),
                 base_rgb=base, anim=True)
    else:
        col = tuple(it[6]) if len(it) > 6 else (255, 255, 255)
        text_seg(t, st, en, runs_of(it[2], col), it[3], it[4], it[5], stroke=(0, 0, 0), base_rgb=col, anim=True)
for t in LT: t.pop("_end")

# ---------- ghi draft ----------
draft = copy.deepcopy(TPL["top"])
TLID = uid(); now = int(time.time() * US)
draft.update(id=TLID, name="", duration=us(TOTAL), tracks=TRACKS, materials=MAT, fps=30.0,
             canvas_config={"ratio": "original", "width": CW, "height": CH, "background": None},
             create_time=0, update_time=0)
dname = NAME; dpath = f"{ROOT}/{dname}"
if os.path.exists(dpath):
    if "--ghi-de" not in args: sys.exit(f"Đã có dự án CapCut '{dname}' – thêm --ghi-de hoặc --ten khác")
    bk = f"{dpath}__cu_{time.strftime('%Y%m%d_%H%M%S')}"; os.rename(dpath, bk); print("dự án cũ đổi tên thành", bk)
os.makedirs(f"{dpath}/Timelines/{TLID}")
js = json.dumps(draft, ensure_ascii=False, separators=(",", ":"))
for p in ("draft_content.json", f"Timelines/{TLID}/draft_content.json"):
    open(f"{dpath}/{p}", "w", encoding="utf-8").write(js)
json.dump({"config": {"color_space": -1, "hdr_vivid": False, "mixed_track_mode_on": False, "render_index_track_mode_on": False,
                      "use_float_render": False}, "create_time": now, "id": uid(), "main_timeline_id": TLID,
           "timelines": [{"create_time": now, "id": TLID, "is_marked_delete": False, "name": "Dòng thời gian 01", "update_time": now}],
           "update_time": now, "version": 0}, open(f"{dpath}/Timelines/project.json", "w", encoding="utf-8"), ensure_ascii=False)
json.dump({"dockItems": [{"dockIndex": 0, "ratio": 1, "timelineIds": [TLID], "timelineNames": ["Dòng thời gian 01"]}],
           "layoutOrientation": 1}, open(f"{dpath}/timeline_layout.json", "w", encoding="utf-8"), ensure_ascii=False)
open(f"{dpath}/draft_settings", "w").write(f"[General]\ndraft_create_time={now // US}\ndraft_last_edit_time={now // US}\nreal_edit_seconds=0\nreal_edit_keys=0\n")
meta = copy.deepcopy(CC["meta"])
DID = uid()
meta.update(draft_fold_path=dpath, draft_id=DID, draft_name=dname, draft_root_path=ROOT.replace("/", "\\"),
            draft_cover="draft_cover.jpg", tm_draft_create=now, tm_draft_modified=now, tm_duration=us(TOTAL),
            draft_materials=[{"type": t, "value": []} for t in (0, 1, 2, 3, 6, 7, 8)], draft_timeline_materials_size_=0)
json.dump(meta, open(f"{dpath}/draft_meta_info.json", "w", encoding="utf-8"), ensure_ascii=False)
fr = os.path.join(WD, CFG.get("out", ""))
if os.path.exists(fr):   # ảnh bìa dự án = 1 khung của video đã dựng
    ff("-ss", "1", "-i", fr, "-frames:v", "1", "-vf", "scale=360:-2", f"{dpath}/draft_cover.jpg")

RM = f"{ROOT}/root_meta_info.json"
r = json.load(open(RM, encoding="utf-8"))
shutil.copyfile(RM, os.path.join(OUT, "root_meta_info.truoc.json"))
r["all_draft_store"] = [x for x in r["all_draft_store"] if x.get("draft_name") != dname]
e = copy.deepcopy(r["all_draft_store"][0]) if r["all_draft_store"] else {}
e.update(draft_cover=f"{dpath}/draft_cover.jpg", draft_fold_path=dpath, draft_id=DID, draft_json_file=f"{dpath}/draft_content.json",
         draft_name=dname, draft_root_path=ROOT, tm_draft_create=now, tm_draft_modified=now, tm_duration=us(TOTAL),
         draft_timeline_materials_size=0, draft_is_invisible=False, cloud_draft_sync=False)
r["all_draft_store"].insert(0, e); r["draft_ids"] = r.get("draft_ids", 0) + 1
json.dump(r, open(RM, "w", encoding="utf-8"), ensure_ascii=False)
print(f"XONG dự án CapCut '{dname}': {len(VT['segments'])} cảnh, {sum(len(t['segments']) for t in OT)} sticker/ảnh, "
      f"{len(TT['segments'])} phụ đề, {sum(len(t['segments']) for t in LT)} nhãn/chữ, 3 track âm thanh")
if skipped: print("CHƯA mang sang CapCut (vẫn có trong MP4):", ", ".join(skipped))
