# Lớp chữ có hiệu ứng cho phong cách hook-noi-dau-phu-de-hop-xam (1080x1920)
import math, os
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

APPDATA = os.environ.get("LOCALAPPDATA", "").replace("\\", "/")   # nơi CapCut lưu font tải về
FONT = "C:/Windows/Fonts/bahnschrift.ttf"
EMOJI = "C:/Windows/Fonts/seguiemj.ttf"
W, H = 1080, 1920


def set_size(w, h):
    """Đổi khung (ví dụ 3:4 = 1080x1440). Gọi trước khi tạo phần tử."""
    global W, H
    W, H = w, h
WHITE = (255, 255, 255, 255)
YELLOW = (255, 214, 0, 255)
RED = (255, 65, 65, 255)
RED_BG = (225, 25, 35, 255)
BLACK = (0, 0, 0, 255)
DARK = (25, 25, 35, 255)
CYAN = (90, 235, 255, 255)
FPS = 30


@lru_cache(None)
def font(size, var=b"SemiBold Condensed"):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(var)
    return f


@lru_cache(None)
def emoji(ch, h):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (260, 200), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 20), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    r = h / im.height
    return im.resize((max(1, int(im.width * r)), h), Image.LANCZOS)


class Strike(tuple):
    """màu của chữ gạch ngang ([gach:…] – cách cũ); draw_rich kẻ vạch ngang qua chữ"""


def parse(line, base=WHITE):
    """'abc [vang:x] [do:y] [gach:z] [e:😱]' -> [(kind, text, color)]"""
    out, i = [], 0
    while i < len(line):
        j = line.find("[", i)
        if j < 0:
            out.append(("t", line[i:], base)); break
        if j > i:
            out.append(("t", line[i:j], base))
        k = line.find("]", j)
        tag, txt = line[j + 1:k].split(":", 1)
        if tag == "e":
            out.append(("e", txt, None))
        elif tag == "gach":
            out.append(("t", txt, Strike(RED)))
        else:
            out.append(("t", txt, YELLOW if tag == "vang" else RED if tag == "do" else CYAN if tag == "xanh" else base))
        i = k + 1
    return out


def run_width(d, parts, f, eh):
    w = 0
    for k, t, _ in parts:
        w += d.textlength(t, font=f) if k == "t" else emoji(t, eh).width + 8
    return w


def draw_rich(img, d, parts, f, x, cy, eh, stroke=0, stroke_fill=BLACK):
    for k, t, c in parts:
        if k == "t":
            d.text((x, cy), t, font=f, fill=c, anchor="lm", stroke_width=stroke, stroke_fill=stroke_fill)
            tw = d.textlength(t, font=f)
            if isinstance(c, Strike):
                lw = max(3, f.size // 11)
                d.line([x + d.textlength(t[:len(t) - len(t.lstrip())], font=f), cy + 1,
                        x + d.textlength(t.rstrip(), font=f), cy + 1], fill=tuple(c), width=lw)
            x += tw
        else:
            e = emoji(t, eh)
            img.alpha_composite(e, (int(x + 4), int(cy - eh / 2)))
            x += e.width + 8
    return x


# ---------- phần tử tĩnh (ảnh đầy khung) ----------
def subtitle(lines, cy=1300, size=58, style="dark"):
    """style dark: hộp xám bo góc chữ trắng (hook-noi-dau-phu-de-hop-xam); light: hộp trắng mờ góc vuông, chữ đen in hoa (khung-3-4-mo-bang-uu-dai)"""
    if style == "light":
        return subtitle_light(lines, cy, size)
    if style == "pop":
        return subtitle_pop(lines, cy, size)
    if style == "box":
        return subtitle_box(lines, cy, size)
    if style == "oswald":   # vlog-goc-hoc-tap-tuyet-chieu bản người dùng duyệt (TLH_26_v2): Oswald-Bold, hộp đen 50% bo góc
        return subtitle_box(lines, cy, size, oswald=True)
    if style == "tin":      # ban-tin-de-thi-bay-sai, phần đề: thanh xanh đậm có vạch vàng, 1 dòng
        return subtitle_tin(lines, cy, size)
    if style == "vangdo":   # ban-tin-de-thi-bay-sai, phần sách: Oswald vàng viền đỏ dày + viền trắng ngoài
        return subtitle_vangdo(lines, cy, size)
    if style == "hoptrang": # ban-tin-de-thi-bay-sai, cầu nối: hộp trắng bo góc chữ đen
        return subtitle_hopvang(lines, cy, size, (255, 255, 255, 255))
    if style == "hopvang":  # ba-y-nen-ke-o-hop-vang: hộp vàng bo góc, chữ đen Oswald
        return subtitle_hopvang(lines, cy, size)
    if style == "mont":     # bai-giang-tieng-anh-icon-net-nen-xanh-dem: Montserrat trắng viền xanh đen, không hộp
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img); f = mont(size)
        for i, l in enumerate(lines):
            p = parse(l); draw_rich(img, d, p, f, (W - run_width(d, p, f, size)) / 2, cy + (i - (len(lines) - 1) / 2) * size * 1.3, size, stroke=max(3, round(size * 0.08)), stroke_fill=(8, 12, 28, 255))
        return img
    if style == "nhay":     # bang-xanh-anh-dan-phu-de-nhay-chu: 1–3 chữ in hoa nghiêng, chữ đang đọc màu vàng, không hộp
        return subtitle_nhay(lines, cy, size)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(size)
    eh = int(size * 0.95)
    lh = int(size * 1.25)
    parsed = [parse(l) for l in lines]
    widths = [run_width(d, p, f, eh) for p in parsed]
    bw, bh = max(widths) + 56, lh * len(lines) + 34
    x0, y0 = (W - bw) / 2, cy - bh / 2
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=22, fill=(40, 40, 40, 175))
    y = y0 + 17
    for p, w in zip(parsed, widths):
        draw_rich(img, d, p, f, (W - w) / 2, y + lh / 2, eh)
        y += lh
    return img


