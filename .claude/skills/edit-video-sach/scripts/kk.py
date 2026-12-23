# kk.py – phong cách do-hoa-giai-thich-nen-xanh-tim: đồ họa giải thích nền xanh tím, tiêu đề vàng, khung clip bo góc viền trắng,
# thanh bước 1–2–3, nhân vật + bong bóng thoại (phụ đề), thẻ tổng kết "Chụp màn hình nhé".
# Cấu hình: khóa "explainer" trong ke-hoach.json (xem SKILL.md). Dùng bởi dung.py.
import os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import fx

YEL, ORG, DARK, WHT, INK, PINK, GRN = (255, 214, 70), (245, 120, 30), (22, 26, 70), (255, 255, 255), (30, 34, 90), (240, 80, 140), (40, 180, 90)
NAVY1, NAVY2 = (28, 36, 110), (40, 52, 150)
F = {}
BOX = [190, 570, 890, 1210]


def setup(cfg, wd):
    global BOX
    fonts = cfg.get("fonts", {})
    for k in ("black", "bold"):
        p = fonts.get(k)
        F[k] = (p if os.path.isabs(p) else os.path.join(wd, p)) if p else None
    BOX = cfg.get("box", BOX)


def font(kind, size):
    if F.get(kind):
        return ImageFont.truetype(F[kind], size)
    return fx.font(size, b"Bold")


def blank():
    return Image.new("RGBA", (fx.W, fx.H), (0, 0, 0, 0))


def background(cfg, path):
    W, H = fx.W, fx.H
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(NAVY2[i] * (1 - t) + NAVY1[i] * t) for i in range(3)))
    L = blank(); ld = ImageDraw.Draw(L); random.seed(3)
    cols = [(230, 80, 80), (255, 200, 60), (80, 200, 120), (90, 140, 255), (255, 140, 60)]
    for _ in range(28):
        x, y, s = random.randint(0, W), random.randint(0, H), random.randint(26, 60)
        ld.rounded_rectangle([x, y, x + s, y + s], 8, fill=random.choice(cols) + (60,))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(3)))
    G = blank(); ImageDraw.Draw(G).ellipse([-300, H - 360, W + 300, H + 680], fill=(70, 40, 90, 255)); im.alpha_composite(G)
    im.convert("RGB").save(path)


def mask(w, h, path, rad=36):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], rad, fill=255)
    m.save(path)


def _bbox(im):
    b = im.getbbox() or (0, 0, 1, 1)
    return [b[0], b[1], b[2], b[3]]


def _pill(im, cx, cy, t, f, bg, fg, pad=(34, 18), r=26, outline=None, shadow=True, x0=None, em=None, emsize=None):
    d = ImageDraw.Draw(im)
    w = d.textlength(t, font=f); h = f.size
    es = emsize or int(h * 1.05); ew = (fx.emoji(em, es).width + 12) if em else 0
    tw = w + ew
    if x0 is not None: cx = x0 + tw / 2 + pad[0]
    b = [cx - tw / 2 - pad[0], cy - h / 2 - pad[1], cx + tw / 2 + pad[0], cy + h / 2 + pad[1]]
    L = blank(); ld = ImageDraw.Draw(L)
    if shadow: ld.rounded_rectangle([b[0], b[1] + 8, b[2], b[3] + 8], r, fill=(0, 0, 0, 90))
    ld.rounded_rectangle(b, r, fill=bg, outline=outline, width=4 if outline else 0)
    im.alpha_composite(L)
    ImageDraw.Draw(im).text((cx - tw / 2 + w / 2, cy + 2), t, font=f, fill=fg, anchor="mm")
    if em:
        e = fx.emoji(em, es); im.alpha_composite(e, (int(cx - tw / 2 + w + 12), int(cy - es / 2)))
    return b


