# pod.py – khung "podcast lời khuyên" (phong cách podcast-loi-khuyen-nen-toi)
# Nền tối + dòng tên kênh + khung video bo góc + chữ đồ họa trong khung + phụ đề chạy chữ (xám -> trắng) + nhân vật.
# Cấu hình trong ke-hoach.json: khóa "podcast" (xem SKILL.md).
import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import fx

GREEN = (140, 235, 90, 255)
YEL = (255, 200, 70, 255)
REDC = (255, 110, 90, 255)
WH = (255, 255, 255, 255)
GRAY = (115, 115, 115, 255)
COL = {"xanh": GREEN, "vang": YEL, "do": REDC, "trang": WH, "xam": (150, 150, 150, 255)}
F = {}          # đường dẫn font: title, bold, text, italic, light
PANEL = None    # (x0, y0, w, h)


def setup(cfg, wd):
    import os
    global PANEL
    fonts = cfg.get("fonts", {})
    base = {"title": "Roboto_SemiCondensed-ExtraBold", "bold": "Roboto-Bold", "text": "Roboto-Medium",
            "italic": "Roboto-LightItalic", "light": "Roboto-Light"}
    for k in base:
        p = fonts.get(k)
        F[k] = (p if os.path.isabs(p) else os.path.join(wd, p)) if p else None
    PANEL = tuple(cfg.get("panel", [171, 195, 738, 1312]))


def font(kind, size):
    p = F.get(kind)
    if p:
        return ImageFont.truetype(p, size)
    return fx.font(size, {"title": b"Bold Condensed", "bold": b"Bold", "text": b"SemiBold",
                          "italic": b"Light", "light": b"Light"}[kind])


def blank():
    return Image.new("RGBA", (fx.W, fx.H), (0, 0, 0, 0))


def pcx():
    return PANEL[0] + PANEL[2] / 2


# ---------- nền + mặt nạ khung ----------
def background(cfg, path_bg, path_mask):
    W, H = fx.W, fx.H
    x0, y0, w, h = PANEL
    bg = Image.new("RGBA", (W, H), (10, 10, 10, 255))
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse([-200, 400, W + 200, 1600], fill=(30, 30, 30, 255))
    bg.alpha_composite(gl.filter(ImageFilter.GaussianBlur(220)))
    d = ImageDraw.Draw(bg)
    t1, t2 = cfg.get("header", ["GÓC ÔN THI ", "CÙNG CON"])
    f = font("title", cfg.get("header_size", 70))
    w1, w2 = d.textlength(t1, font=f), d.textlength(t2, font=f)
    x = (W - w1 - w2) / 2
    hy = cfg.get("header_y", 120)
    d.text((x, hy), t1, font=f, fill=WH, anchor="lm")
    d.text((x + w1, hy), t2, font=f, fill=GREEN, anchor="lm")
    ft = cfg.get("footer", [])
    if ft:
        d.text((W / 2, 1790), ft[0], font=font("title", 36), fill=(200, 200, 200, 255), anchor="mm")
    if len(ft) > 1:
        d.text((W / 2, 1836), ft[1], font=font("light", 28), fill=(125, 125, 125, 255), anchor="mm")
    bg.convert("RGB").save(path_bg)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=cfg.get("radius", 34), fill=255)
    m.save(path_mask)


def outline():
    x0, y0, w, h = PANEL
    img = blank()
    ImageDraw.Draw(img).rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=34, outline=(75, 75, 75, 255), width=2)
    return img, [x0, y0, x0 + w, y0 + h]


def mascot(path, hgt, x=None, y=None):
    x0, y0, w, h = PANEL
    e = Image.open(path).convert("RGBA")
    e = e.crop(e.getbbox())
    e = e.resize((int(e.width * hgt / e.height), hgt), Image.LANCZOS)
    x = x0 + w - e.width + 40 if x is None else x
    y = y0 + h - e.height + 20 if y is None else y
    img = blank()
    img.alpha_composite(e, (int(x), int(y)))
    return img, [x, y, x + e.width, y + e.height]


# ---------- chữ đồ họa trong khung ----------
def _text(d, xy, txt, f, col, anchor="mm", stroke=0):
    d.text(xy, txt, font=f, fill=col, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 170))