def _split_balanced(line):
    """chia 1 dòng thành 2 dòng gần bằng nhau theo từ, không cắt giữa thẻ [..]"""
    toks, cur, depth = [], "", 0
    for ch in line:
        depth += (ch == "[") - (ch == "]")
        if ch == " " and depth == 0:
            toks.append(cur); cur = ""
        else:
            cur += ch
    toks.append(cur)
    if len(toks) < 2:
        return [line]
    best = min(range(1, len(toks)), key=lambda k: abs(len(" ".join(toks[:k])) - len(" ".join(toks[k:]))))
    a, b = " ".join(toks[:best]), " ".join(toks[best:])
    # thẻ màu bị tách giữa 2 dòng: đóng ở dòng trên, mở lại ở dòng dưới
    if a.count("[") > a.count("]"):
        tag = a[a.rfind("[") + 1:].split(":", 1)[0]
        a, b = a + "]", f"[{tag}:" + b
    return [a, b]


OSWALD = APPDATA + "/CapCut/User Data/Cache/effect/7182504807289065985/0a5333de6f4d592cb2d2390d68b31efb/Oswald-Bold.ttf"


def subtitle_box(lines, cy, size, oswald=False):
    """Hộp xám đậm mờ bo góc lớn, chữ trắng to SemiBold SemiCondensed (mẫu người dùng 19/12/2026).
    Dòng quá rộng tự chia 2 dòng; vẫn nhận [vang:] [do:] [xanh:] [gach:] [e:]."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if oswald and os.path.exists(OSWALD):   # font phụ đề CapCut của người dùng (thiếu thì về Bahnschrift)
        f = ImageFont.truetype(OSWALD, size)
    else:
        f = font(size, b"SemiBold SemiCondensed")
    eh, lh, px, py = int(size * 0.95), int(size * 1.22), int(size * 0.62), int(size * 0.42)
    maxw = W - 2 * px - 80
    out = []
    for l in lines:
        out += _split_balanced(l) if run_width(d, parse(l), f, eh) > maxw else [l]
    parsed = [parse(l) for l in out]
    widths = [run_width(d, p, f, eh) for p in parsed]
    bw, bh = max(widths) + 2 * px, lh * len(out) + 2 * py - int(size * 0.2)
    x0, y0 = (W - bw) / 2, cy - bh / 2
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=int(size * (0.3 if oswald else 0.42)),
                        fill=(0, 0, 0, 128) if oswald else (38, 36, 40, 185))
    y = y0 + py - int(size * 0.1)
    for p, w in zip(parsed, widths):   # oswald: viền đen mảnh như người dùng đặt trên CapCut (độ dày 0.056)
        draw_rich(img, d, p, f, (W - w) / 2, y + lh / 2, eh, stroke=max(2, round(size * 0.055)) if oswald else 0)
        y += lh
    return img


def subtitle_tin(lines, cy, size):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    lh = int(size * 1.35); ps = [parse(l) for l in lines]; w0 = W - 180
    while size > 34 and max(run_width(d, p, osw(size), size) for p in ps) > w0 - 60: size -= 2
    f = osw(size); y0, y1 = cy - lh * len(lines) / 2 - 16, cy + lh * len(lines) / 2 + 16
    d.rounded_rectangle([90, y0, W - 90, y1], 18, fill=(12, 32, 84, 240)); d.rounded_rectangle([90, y0 + 12, 100, y1 - 12], 5, fill=(255, 206, 60, 255))
    for i, p in enumerate(ps): draw_rich(img, d, p, f, (W - run_width(d, p, f, size)) / 2, cy + (i - (len(ps) - 1) / 2) * lh, size)
    return img


def subtitle_vangdo(lines, cy, size):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img); f, lh = osw(size), int(size * 1.4)
    ps = [parse(l, (255, 226, 40, 255)) for l in lines]
    for st, sf in ((size * 0.2, WHITE), (size * 0.12, (150, 18, 22, 255))):
        for i, p in enumerate(ps): draw_rich(img, d, p, f, (W - run_width(d, p, f, size)) / 2, cy + (i - (len(ps) - 1) / 2) * lh, size, stroke=round(st), stroke_fill=sf)
    return img


def subtitle_hopvang(lines, cy, size, nen=(255, 216, 0, 255)):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f = osw(size); eh, lh = int(size * 0.95), int(size * 1.38)
    ps = [parse(l, BLACK) for l in lines]; ws = [run_width(d, p, f, eh) for p in ps]
    bw, bh = max(ws) + size * 1.3, lh * len(lines) + size * 0.75
    d.rounded_rectangle([(W - bw) / 2, cy - bh / 2, (W + bw) / 2, cy + bh / 2], radius=int(size * 0.5), fill=nen)
    for i, (p, w) in enumerate(zip(ps, ws)):
        draw_rich(img, d, p, f, (W - w) / 2, cy + (i - (len(lines) - 1) / 2) * lh, eh)
    return img


def osw(size):
    return ImageFont.truetype(OSWALD, size) if os.path.exists(OSWALD) else font(size, b"Bold Condensed")


def subtitle_light(lines, cy, size):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(size, b"Bold Condensed")
    lh = int(size * 1.22)
    lines = [l.upper() for l in lines]
    widths = [d.textlength(l, font=f) for l in lines]
    bw, bh = max(widths) + 40, lh * len(lines) + 22
    x0, y0 = (W - bw) / 2, cy - bh / 2
    d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=(255, 255, 255, 195))
    y = y0 + 11
    for l, w in zip(lines, widths):
        d.text(((W - w) / 2, y + lh / 2), l, font=f, fill=BLACK, anchor="lm")
        y += lh
    return img


def label(text, kind, cy, size=56):
    """Nhãn trên đầu cảnh. kind vang: hộp vàng bo góc chữ đen; do: chữ đỏ viền trắng. Trả về ảnh + bbox."""
    if kind == "vang":
        return pill(text, YELLOW, BLACK, size, cy, border=False, shadow=False)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(size, b"Bold Condensed")
    eh = int(size * 0.95)
    p = parse(text, (230, 20, 30, 255))
    w = run_width(d, p, f, eh)
    draw_rich(img, d, p, f, (W - w) / 2, cy, eh, stroke=max(4, size // 9), stroke_fill=WHITE)
    return img, [(W - w) / 2 - 10, cy - size / 2 - 10, (W + w) / 2 + 10, cy + size / 2 + 10]


def big_x(cx, cy, r=170, width=34):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for a, b in (((cx - r, cy - r), (cx + r, cy + r)), ((cx - r, cy + r), (cx + r, cy - r))):
        d.line([a, b], fill=(235, 20, 30, 255), width=width)
    return img, [cx - r, cy - r, cx + r, cy + r]


def pill(text, bg, fg, size, cy, cx=None, border=True, shadow=True):
    """Khối chữ trên nền màu (có thể chứa emoji), trả về ảnh đầy khung + bbox."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = W / 2 if cx is None else cx
    f = font(size, b"Bold Condensed")
    eh = int(size * 0.9)
    p = parse(text, fg)
    w = run_width(d, p, f, eh)
    padx, h = 36, int(size * 1.45)
    box = [cx - w / 2 - padx, cy - h / 2, cx + w / 2 + padx, cy + h / 2]
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([box[0] + 8, box[1] + 10, box[2] + 8, box[3] + 10], radius=20, fill=(0, 0, 0, 120))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d.rounded_rectangle(box, radius=20, fill=bg, outline=BLACK if border else None, width=5 if border else 0)
    draw_rich(img, d, p, f, cx - w / 2, cy + 2, eh)
    return img, box