def _lead_emoji_pill(im, cx, cy, em, t, f, bg, fg, **kw):
    """pill có emoji ĐỨNG TRƯỚC chữ (dùng cho ⚡ – font không có ký tự này)"""
    d = ImageDraw.Draw(im); es = int(f.size * 0.95)
    e = fx.emoji(em, es); w = d.textlength(t, font=f); tw = e.width + 10 + w
    pad = kw.get("pad", (30, 16)); r = kw.get("r", 22)
    x0 = kw.get("x0"); cx = x0 + tw / 2 + pad[0] if x0 is not None else cx
    b = [cx - tw / 2 - pad[0], cy - f.size / 2 - pad[1], cx + tw / 2 + pad[0], cy + f.size / 2 + pad[1]]
    L = blank(); ld = ImageDraw.Draw(L)
    if kw.get("shadow", True): ld.rounded_rectangle([b[0], b[1] + 6, b[2], b[3] + 6], r, fill=(0, 0, 0, 80))
    ld.rounded_rectangle(b, r, fill=bg, outline=kw.get("outline"), width=3 if kw.get("outline") else 0)
    im.alpha_composite(L)
    im.alpha_composite(e, (int(cx - tw / 2), int(cy - es / 2)))
    ImageDraw.Draw(im).text((cx - tw / 2 + e.width + 10 + w / 2, cy + 2), t, font=f, fill=fg, anchor="mm")


def _wrap(text, f, maxw):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t.replace("*", ""), font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    for i in range(len(lines) - 1):   # cụm *…* vắt qua 2 dòng: đóng ở dòng trên, mở lại ở dòng dưới
        if lines[i].count("*") % 2: lines[i] += "*"; lines[i + 1] = "*" + lines[i + 1]
    return lines


def _rich_line(im, cx, cy, line, f):
    """chữ giữa *…* tô cam"""
    parts, hot = [], False
    for k, seg in enumerate(line.split("*")):
        if seg: parts.append((seg, hot))
        hot = not hot
    d = ImageDraw.Draw(im); tw = sum(d.textlength(s, font=f) for s, _ in parts); x = cx - tw / 2
    for s, h in parts:
        d.text((x, cy), s, font=f, fill=(ORG if h else INK) + (255,), anchor="lm"); x += d.textlength(s, font=f)