def gfx(kind, p):
    """Trả về (img, box). kind: title | chip | italic | qbox | card | strike | bubble | arrow | note | check"""
    img = blank()
    d = ImageDraw.Draw(img)
    cx = p.get("cx", pcx())
    cy = p["cy"]
    col = COL.get(p.get("color", "trang"), WH)
    if kind in ("title", "strike"):
        f = font("title", p.get("size", 90))
        if kind == "strike":
            col = COL.get(p.get("color", "xam"))
        _text(d, (cx, cy), p["text"], f, col, stroke=max(2, p.get("size", 90) // 34))
        w = d.textlength(p["text"], font=f)
        if kind == "strike":
            d.line([cx - w / 2 - 10, cy + 2, cx + w / 2 + 10, cy + 2], fill=REDC, width=max(5, p.get("size", 60) // 10))
        return img, [cx - w / 2 - 20, cy - p.get("size", 90), cx + w / 2 + 20, cy + p.get("size", 90)]
    if kind == "chip":
        s = p.get("size", 58)
        f = font("title", s)
        w = max(d.textlength(p["text"], font=f) + 60, p.get("w", 0))
        hh = s * 0.8
        d.rounded_rectangle([cx - w / 2, cy - hh, cx + w / 2, cy + hh], radius=20, fill=(20, 22, 18, 235), outline=col, width=5)
        _text(d, (cx, cy + 2), p["text"], f, col)
        return img, [cx - w / 2 - 10, cy - hh - 10, cx + w / 2 + 10, cy + hh + 10]
    if kind == "italic":
        f = font("italic", p.get("size", 42))
        col = COL.get(p.get("color", "vang"))
        _text(d, (cx, cy), p["text"], f, col)
        w = d.textlength(p["text"], font=f)
        return img, [cx - w / 2 - 10, cy - 40, cx + w / 2 + 10, cy + 40]
    if kind in ("qbox", "bubble"):
        s = p.get("size", 40)
        f = font("title", s)
        lines = p["lines"] if "lines" in p else [p["text"]]
        lh = int(s * 1.25)
        w = max(d.textlength(l, font=f) for l in lines) + 90
        hh = lh * len(lines) / 2 + s * 0.45
        if kind == "qbox":
            col = COL.get(p.get("color", "xanh"))
            d.rounded_rectangle([cx - w / 2, cy - hh, cx + w / 2, cy + hh], radius=int(min(hh, 46)), fill=(15, 20, 12, 215), outline=col, width=5)
            tc = WH
        else:
            d.rounded_rectangle([cx - w / 2, cy - hh, cx + w / 2, cy + hh], radius=28, fill=(250, 250, 250, 245))
            d.polygon([(cx - 40, cy + hh - 2), (cx - 10, cy + hh - 2), (cx - 50, cy + hh + 34)], fill=(250, 250, 250, 245))
            tc = (30, 30, 30, 255)
        for i, l in enumerate(lines):
            _text(d, (cx, cy - lh * (len(lines) - 1) / 2 + i * lh), l, f, tc)
        return img, [cx - w / 2 - 10, cy - hh - 10, cx + w / 2 + 10, cy + hh + 44]
    if kind == "card":
        x0, y0, pw, ph = PANEL
        L, R = x0 + 40, x0 + pw - 40
        hh = p.get("h", 68)
        col = COL.get(p.get("color", "xanh"))
        d.rounded_rectangle([L, cy - hh, R, cy + hh], radius=18, fill=(18, 20, 16, 225), outline=col, width=4)
        tx = L + 30
        if p.get("num"):
            r = 30
            d.ellipse([L + 22, cy - r, L + 22 + 2 * r, cy + r], fill=col)
            _text(d, (L + 22 + r, cy + 1), str(p["num"]), font("title", 40), (20, 20, 20, 255))
            tx = L + 22 + 2 * r + 22
        _text(d, (tx, cy - 22), p["title"], font("title", p.get("size", 46)), col, anchor="lm")
        if p.get("sub"):
            _text(d, (tx, cy + 28), p["sub"], font("light", 32), (225, 225, 225, 255), anchor="lm")
        return img, [L - 8, cy - hh - 8, R + 8, cy + hh + 8]
    if kind == "arrow":
        L = p.get("len", 70)
        d.line([cx, cy - L / 2, cx, cy + L / 2 - 14], fill=WH, width=6)
        d.polygon([(cx - 16, cy + L / 2 - 20), (cx + 16, cy + L / 2 - 20), (cx, cy + L / 2 + 4)], fill=WH)
        return img, [cx - 30, cy - L / 2 - 10, cx + 30, cy + L / 2 + 14]
    if kind == "note":
        x = p["x"]
        col = COL.get(p.get("color", "trang"))
        for i, l in enumerate(p["lines"]):
            _text(d, (x, cy - 20 + i * 42), l, font("text" if i == 0 else "light", 34 if i == 0 else 30),
                  col if i == 0 else (210, 210, 210, 255), anchor="lm")
        return img, [x - 10, cy - 50, x + 440, cy + 70]
    if kind == "check":
        s = p.get("size", 44)
        f = font("bold", s)
        x = p.get("x", PANEL[0] + 60)
        w = d.textlength(p["text"], font=f) + s + 60
        hh = s * 0.85
        col = COL.get(p.get("color", "xanh"))
        d.rounded_rectangle([x, cy - hh, x + w, cy + hh], radius=16, fill=(18, 20, 16, 225), outline=col, width=4)
        e = fx.emoji("✅", int(s * 0.95))
        img.alpha_composite(e, (int(x + 18), int(cy - e.height / 2)))
        _text(d, (x + 30 + e.width, cy + 1), p["text"], f, WH, anchor="lm")
        return img, [x - 8, cy - hh - 8, x + w + 8, cy + hh + 8]
    raise ValueError(kind)


# ---------- phụ đề chạy chữ ----------
class Karaoke(fx.El):
    """Một cụm phụ đề 1–2 dòng; chữ đã đọc trắng, chưa đọc xám. Vẽ khi cần (không giữ ảnh)."""

    def __init__(self, lines, times, start, end, cy, size=50):
        super().__init__(None, None, start, end, "static")
        self.lines, self.times, self.cy, self.size = lines, times, cy, size

    def lit(self, t):
        return sum(1 for x in self.times if x <= t + 1e-6)

    def state(self, t, n):
        if not (self.start <= t < self.end):
            return None
        return ("k", id(self), self.lit(t))

    def render(self, t):
        img = blank()
        d = ImageDraw.Draw(img)
        f = font("text", self.size)
        k = self.lit(t)
        idx = 0
        lh = int(self.size * 1.36)
        for li, ws in enumerate(self.lines):
            line = " ".join(ws)
            x = (fx.W - d.textlength(line, font=f)) / 2
            y = self.cy - lh * (len(self.lines) - 1) / 2 + li * lh
            for w in ws:
                d.text((x, y), w, font=f, fill=WH if idx < k else GRAY, anchor="lm")
                x += d.textlength(w + " ", font=f)
                idx += 1
        return img