def outline_text(text, size, cy):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(size, b"Bold Condensed")
    eh = int(size * 0.95)
    p = parse(text)
    w = run_width(d, p, f, eh)
    draw_rich(img, d, p, f, (W - w) / 2, cy, eh, stroke=7)
    return img, [(W - w) / 2, cy - size / 2, (W + w) / 2, cy + size / 2]


def card_rows(title, items, y_top=240, width=880):
    """Thẻ liệt kê: trả về (ảnh nền + tiêu đề, [ảnh từng dòng + bbox])."""
    f_t = font(62, b"Bold Condensed")
    f_i = font(64, b"SemiBold Condensed")
    th, rh, pad = 104, 98, 22
    x0 = (W - width) / 2
    hgt = th + pad + rh * len(items) + pad
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0 + 10, y_top + 14, x0 + width + 10, y_top + hgt + 14], radius=30, fill=(0, 0, 0, 130))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([x0, y_top, x0 + width, y_top + hgt], radius=30, fill=(255, 255, 255, 238))
    d.rounded_rectangle([x0, y_top, x0 + width, y_top + th], radius=30, fill=YELLOW)
    d.rectangle([x0, y_top + th - 30, x0 + width, y_top + th], fill=YELLOW)
    p = parse(title, BLACK)
    w = run_width(d, p, f_t, 60)
    draw_rich(base, d, p, f_t, W / 2 - w / 2, y_top + th / 2 + 2, 60)
    rows = []
    for n, it in enumerate(items):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(im)
        cy = y_top + th + pad + rh * n + rh / 2
        draw_rich(im, dd, parse(it, DARK), f_i, x0 + 46, cy, 66)
        rows.append((im, [x0, cy - rh / 2, x0 + width, cy + rh / 2]))
    return base, rows