def gfx(kind, p):
    """Trả về (ảnh RGBA cả khung, box)."""
    im = blank(); d = ImageDraw.Draw(im)
    if kind == "corner":       # nhãn cam góc trên trái: {"text": "LỚP 10"}
        _lead_emoji_pill(im, 0, p.get("cy", 150), "⚡", p["text"], font("black", 36), ORG + (255,), WHT, x0=60, r=16)
    elif kind == "series":     # viên thuốc tên series: {"text"}
        _lead_emoji_pill(im, 540, p.get("cy", 250), "⚡", p["text"], font("bold", 38), (255, 255, 255, 40), WHT,
                         outline=(200, 205, 240, 200), shadow=False, r=26)
    elif kind == "title":      # tiêu đề vàng: {"text", "em"?, "size"?}
        _pill(im, 540, p.get("cy", 370), p["text"], font("black", p.get("size", 68)), YEL + (255,), INK, r=30, em=p.get("em"), emsize=74)
    elif kind == "sub":        # dòng phụ: {"text", "color"? vang|trang}
        _pill(im, 540, p.get("cy", 480), p["text"], font("bold", p.get("size", 46)), DARK + (255,),
              YEL if p.get("color", "vang") == "vang" else WHT, outline=ORG + (255,), r=22, em=p.get("em"))
    elif kind == "frame":      # viền trắng + bóng quanh khung clip: {"box"?}
        x0, y0, x1, y1 = p.get("box", BOX)
        sh = blank(); ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 14, x1, y1 + 14], 40, fill=(0, 0, 0, 110))
        sh = sh.filter(ImageFilter.GaussianBlur(8))
        cut = Image.new("L", im.size, 255); ImageDraw.Draw(cut).rounded_rectangle([x0, y0, x1, y1], 36, fill=0)
        sh.putalpha(Image.composite(sh.getchannel("A"), Image.new("L", im.size, 0), cut)); im.alpha_composite(sh)
        ImageDraw.Draw(im).rounded_rectangle([x0, y0, x1, y1], 36, outline=WHT + (255,), width=8)
    elif kind == "chip":       # thẻ trắng nhỏ: {"text", "em"?, "cx", "cy", "color"? trang|cam|do|xanh}
        bg = {"trang": WHT, "cam": ORG, "do": (225, 50, 60), "xanh": GRN}[p.get("color", "trang")]
        fg = INK if p.get("color", "trang") == "trang" else WHT
        f = font("black", p.get("size", 38))
        if p.get("em"):
            _lead_emoji_pill(im, p["cx"], p["cy"], p["em"], p["text"], f, bg + (250,), fg, r=24, pad=(24, 16))
        else:
            _pill(im, p["cx"], p["cy"], p["text"], f, bg + (250,), fg, pad=(26, 16), r=24)
    elif kind == "steps":      # thanh bước: {"labels": [..3], "on": idx|null, "done": [idx..], "cy"?}
        labels = p.get("labels", ["?", "?", "?"]); n = len(labels); cy = p.get("cy", 1310)
        bw, gap = 300, 24; x0 = (fx.W - (n * bw + (n - 1) * gap)) // 2
        for i, lab in enumerate(labels):
            bx = x0 + i * (bw + gap); hot = p.get("on") == i; dn = i in p.get("done", [])
            L = blank(); ld = ImageDraw.Draw(L)
            ld.rounded_rectangle([bx, cy - 60, bx + bw, cy + 60], 22, fill=(ORG if hot else WHT) + (255 if hot else 40,),
                                 outline=WHT + (255 if hot else 120,), width=4)
            im.alpha_composite(L)
            ImageDraw.Draw(im).text((bx + bw / 2 - (24 if dn else 0), cy - 20), str(i + 1), font=font("black", 52), fill=WHT, anchor="mm")
            ImageDraw.Draw(im).text((bx + bw / 2, cy + 35), lab, font=font("bold", 30), fill=WHT, anchor="mm")
            if dn: im.alpha_composite(fx.emoji("✅", 40), (bx + bw // 2 + 6, cy - 42))
    elif kind == "bubble":     # bong bóng thoại = phụ đề: {"text"} (*…* tô cam), tự xuống dòng
        x0, y0, x1, y1 = p.get("rect", [370, 1450, 1010, 1700])
        f = font("black", p.get("size", 46)); lines = _wrap(p["text"], f, x1 - x0 - 70)
        lh = int(f.size * 1.28); hh = max(y1 - y0, len(lines) * lh + 60)
        yc = (y0 + y1) / 2; y0b, y1b = yc - hh / 2, yc + hh / 2
        ImageDraw.Draw(im).rounded_rectangle([x0, y0b, x1, y1b], 40, fill=WHT + (255,))
        ImageDraw.Draw(im).polygon([(x0 + 2, yc + 25), (x0 - 40, yc + 65), (x0 + 10, yc + 55)], fill=WHT + (255,))
        ty = yc - (len(lines) - 1) * lh / 2
        for i, ln in enumerate(lines): _rich_line(im, (x0 + x1) / 2, ty + i * lh, ln, f)
    elif kind == "summary":    # thẻ tổng kết: {"title", "head", "rows": [[em, chữ đậm, chữ phụ]], "foot"?}
        _pill(im, 540, p.get("title_cy", 370), p.get("title", "Chụp màn hình nhé"), font("black", 66), YEL + (255,), INK, r=30, em=p.get("em", "📸"), emsize=72)
        rows = p["rows"]; top = p.get("top", 450); rh = p.get("rh", 170); bot = top + 120 + len(rows) * (rh + 20) + (70 if p.get("foot") else 20)
        L = blank(); ImageDraw.Draw(L).rounded_rectangle([60, top + 10, 1020, bot + 10], 40, fill=(0, 0, 0, 90)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(6)))
        dd = ImageDraw.Draw(im); dd.rounded_rectangle([60, top, 1020, bot], 40, fill=WHT + (255,))
        dd.text((540, top + 65), p.get("head", ""), font=font("black", 50), fill=INK, anchor="mm")
        for i, (em, a, b) in enumerate(rows):
            y = top + 120 + i * (rh + 20)
            dd.rounded_rectangle([100, y, 980, y + rh], 26, fill=((255, 236, 220) if i % 2 == 0 else (232, 234, 248)) + (255,))
            im.alpha_composite(fx.emoji(em, int(rh * 0.53)), (130, int(y + rh * 0.23)))
            dd.text((260, y + rh * 0.33), a, font=font("black", 50), fill=ORG, anchor="lm")
            dd.text((260, y + rh * 0.7), b, font=font("bold", 34), fill=INK, anchor="lm")
        if p.get("foot"): dd.text((540, bot - 45), p["foot"], font=font("bold", 34), fill=(90, 95, 130), anchor="mm")
    elif kind == "row_check":  # dấu ✅ cho hàng i của thẻ tổng kết: {"i", "rows"}
        rh = p.get("rh", 170); y = p.get("top", 450) + 120 + p["i"] * (rh + 20)
        im.alpha_composite(fx.emoji("✅", 70), (880, int(y + rh / 2 - 35)))
    elif kind == "pink":       # nhãn hồng nghiêng: {"text", "em"?, "cy"}
        L = blank(); _pill(L, 540, p.get("cy", 1110), p["text"], font("black", p.get("size", 52)), PINK + (255,), WHT, r=24, em=p.get("em"))
        im.alpha_composite(L.rotate(3, center=(540, p.get("cy", 1110)), resample=Image.BICUBIC))
    elif kind == "podium":     # 1 bục: {"cx", "top", "bottom", "n", "color"}
        cx, top, bot = p["cx"], p["top"], p.get("bottom", 1210)
        d.rounded_rectangle([cx - 130, top, cx + 130, bot], 20, fill=tuple(p["color"]) + (255,), outline=WHT + (255,), width=6)
        d.text((cx, top + 90), str(p["n"]), font=font("black", 110), fill=INK, anchor="mm")
    elif kind == "qmark":      # bong bóng "?": {"cx", "cy", "r"?}
        r = p.get("r", 60)
        d.ellipse([p["cx"] - r, p["cy"] - r, p["cx"] + r, p["cy"] + r], fill=(255, 255, 255, 240))
        d.text((p["cx"], p["cy"]), "?", font=font("black", int(r * 1.5)), fill=ORG, anchor="mm")
    elif kind == "confetti":   # pháo giấy quanh khung: {"seed"?}
        random.seed(p.get("seed", 1)); x0, y0, x1, y1 = p.get("box", BOX)
        for _ in range(40):
            x = random.choice([random.randint(x0 - 120, x0 + 40), random.randint(x1 - 40, x1 + 120), random.randint(x0, x1)])
            y = random.randint(y0 - 120, y0 + 60) if x0 < x < x1 else random.randint(y0 - 100, y1)
            s = random.randint(10, 22)
            d.rectangle([x, y, x + s, y + s * 0.6], fill=random.choice([YEL, ORG, PINK, GRN, (90, 160, 255)]) + (255,))
    elif kind == "image":      # ảnh (nhân vật…): {"file", "h", "x", "y"}
        m = Image.open(p["file"]).convert("RGBA"); m = m.crop(m.getbbox())
        m = m.resize((int(m.width * p["h"] / m.height), p["h"]), Image.LANCZOS); im.alpha_composite(m, (p["x"], p["y"]))
    return im, _bbox(im)
