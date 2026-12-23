# neo.py – phong cách neon-do-hoa-chia-phan: đồ họa neon trên nền xanh đen, chia phần 01–05, cảnh thật trong khung viền neon.
# Cấu hình: khóa "neon" trong ke-hoach.json (xem SKILL.md). Dùng bởi dung.py.
import os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import fx

COL = {"vang": (255, 200, 40), "xanh": (60, 200, 255), "hong": (255, 70, 120), "la": (120, 235, 120),
       "trang": (245, 245, 245), "xam": (150, 160, 180)}
BG = (9, 12, 22)
F = {}


def setup(cfg, wd):
    fonts = cfg.get("fonts", {})
    for k in ("title", "bold", "text"):
        p = fonts.get(k)
        F[k] = (p if os.path.isabs(p) else os.path.join(wd, p)) if p else None


def font(kind, size):
    if F.get(kind):
        return ImageFont.truetype(F[kind], size)
    return fx.font(size, {"title": b"Bold Condensed", "bold": b"Bold", "text": b"SemiBold"}[kind])


def c(name):
    return COL.get(name, COL["trang"]) if isinstance(name, str) else tuple(name)


def blank():
    return Image.new("RGBA", (fx.W, fx.H), (0, 0, 0, 0))


def background(cfg, path):
    W, H = fx.W, fx.H
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 90): d.line([x, 0, x, H], fill=(16, 21, 36))
    for y in range(0, H, 90): d.line([0, y, W, y], fill=(16, 21, 36))
    random.seed(3)
    for _ in range(70):
        d.point((random.randrange(W), random.randrange(H)), fill=(70, 80, 110))
    if cfg.get("corner"):
        d.text((W - 60, 95), cfg["corner"], font=font("bold", 26), fill=(150, 155, 170), anchor="rm")
    im.save(path)


def mask(w, h, path, rad=26):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], rad, fill=255)
    m.save(path)


# ---------- nét vẽ ----------
def _glow(im, xy, txt, f, col, anchor="mm", r=14, k=2):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).text(xy, txt, font=f, fill=col + (255,), anchor=anchor)
    g = lay.filter(ImageFilter.GaussianBlur(r))
    for _ in range(k): im.alpha_composite(g)
    ImageDraw.Draw(im).text(xy, txt, font=f, fill=tuple(min(255, v + 60) for v in col) + (255,), anchor=anchor)


def _box(im, box, col, rad=22, w=4, fill=None):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, rad, outline=col + (255,), width=w + 4)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(im).rounded_rectangle(box, rad, outline=col + (255,), width=w, fill=fill)


def _line(im, a, b, col, w=6):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).line([a, b], fill=col + (255,), width=w + 6)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(9)))
    ImageDraw.Draw(im).line([a, b], fill=col + (255,), width=w)


def tri_pts(cx, cy, s):
    return [(cx, cy - s), (cx + s * 0.87, cy + s * 0.5), (cx - s * 0.87, cy + s * 0.5)]