# ---------- phong cách bang-xanh-anh-dan-phu-de-nhay-chu (bảng xanh ảnh dán + phụ đề nhảy chữ) ----------
MONTSERRAT = (APPDATA + "/CapCut/User Data/Cache/effect/7415664293070343429/"
              "166fa18cb4a14910b2f70db3d60274d6/Montserrat-Bold.otf")


@lru_cache(None)
def mont(size):
    return ImageFont.truetype(MONTSERRAT, size) if os.path.exists(MONTSERRAT) else font(size, b"Bold")


def subtitle_nhay(lines, cy, size):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f, lh = mont(size), int(size * 1.25)
    for i, l in enumerate(lines):
        p = parse(l)
        y = cy + (i - (len(lines) - 1) / 2) * lh
        draw_rich(img, d, p, f, (W - run_width(d, p, f, size)) / 2, y, size, stroke=max(4, round(size * 0.13)))
    s = 0.2   # nghiêng ~11 độ quanh đường tâm chữ
    return img.transform(img.size, Image.AFFINE, (1, s, -s * cy, 0, 1, 0), Image.BICUBIC)


MKIND = {"trang": ((255, 255, 255), None), "vang": ((245, 196, 15), None),
         "dai-vang": ((255, 255, 255), (245, 196, 15)), "dai-do": ((255, 255, 255), (225, 35, 45)), "dai-cam": ((255, 255, 255), (235, 120, 15)),
         # o-*: Oswald viền đen (ba-y-nen-ke-o-hop-vang); o-hop-*: hộp bo góc
         "o-vang": ((255, 235, 0), None), "o-trang": ((255, 255, 255), None), "o-do": ((240, 30, 35), None),
         "o-hop-vang": ((15, 15, 15), (255, 216, 0)), "o-hop-do": ((255, 255, 255), (225, 25, 31))}


def mtext(text, kind, cx, cy, size):
    """chữ Montserrat viền xanh đậm; kind dai-*: thêm dải màu phía sau"""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    if kind.startswith("o-"):
        fg, bg = MKIND[kind]; f = osw(size); p = parse(text, (*fg, 255)); w = run_width(d, p, f, size)
        bx = [cx - w / 2 - size * 0.55, cy - size * 0.92, cx + w / 2 + size * 0.55, cy + size * 0.92]
        if bg: d.rounded_rectangle(bx, radius=int(size * 0.35), fill=(*bg, 255))
        draw_rich(img, d, p, f, cx - w / 2, cy, size, stroke=0 if bg else max(4, round(size * 0.1)))
        return img, bx
    fg, bg = MKIND[kind]; f = mont(size); p = parse(text, (*fg, 255)); w = run_width(d, p, f, size)
    st = max(4, round(size * 0.1)); bx = [cx - w / 2 - size * 0.45, cy - size * 0.8, cx + w / 2 + size * 0.45, cy + size * 0.8]
    if bg: d.rectangle(bx, fill=(*bg, 255))
    draw_rich(img, d, p, f, cx - w / 2, cy, size, stroke=st if kind != "dai-do" else 0, stroke_fill=(0, 60, 35, 255))
    return img, bx


# ---------- hiệu ứng ----------
def ease_back(p):
    c1, c3 = 1.9, 2.9
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def transform(img, box, scale=1.0, alpha=1.0, dx=0, dy=0):
    if scale == 1.0 and alpha >= 1.0 and dx == 0 and dy == 0:
        return img
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    pad = 40
    l, t = int(max(0, box[0] - pad)), int(max(0, box[1] - pad))
    r, b = int(min(W, box[2] + pad)), int(min(H, box[3] + pad))
    part = img.crop((l, t, r, b))
    if scale != 1.0:
        part = part.resize((max(1, int(part.width * scale)), max(1, int(part.height * scale))), Image.BILINEAR)
    if alpha < 1.0:
        a = part.getchannel("A").point(lambda v: int(v * alpha))
        part.putalpha(a)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    nx = int(cx + (l - cx) * scale + dx)
    ny = int(cy + (t - cy) * scale + dy)
    out.paste(part, (nx, ny), part)
    return out


class El:
    """Phần tử hiện từ start đến end. kind: static | pop | slide | pulse"""

    def __init__(self, img, box, start, end, kind="static", dur=0.22, sfx=None):
        self.img, self.box, self.start, self.end, self.kind, self.dur, self.sfx = img, box, start, end, kind, dur, sfx

    def state(self, t, n):
        """trả về khóa trạng thái (để gộp khung giống nhau) hoặc None nếu ẩn"""
        if not (self.start <= t < self.end):
            return None
        p = (t - self.start) / self.dur
        if self.kind in ("pop", "slide", "drop", "up") and p < 1:
            return ("a", n)
        if self.kind in ("pulse", "bob"):
            return ("p", n)
        if self.kind == "fade" and p < 1:
            return ("a", n)
        return ("s",)

    def render(self, t):
        p = (t - self.start) / self.dur
        if self.kind == "pop" and p < 1:
            return transform(self.img, self.box, scale=max(0.05, 0.35 + 0.65 * ease_back(p)), alpha=min(1, p * 2.5))
        if self.kind == "drop" and p < 1:   # rơi từ trên xuống, nảy nhẹ khi chạm
            e = p * p if p < 0.75 else 1 - 0.12 * math.sin((p - 0.75) / 0.25 * math.pi)
            return transform(self.img, self.box, alpha=min(1, p * 4), dy=-420 * (1 - e))
        if self.kind == "up" and p < 1:     # trồi từ dưới lên (bục, thẻ)
            e = 1 - (1 - p) ** 3
            return transform(self.img, self.box, alpha=min(1, p * 3), dy=320 * (1 - e))
        if self.kind == "slide" and p < 1:
            e = ease_back(p)
            return transform(self.img, self.box, alpha=min(1, p * 2), dx=-260 * (1 - e))
        if self.kind == "pulse":
            if p < 1:
                return transform(self.img, self.box, scale=max(0.05, 0.35 + 0.65 * ease_back(p)), alpha=min(1, p * 2.5))
            s = 1 + 0.035 * math.sin((t - self.start - self.dur) * 2 * math.pi * 1.6)
            return transform(self.img, self.box, scale=s)
        if self.kind == "fade" and p < 1:
            return transform(self.img, self.box, scale=0.9 + 0.1 * (1 - (1 - p) ** 3), alpha=p)
        if self.kind == "bob":
            k = 14 * abs(math.sin((t - self.start) * math.pi * 2.2))
            return transform(self.img, self.box, alpha=min(1, p * 2.5), dx=k, dy=k)
        return self.img


# ---------- phong cách hook-phat-sang-canh-dai ----------
def glow_text(lines, cy, size=74, glow=(255, 200, 40)):
    """Chữ hook trắng viền tối + quầng sáng neon (mặc định vàng cam), nhiều dòng, căn giữa. [xanh:..] tô xanh."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(size, b"Bold Condensed")
    eh = int(size * 0.95)
    lh = int(size * 1.22)
    y0 = cy - lh * (len(lines) - 1) / 2
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    rows = []
    for i, ln in enumerate(lines):
        p = parse(ln)
        w = run_width(d, p, f, eh)
        x = (W - w) / 2
        y = y0 + i * lh
        draw_rich(gl, gd, [(k, t, glow + (255,)) for k, t, c in p if k == "t"], f, x, y, eh, stroke=16,
                  stroke_fill=glow + (255,))
        rows.append((p, x, y, w))
    halo = gl.filter(ImageFilter.GaussianBlur(14))
    for _ in range(3):
        img.alpha_composite(halo)
    d = ImageDraw.Draw(img)
    for p, x, y, w in rows:
        draw_rich(img, d, p, f, x, y, eh, stroke=6, stroke_fill=(20, 20, 30, 255))
    bx = [min(r[1] for r in rows) - 40, y0 - lh / 2 - 30, max(r[1] + r[3] for r in rows) + 40,
          y0 + lh * (len(lines) - 0.5) + 30]
    return img, bx


def keyword(text, cy, size=60):
    """Chữ khóa vàng viền tối, không hộp (hiện vài giây ở điểm nhấn)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(size, b"Bold Condensed")
    eh = int(size * 0.95)
    p = parse(text, (255, 228, 30, 255))
    w = run_width(d, p, f, eh)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_rich(sh, ImageDraw.Draw(sh), [(k, t, (0, 0, 0, 200)) for k, t, c in p if k == "t"], f,
              (W - w) / 2 + 3, cy + 5, eh, stroke=9, stroke_fill=(0, 0, 0, 200))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    draw_rich(img, d, p, f, (W - w) / 2, cy, eh, stroke=6, stroke_fill=(35, 25, 10, 255))
    return img, [(W - w) / 2 - 12, cy - size / 2 - 12, (W + w) / 2 + 12, cy + size / 2 + 12]