def gfx(kind, p):
    W, H = fx.W, fx.H
    im = blank(); d = ImageDraw.Draw(im)
    cx = p.get("cx", W / 2)
    if kind == "glow":
        _glow(im, (cx, p["cy"]), p["text"], font(p.get("font", "title"), p.get("size", 90)), c(p.get("color", "trang")),
              p.get("anchor", "mm"), p.get("r", 14), p.get("k", 2))
    elif kind == "strike":
        f = font("title", p.get("size", 60)); t = p["text"]; tw = d.textlength(t, font=f)
        d.text((cx, p["cy"]), t, font=f, fill=c("xam"), anchor="mm")
        d.line([cx - tw / 2 - 10, p["cy"] + 2, cx + tw / 2 + 10, p["cy"] + 2], fill=c("hong"), width=8)
    elif kind == "emoji":
        n, sz, gap = p.get("n", 1), p.get("size", 150), p.get("gap", 175)
        e = fx.emoji(p["ch"], sz)
        for i in range(n):
            im.alpha_composite(e, (int(cx - (n - 1) * gap / 2 + i * gap - e.width / 2), int(p["cy"] - e.height / 2)))
    elif kind == "arrow":
        y = p["cy"]; col = c(p.get("color", "vang"))
        d.polygon([(cx - 34, y - 28), (cx + 34, y - 28), (cx, y + 27)], fill=col)
    elif kind == "frame":
        _box(im, p["box"], c(p.get("color", "vang")), 26, 4)
    elif kind == "header":
        x = 70
        for i, (t, cn) in enumerate(p.get("chips", [])):
            col = c(cn); f = font("title", 40); w = d.textlength(t, font=f) + 34
            _box(im, [x, 200, x + w, 260], col, 14, 3, (14, 18, 30, 255))
            ImageDraw.Draw(im).text((x + w / 2, 231), t, font=f, fill=col, anchor="mm")
            x += w
            if i < len(p["chips"]) - 1:
                ImageDraw.Draw(im).polygon([(x + 12, 220), (x + 12, 240), (x + 26, 230)], fill=c("xam")); x += 38
        col = c(p.get("color", "vang"))
        _glow(im, (70, 345), p["num"], font("title", 150), col, "lm", 16, 2)
        d = ImageDraw.Draw(im)
        tf = font("title", 64)
        while d.textlength(p["title"], font=tf) > W - 360 and tf.size > 40:
            tf = font("title", tf.size - 2)
        d.text((300, 320), p["title"], font=tf, fill=c("trang"), anchor="lm")
        if p.get("sub"):
            d.text((302, 385), p["sub"], font=font("bold", 40), fill=col, anchor="lm")
        if p.get("bar"):
            d.rounded_rectangle([60, 440, W - 60, 520], 16, fill=(18, 24, 40), outline=(40, 48, 70), width=2)
            d.polygon([(90, 466), (90, 494), (112, 480)], fill=col)
            d.text((130, 480), p["bar"], font=font("text", 36), fill=(220, 225, 235), anchor="lm")
    elif kind == "bar":
        col = c(p.get("color", "vang"))
        d.rounded_rectangle([60, 440, W - 60, 520], 16, fill=(18, 24, 40), outline=(40, 48, 70), width=2)
        d.polygon([(90, 466), (90, 494), (112, 480)], fill=col)
        d.text((130, 480), p["text"], font=font("text", 36), fill=(220, 225, 235), anchor="lm")
    elif kind == "pill":
        col = c(p.get("color", "vang")); f = font("title", p.get("size", 52)); t = p["text"]
        w = max(d.textlength(t, font=f) + 80, p.get("w", 0)); h = p.get("size", 52) * 0.85
        _box(im, [cx - w / 2, p["cy"] - h, cx + w / 2, p["cy"] + h], col, 20, 4, (14, 18, 30, 235))
        ImageDraw.Draw(im).text((cx, p["cy"] + 2), t, font=f, fill=col, anchor="mm")
    elif kind == "edge":
        pts = tri_pts(p["cx"], p["cy"], p["s"]); i = p["i"]
        _line(im, pts[i], pts[(i + 1) % 3], c(p.get("color", "vang")), p.get("w", 6))
    elif kind == "cap":
        f = font("text", p.get("size", 46)); t = p["text"]
        while d.textlength(t, font=f) > W - 120 and f.size > 34:
            f = font("text", f.size - 2)
        d.text((cx, p.get("cy", 1610)), t, font=f, fill=c("trang"), anchor="mm", stroke_width=3, stroke_fill=BG)
    elif kind == "progress":
        n, k = p.get("n", 5), p["k"]; cols = [c(x) for x in ("vang", "xanh", "hong", "la", "vang", "xanh")]
        x0 = W / 2 - (n - 1) * 70 / 2
        for i in range(n):
            px, py = x0 + i * 70, 1840
            pts = [(px, py - 26), (px + 24, py + 16), (px - 24, py + 16)]
            if i < k: d.polygon(pts, fill=cols[i] + (220,))
            else: d.polygon(pts, outline=(90, 95, 115), width=2)
            d.text((px, py + 4), str(i + 1), font=font("bold", 20), fill=(20, 20, 20) if i < k else (120, 125, 140), anchor="mm")
    elif kind == "image":
        e = Image.open(p["file"]).convert("RGBA"); e = e.crop(e.getbbox())
        e = e.resize((int(e.width * p["h"] / e.height), p["h"]), Image.LANCZOS)
        im.alpha_composite(e, (int(p.get("x", W - e.width - 30)), int(p.get("y", 1700))))
    else:
        raise ValueError(kind)
    bb = im.getbbox() or (0, 0, 1, 1)
    return im, [bb[0], bb[1], bb[2], bb[3]]