def end_card(lines, cy, size=78, width=None):
    """Hộp trắng hồng mờ bo góc, chữ đỏ đậm (ưu đãi cuối)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(size, b"Bold Condensed")
    lh = int(size * 1.3)
    width = width or int(W * 0.86)
    h = lh * len(lines) + 50
    box = [(W - width) / 2, cy - h / 2, (W + width) / 2, cy + h / 2]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([box[0], box[1] + 10, box[2], box[3] + 10], radius=40, fill=(0, 0, 0, 70))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d.rounded_rectangle(box, radius=40, fill=(255, 238, 236, 205))
    y0 = cy - lh * (len(lines) - 1) / 2
    for i, ln in enumerate(lines):
        p = parse(ln, (220, 25, 35, 255))
        w = run_width(d, p, f, int(size * 0.9))
        draw_rich(img, d, p, f, (W - w) / 2, y0 + i * lh, int(size * 0.9))
    return img, box


def arrow(cx, cy, size=150):
    """Mũi tên đỏ chỉ chéo xuống phải + vạch sáng nhỏ."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = size
    pts = [(-0.18, -0.5), (0.18, -0.5), (0.18, 0.05), (0.42, 0.05), (0, 0.5), (-0.42, 0.05), (-0.18, 0.05)]
    a = math.radians(-40)
    P = [(cx + s * (x * math.cos(a) - y * math.sin(a)), cy + s * (x * math.sin(a) + y * math.cos(a))) for x, y in pts]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(x + 5, y + 7) for x, y in P], fill=(0, 0, 0, 110))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d.polygon(P, fill=(235, 30, 35, 255), outline=(255, 255, 255, 255), width=4)
    for k in (-1, 0, 1):
        ang = math.radians(45 + 32 * k)
        x0, y0 = cx + s * 0.62 * math.cos(ang), cy + s * 0.62 * math.sin(ang)
        d.line([(x0, y0), (x0 + 28 * math.cos(ang), y0 + 28 * math.sin(ang))], fill=WHITE, width=6)
    return img, [cx - s, cy - s, cx + s, cy + s]


def ring(cx, cy, rx, ry, color=(255, 140, 20)):
    """Vòng sáng cam quanh một vùng trên trang."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=color + (255,), width=22)
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(img).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=(255, 235, 170, 255), width=5)
    return img, [cx - rx - 40, cy - ry - 40, cx + rx + 40, cy + ry + 40]


class Streak:
    """Vệt sáng (sao chổi) lướt ngang qua tâm cy trong dur giây."""

    def __init__(self, start, cy, dur=0.7, color=(120, 230, 255)):
        self.start, self.end, self.cy, self.dur, self.color = start, start + dur, cy, dur, color

    def state(self, t, n):
        return ("a", n) if self.start <= t < self.end else None

    def render(self, t):
        p = (t - self.start) / self.dur
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        x = -200 + (W + 400) * (1 - (1 - p) ** 2)
        fade = 1 - abs(p - 0.5) * 1.6
        for i in range(24):
            q = i / 24
            r = 4 + 10 * q
            xx = x - 420 * (1 - q)
            gd.ellipse([xx - r * 2.5, self.cy - r, xx + r * 2.5, self.cy + r], fill=self.color + (int(230 * q * fade),))
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(6)))
        ImageDraw.Draw(img).ellipse([x - 16, self.cy - 9, x + 16, self.cy + 9], fill=(255, 255, 255, int(255 * fade)))
        return img


# ---------- phong cách quay-tay-lien-mach-uu-dai-3d ----------
POP_WEIGHT = b"Bold"   # caption_style.weight: "Bold" | "SemiBold" | "Regular"
POP_STYLE = {  # màu chữ (fill) -> (fill thật, màu viền)
    "base": ((255, 255, 255, 255), (22, 28, 48, 255)),
    "vang": ((28, 88, 225, 255), (255, 214, 40, 255)),
    "do": ((232, 30, 40, 255), (255, 255, 255, 255)),
}


def subtitle_pop(lines, cy, size=64):
    """Cụm phụ đề ngắn 1 dòng: chữ trắng đậm viền tối + bóng, không hộp. [vang:..] xanh viền vàng, [do:..] đỏ viền trắng."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    while size > 40 and max(run_width(d, parse(l), font(size, POP_WEIGHT), int(size * 0.95)) for l in lines) > W - 90:
        size -= 2                                    # cụm dài: thu nhỏ cho vừa khung
    f = font(size, POP_WEIGHT)
    eh = int(size * 0.95)
    lh = int(size * 1.2)
    stroke = max(5, size // 10)
    y0 = cy - lh * (len(lines) - 1) / 2
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    rows = []
    for i, ln in enumerate(lines):
        p = parse(ln)
        w = run_width(d, p, f, eh)
        rows.append((p, (W - w) / 2, y0 + i * lh))
        draw_rich(sh, sd, [(k, t, (0, 0, 0, 170)) for k, t, c in p if k == "t"], f, (W - w) / 2 + 4, y0 + i * lh + 6,
                  eh, stroke=stroke + 2, stroke_fill=(0, 0, 0, 170))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    for p, x, y in rows:
        for k, t, c in p:
            if k != "t":
                e = emoji(t, eh); img.alpha_composite(e, (int(x + 4), int(y - eh / 2))); x += e.width + 8; continue
            key = "vang" if c == YELLOW else "do" if c == RED else "base"
            fill, sc = POP_STYLE[key]
            d.text((x, y), t, font=f, fill=fill, anchor="lm", stroke_width=max(4, size // 14) if key == "vang" else stroke, stroke_fill=sc)
            x += d.textlength(t, font=f)
    return img


def offer_big(text, cx, cy, size=200, kind="blue3d"):
    """Chữ ưu đãi 3D lớn. blue3d: xanh dương viền vàng + khối xanh đậm; white: trắng viền xanh."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(size, b"Bold")
    w = d.textlength(text, font=f)
    x = cx - w / 2
    if kind == "blue3d":
        fill, sc, deep = (40, 100, 235, 255), (255, 208, 40, 255), (12, 40, 130, 255)
        st = max(8, size // 11)
    else:
        fill, sc, deep = (255, 255, 255, 255), (25, 85, 215, 255), (10, 35, 120, 255)
        st = max(7, size // 10)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x + 10, cy + 16), text, font=f, fill=(0, 0, 0, 140), anchor="lm", stroke_width=st, stroke_fill=(0, 0, 0, 140))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    for k in range(1, max(4, size // 22)):          # khối 3D
        d.text((x + k * 0.6, cy + k), text, font=f, fill=deep, anchor="lm", stroke_width=st, stroke_fill=deep)
    d.text((x, cy), text, font=f, fill=fill, anchor="lm", stroke_width=st, stroke_fill=sc)
    hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))   # vệt sáng nửa trên
    ImageDraw.Draw(hl).text((x, cy), text, font=f, fill=(255, 255, 255, 70), anchor="lm")
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rectangle([0, 0, W, cy - size * 0.05], fill=255)
    img.alpha_composite(Image.composite(hl, Image.new("RGBA", (W, H), (0, 0, 0, 0)), mask))
    return img, [x - st - 10, cy - size * 0.7, x + w + st + 20, cy + size * 0.75]


def sticker(ch, cx, cy, size=150, angle=0):
    """Sticker emoji kiểu cắt dán: viền trắng dày + bóng, xoay nhẹ."""
    e = emoji(ch, size)
    pad = size // 6
    base = Image.new("RGBA", (e.width + pad * 2, e.height + pad * 2), (0, 0, 0, 0))
    base.alpha_composite(e, (pad, pad))
    a = base.getchannel("A").point(lambda v: 255 if v > 40 else 0)
    border = a.filter(ImageFilter.MaxFilter(2 * (size // 16) + 1))
    out = Image.new("RGBA", base.size, (0, 0, 0, 0))
    out.paste(Image.new("RGBA", base.size, (255, 255, 255, 255)), (0, 0), border)
    out.alpha_composite(base)
    if angle:
        out = out.rotate(angle, resample=Image.BICUBIC, expand=True)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x, y = int(cx - out.width / 2), int(cy - out.height / 2)
    shadow = Image.new("RGBA", out.size, (0, 0, 0, 0))
    shadow.paste(Image.new("RGBA", out.size, (0, 0, 0, 110)), (0, 0), out.getchannel("A"))
    sh.alpha_composite(shadow, (x + 6, y + 9))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    img.alpha_composite(out, (x, y))
    return img, [x - 10, y - 10, x + out.width + 16, y + out.height + 18]


# ---------- phong cách vlog-goc-hoc-tap-tuyet-chieu (vlog góc học tập) ----------
ORANGE = (255, 140, 20, 255)


def tag(text, kind, cx, cy, size=46):
    """Nhãn kiểu 002. kind: white (hộp trắng chữ xám đậm) | red (hộp đỏ đậm chữ trắng)
    | orange (băng vàng cam có chuông 🔔 + 🔥) | glow (chữ cam phát sáng, không hộp)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if kind == "glow":
        f = font(size, b"Bold")
        eh = int(size * 0.95)
        p = parse(text, (255, 150, 25, 255))
        w = run_width(d, p, f, eh)
        x = cx - w / 2
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_rich(gl, ImageDraw.Draw(gl), [(k, t, (255, 215, 60, 255)) for k, t, c in p if k == "t"], f, x, cy, eh,
                  stroke=14, stroke_fill=(255, 215, 60, 255))
        halo = gl.filter(ImageFilter.GaussianBlur(12))
        img.alpha_composite(halo); img.alpha_composite(halo)
        d = ImageDraw.Draw(img)
        draw_rich(img, d, p, f, x, cy, eh, stroke=4, stroke_fill=(255, 250, 235, 255))
        return img, [x - 30, cy - size, x + w + 30, cy + size]
    if kind == "orange":
        f = font(size, b"Bold")
        eh = int(size * 0.9)
        p = parse(text, (25, 20, 20, 255))
        w = run_width(d, p, f, eh)
        h = int(size * 1.55)
        bell = h + 10
        x0 = cx - (w + 60 + bell + 14) / 2
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([x0 + 6, cy - h / 2 + 8, x0 + bell + 14 + w + 66, cy + h / 2 + 8], fill=(0, 0, 0, 110))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
        d.rounded_rectangle([x0, cy - bell / 2, x0 + bell, cy + bell / 2], radius=10, fill=(255, 255, 255, 255),
                            outline=(40, 30, 20, 255), width=4)
        e = emoji("🔔", int(bell * 0.7))
        img.alpha_composite(e, (int(x0 + (bell - e.width) / 2), int(cy - e.height / 2)))
        bx0 = x0 + bell + 14
        box = [bx0, cy - h / 2, bx0 + w + 60, cy + h / 2]
        d.rectangle(box, fill=(255, 196, 35, 255), outline=(40, 30, 20, 255), width=4)
        d.line([box[0] + 8, box[3] - 9, box[2] - 8, box[3] - 9], fill=(235, 120, 20, 255), width=5)
        draw_rich(img, d, p, f, bx0 + 30, cy + 2, eh)
        fire = emoji("🔥", int(h * 0.85))
        img.alpha_composite(fire, (int(box[2] - fire.width * 0.55), int(box[1] - fire.height * 0.6)))
        return img, [x0 - 10, box[1] - fire.height, box[2] + fire.width, box[3] + 14]
    f = font(size, b"SemiBold")
    eh = int(size * 0.95)
    fg = (45, 45, 50, 255) if kind == "white" else (255, 255, 255, 255)
    bg = (255, 255, 255, 240) if kind == "white" else (165, 25, 45, 240)
    p = parse(text, fg)
    w = run_width(d, p, f, eh)
    padx, h = 22, int(size * 1.5)
    box = [cx - w / 2 - padx, cy - h / 2, cx + w / 2 + padx, cy + h / 2]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([box[0] + 4, box[1] + 6, box[2] + 4, box[3] + 6], fill=(0, 0, 0, 70))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d.rectangle(box, fill=bg)
    draw_rich(img, d, p, f, cx - w / 2, cy + 2, eh)
    return img, [box[0] - 6, box[1] - 6, box[2] + 12, box[3] + 14]


def doodle_arrow(x1, y1, x2, y2, width=7):
    """Mũi tên trắng vẽ tay (đường cong nhẹ) từ (x1,y1) tới (x2,y2)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    nx, ny = -(y2 - y1) * 0.25, (x2 - x1) * 0.25
    pts = []
    for i in range(31):
        t = i / 30
        pts.append(((1 - t) ** 2 * x1 + 2 * (1 - t) * t * (mx + nx) + t * t * x2,
                    (1 - t) ** 2 * y1 + 2 * (1 - t) * t * (my + ny) + t * t * y2))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).line([(x + 3, y + 4) for x, y in pts], fill=(0, 0, 0, 120), width=width, joint="curve")
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)))
    ax, ay = pts[-1]; bx, by = pts[-5]
    ang = math.atan2(ay - by, ax - bx)
    heads = [[(ax, ay), (ax - 38 * math.cos(ang + s * 0.2), ay - 38 * math.sin(ang + s * 0.2))] for s in (2.5, -2.5)]
    for col, wd in (((45, 40, 50, 255), width + 6), ((255, 255, 255, 255), width)):   # viền tối để nổi trên nền trắng
        d.line(pts, fill=col, width=wd, joint="curve")
        for hd in heads:
            d.line(hd, fill=col, width=wd)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return img, [min(xs) - 50, min(ys) - 50, max(xs) + 50, max(ys) + 50]


# ---------- biểu đồ cột mọc (hook so sánh điểm) ----------
class Bar:
    """Cột bo góc mọc từ đáy lên trong dur giây (ease out), rồi giữ đến end."""

    def __init__(self, start, end, x, base, w, h, color, dur=0.55):
        self.start, self.end, self.x, self.base, self.w, self.h, self.color, self.dur = start, end, x, base, w, h, color, dur
        self.box = [x, base - h, x + w, base]

    def state(self, t, n):
        if not (self.start <= t < self.end):
            return None
        return ("a", n) if t - self.start < self.dur else ("s",)

    def render(self, t):
        p = min(1.0, (t - self.start) / self.dur)
        e = 1 - (1 - p) ** 3
        hh = max(4, self.h * e)
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(img).rounded_rectangle([self.x, self.base - hh, self.x + self.w, self.base], 16, fill=tuple(self.color) + (245,))
        return img


def chart_text(text, cx, cy, size, color=(255, 255, 255), stroke=7):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(size, b"Bold")
    d.text((cx, cy), text, font=f, fill=tuple(color) + (255,), anchor="mm", stroke_width=stroke, stroke_fill=BLACK)
    bb = img.getbbox() or (0, 0, 1, 1)
    return img, list(bb)


def chart_axis(x1, x2, y, width=6):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(img).line([x1, y, x2, y], fill=(255, 255, 255, 255), width=width)
    return img, [x1, y - width, x2, y + width]


# ---------- hook hành trình (đường kẻ + các mốc + ảnh trượt theo mốc) ----------
def journey_dot(cx, cy, color, label, r=34, size=52):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=tuple(color) + (255,), outline=(255, 255, 255, 255), width=6)
    d.text((cx, cy + r + 56), label, font=font(size, b"Bold"), fill=(255, 255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=BLACK)
    bb = img.getbbox() or (0, 0, 1, 1)
    return img, list(bb)


def thumb(path, cx, cy, w, h, border=(255, 205, 0)):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    t = Image.open(path).convert("RGBA").resize((w, h), Image.LANCZOS)
    x, y = int(cx - w / 2), int(cy - h / 2)
    img.alpha_composite(t, (x, y))
    if border:
        ImageDraw.Draw(img).rounded_rectangle([x, y, x + w, y + h], 14, outline=tuple(border) + (255,), width=6)
    return img, [x, y, x + w, y + h]
