# bt.py – phong cách bai-giang-tieng-anh-icon-net-nen-xanh-dem: nền xanh đêm có sao, tiêu đề hiện từng chữ, thẻ viền sáng,
# icon nét tự vẽ trên "con đường", thanh tiến độ, clip thật trong khung bo góc.
# Vẽ từng cảnh thành mp4 (render_all) rồi đưa vào "scenes" của ke-hoach.json; dung.py lo giọng, nhạc, phụ đề. Mẫu: thuc-thi\TA-THCS\TA-THCS_2\_tmp\plan.py
# Mọi mốc giây tính theo giọng đọc.
import os, math, random, subprocess, sys
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageFilter, ImageOps
W, H, FPS = 1080, 1920, 30
WHT, BLU, YEL, CY, ORG, GRN, RED, GRY, PUR = (255,)*3, (58, 160, 255), (255, 214, 60), (90, 205, 235), (255, 138, 60), (70, 220, 120), (240, 60, 65), (170, 178, 200), (190, 140, 255)
L0 = os.environ.get("LOCALAPPDATA", "").replace("\\", "/") + "/CapCut/User Data/Cache/effect/7415664293070343429/166fa18cb4a14910b2f70db3d60274d6/Montserrat-Bold.otf"
FP = L0 if os.path.exists(L0) else "C:/Windows/Fonts/bahnschrift.ttf"
F = lru_cache(None)(lambda s: ImageFont.truetype(FP, int(s)))
clamp = lambda p: max(0.0, min(1.0, p))
def back(p): p = clamp(p)-1; return 1+2.7*p**3+1.7*p**2
def ease(p): p = clamp(p); return 1-(1-p)**3

@lru_cache(None)
def night():
    im = Image.new("RGBA", (W, H), (15, 21, 38, 255)); G = Image.new("RGBA", (W, H), (0,)*4); d = ImageDraw.Draw(G)
    d.ellipse([-350, 250, 500, 1000], fill=(24, 48, 120, 170)); d.ellipse([520, 1080, 1500, 1950], fill=(26, 48, 120, 190))
    im.alpha_composite(G.filter(ImageFilter.GaussianBlur(150))); return im
@lru_cache(None)
def stars():
    im = Image.new("RGBA", (W, H*2), (0,)*4); d = ImageDraw.Draw(im); R = random.Random(7)
    for _ in range(110):
        x, y, r, a = R.randint(0, W-5), R.randint(0, H-5), R.choice((2, 3, 4)), R.randint(50, 170)
        for k in (0, H): d.ellipse([x, y+k, x+r, y+k+r], fill=(255, 255, 255, a))
    return im
@lru_cache(None)
def text(parts, size, st=0):
    f = F(size); w = sum(f.getlength(t) for t, _ in parts); im = Image.new("RGBA", (int(w)+40, int(size*1.7)), (0,)*4); d = ImageDraw.Draw(im); x = 20
    for t, c in parts: d.text((x, size*1.2), t, font=f, fill=c, anchor="ls", stroke_width=st, stroke_fill=(8, 12, 28)); x += f.getlength(t)
    return im
@lru_cache(None)
def pill(t, s, c, fill=None, fg=WHT):
    w, h = F(s).getlength(t)+s*1.5, s*1.75; im = Image.new("RGBA", (int(w+90), int(h+90)), (0,)*4); b = [45, 45, 45+w, 45+h]
    G = im.copy(); ImageDraw.Draw(G).rounded_rectangle(b, h/2, outline=c+(255,), width=14); im.alpha_composite(G.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im); d.rounded_rectangle(b, h/2, fill=fill or (10, 14, 28), outline=c, width=5); d.text((45+w/2, 45+h/2), t, font=F(s), fill=fg, anchor="mm"); return im
def put(im, sp, cx, cy, a=1.0, z=1.0):
    if a <= 0.01 or z <= 0.02: return
    if abs(z-1) > .004: sp = sp.resize((max(1, int(sp.width*z)), max(1, int(sp.height*z))), Image.BILINEAR)
    if a < .995: sp = sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v*a)))
    x, y = int(round(cx-sp.width/2)), int(round(cy-sp.height/2)); cx0, cy0 = max(0, -x), max(0, -y)
    if x+sp.width <= 0 or y+sp.height <= 0 or x >= W or y >= H: return
    im.alpha_composite(sp, (max(0, x), max(0, y)), (cx0, cy0))

# ---- icon nét: danh sách nét, mỗi nét là chuỗi điểm trong ô [-1,1] ----
def arc(cx, cy, r, a0, a1, ry=None, n=40): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+(ry or r)*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def bez(a, b, c, n=20): return [tuple((1-u)**2*a[i]+2*u*(1-u)*b[i]+u*u*c[i] for i in (0, 1)) for u in [j/n for j in range(n+1)]]
PERSON = lambda x, y, s: [arc(x, y-.62*s, .3*s, 0, 360), arc(x, y+.42*s, .55*s, 180, 360, .6*s)+[(x+.55*s, y+.7*s), (x-.55*s, y+.7*s), (x-.55*s, y+.42*s)]]
ICONS = {
 "info": [arc(0, 0, .95, -90, 270), [(0, -.1), (0, .5)], arc(0, -.42, .05, 0, 360)],
 "nga-re": [[(0, 1), (0, .2), (-.7, -.6)], [(-.7, -.2), (-.7, -.65), (-.25, -.65)], [(0, .2), (.7, -.6)], [(.25, -.65), (.7, -.65), (.7, -.2)]],
 "cuoi": [arc(0, 0, .95, -90, 270), arc(-.33, -.25, .06, 0, 360), arc(.33, -.25, .06, 0, 360), arc(0, .1, .5, 20, 160)],
 "mam-cay": [[(-.6, 1), (.6, 1)], bez((0, 1), (.02, .4), (0, -.25)), bez((0, .3), (-.25, -.35), (-.95, -.3))+bez((-.95, -.3), (-.6, .4), (0, .3)), bez((0, -.25), (.05, -.95), (.85, -.95))+bez((.85, -.95), (.75, -.2), (0, -.25))],
 "giao-vien": [[(-1, -.8), (.35, -.8), (.35, .35), (-1, .35), (-1, -.8)], [(-.6, .35), (-.8, 1)], [(-.05, .35), (.15, 1)], *PERSON(.75, .5, .7)],
 "ngoi-sao": [[(math.sin(math.pi*i/5)*(.98 if i % 2 == 0 else .42), -math.cos(math.pi*i/5)*(.98 if i % 2 == 0 else .42)) for i in range(11)]],
 "chay-bo": [arc(.25, -.78, .19, 0, 360), [(.12, -.45), (-.12, .15), (.25, .5), (.1, 1)], [(-.12, .15), (-.35, .55), (-.85, .6)], [(.1, -.4), (-.35, -.3), (-.5, .05)], [(.1, -.4), (.4, -.05), (.75, -.15)]],
 "bong-den": [arc(0, -.25, .62, 130, 410)+[(.25, .55), (-.25, .55), (-.4, .22)], [(-.22, .78), (.22, .78)], [(-.12, .98), (.12, .98)]],
 "nguoi": PERSON(0, 0, 1.2), "co-dich": [[(-.5, 1), (-.5, -.9)], [(-.5, -.9), (.7, -.55), (-.5, -.15)]], "kinh-lup": [arc(-.2, -.2, .6, 0, 360), [(.23, .23), (.9, .9)]],
 "roi": [[(math.sin(3.1*u)*.95*(1-.25*math.sin(u*.7)), math.cos(4.3*u+.6)*.6) for u in [i/14 for i in range(150)]]],
 "mui-ten-xuong": [[(0, -1), (0, .9)], [(-.5, .4), (0, .95), (.5, .4)]],
}
def icon(name, p, s, c=WHT):
    im = Image.new("RGBA", (int(s*2.4)*2,)*2, (0,)*4); d = ImageDraw.Draw(im); o, k = im.width/2, s*2; S = ICONS[name]
    L = [sum(math.dist(a, b) for a, b in zip(q, q[1:])) for q in S]; left = sum(L)*clamp(p)
    for q, l in zip(S, L):
        if left <= 0: break
        pts, r = [q[0]], left
        for a, b in zip(q, q[1:]):
            e = math.dist(a, b)
            if e >= r: pts.append((a[0]+(b[0]-a[0])*r/max(e, 1e-6), a[1]+(b[1]-a[1])*r/max(e, 1e-6))); break
            pts.append(b); r -= e
        d.line([(o+x*k, o+y*k) for x, y in pts], fill=c, width=12, joint="curve"); left -= l
    return im.resize((im.width//2,)*2, Image.LANCZOS)

# ---- clip thật trong khung ----
def cam_frames(c, n, t0):
    """Ảnh trang sách/mục lục có máy quay ảo và bút đánh dấu. c = {file, scale (điểm ảnh / đơn vị tọa độ), box, cam:[[giây, lâu, x, y, w], …] (mốc đầu = khung đầu),
    marks:[[kiểu, giây, …]]}: hl [x0,y0,x1,y1] màu = bút dạ quét · box [..] màu = khung · strip [..] = giấy che có dấu ? · tick x y r = dấu tích. Tọa độ theo đơn vị của trang."""
    x0, y0, x1, y1 = c["box"]; bw, bh = (x1-x0)//2*2, (y1-y0)//2*2; im = ImageOps.exif_transpose(Image.open(c["file"])).convert("RGB"); s = c.get("scale", 1)
    for i in range(n):
        t = t0+i/FPS; x, y, w = c["cam"][0][2:]
        for a, d, X, Y, Z in c["cam"][1:]:
            p = clamp((t-a)/d); p = p*p*(3-2*p); x, y, w = x+(X-x)*p, y+(Y-y)*p, w+(Z-w)*p
        k = bw/w; fr = im.resize((bw, bh), Image.BICUBIC, (max(0, x*s), max(0, y*s), min(im.width, (x+w)*s), min(im.height, (y+w*bh/bw)*s)))
        R = lambda b: [(b[0]-x)*k, (b[1]-y)*k, (b[2]-x)*k, (b[3]-y)*k]
        for m in c.get("marks", []):
            q = t-m[1]
            if q < 0: continue
            if m[0] == "hl":
                a = R(m[2]); L = Image.new("RGB", (bw, bh), WHT); ImageDraw.Draw(L).rounded_rectangle([a[0], a[1], a[0]+max(12, (a[2]-a[0])*ease(q/.4)), a[3]], 8, fill=m[3]); fr = ImageChops.multiply(fr, L)
            elif m[0] == "box": ImageDraw.Draw(fr).rounded_rectangle(R(m[2]), 16, outline=m[3], width=max(3, int(9*ease(q/.25))))
            elif m[0] == "strip":   # m[3] (nếu có) = giây rút giấy che ra
                off = ease((t-m[3])/.35) if len(m) > 3 else 0
                if off >= 1: continue
                a = R(m[2]); dx = max(1-ease(q/.35), off)*(bw-a[0]+20); d = ImageDraw.Draw(fr); d.rounded_rectangle([a[0]+dx, a[1], a[2]+dx, a[3]], 10, fill=(255, 226, 120), outline=(214, 170, 40), width=3)
                d.text(((a[0]+a[2])/2+dx, (a[1]+a[3])/2), "?", font=F((a[3]-a[1])*.8), fill=(120, 80, 0), anchor="mm")
            elif m[0] == "tick":
                a = R([m[2]-m[4], m[3]-m[4], m[2]+m[4], m[3]+m[4]]); u = (a[2]-a[0])/2; cx, cy = a[0]+u, a[1]+u; p = clamp(q/.25); A, B, C = (cx-u*.6, cy), (cx-u*.1, cy+u*.55), (cx+u, cy-u*.8); d = ImageDraw.Draw(fr)
                z = min(1, p*2.5); d.line([A, (A[0]+(B[0]-A[0])*z, A[1]+(B[1]-A[1])*z)], fill=(20, 160, 70), width=int(u*.36))
                if p > .4: z = (p-.4)/.6; d.line([B, (B[0]+(C[0]-B[0])*z, B[1]+(C[1]-B[1])*z)], fill=(20, 160, 70), width=int(u*.36))
        yield fr
@lru_cache(64)
def sprite(f, w, ang=0):   # ảnh rời (png có nền trong) thu về bề ngang w, nghiêng ang độ
    s = Image.open(f).convert("RGBA"); s = s.resize((int(w), round(s.height*w/s.width)), Image.LANCZOS); return s.rotate(ang, expand=True, resample=Image.BICUBIC) if ang else s
@lru_cache(8)
def grid_im(on, z, glow):   # bảng ô đánh dấu: on ô đã xong, z = độ nảy của ô vừa xong (0..10)
    im = Image.new("RGBA", (1960, 1900), (0,)*4); d = ImageDraw.Draw(im)
    for i in range(32):
        x, y = 20+(i % 6)*316, 20+(i//6)*316; ok = i < on; cur = i == on
        d.rounded_rectangle([x, y, x+276, y+276], 52, fill=(26, 92+glow*4, 76) if ok else (20, 28, 54), outline=GRN if ok else (YEL if cur else (70, 84, 130)), width=12 if cur else 8)
        if ok: u = 104*(1+(.35*(1-z/10) if i == on-1 else 0)); cx, cy = x+138, y+138; d.line([(cx-u*.55, cy), (cx-u*.12, cy+u*.42), (cx+u*.6, cy-u*.45)], fill=GRN, width=26, joint="curve")
        else: d.text((x+138, y+138), str(i+1), font=F(108), fill=YEL if cur else (130, 142, 180), anchor="mm")
    return im.resize((980, 950), Image.LANCZOS)
def frames(c, n, t0=0):
    """c = {file, src:[a,b], crop:[x,y,w] (tọa độ khung 1080x1920; ảnh: tọa độ ảnh gốc), box:[x0,y0,x1,y1], zoom: hệ số phóng dần cho ảnh}"""
    if c.get("cam"): yield from cam_frames(c, n, t0); return
    x0, y0, x1, y1 = c["box"]; bw, bh = (x1-x0)//2*2, (y1-y0)//2*2; x, y, w = c["crop"]; h = round(w*bh/bw)
    if c["file"].lower().endswith((".jpg", ".png")):
        im = ImageOps.exif_transpose(Image.open(c["file"])).convert("RGB").crop((x, y, x+w, y+h)); z = c.get("zoom", .06)
        for i in range(n):
            k = 1-z*i/max(1, n-1); dx, dy = w*(1-k)/2, h*(1-k)/2; yield im.resize((bw, bh), Image.BICUBIC, (dx, dy, w-dx, h-dy))
        return
    a, b = c["src"]; ld = c.get("lead", 0); k = min(1.0, (n/FPS-ld)/(b-a))   # không quay chậm (nội suy hay trộn khung đều làm hỏng chữ trên trang sổ): clip ngắn hơn cảnh thì chạy thật rồi giữ khung cuối; lead = giây giữ khung đầu
    vf = f"scale=1080:1920,crop={w}:{h}:{x}:{y},scale={bw}:{bh}:flags=lanczos,setpts=(PTS-STARTPTS)*{k:.5f},fps={FPS},tpad=start_mode=clone:start_duration={ld}:stop_mode=clone:stop_duration=6"
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(a), "-t", str(b-a), "-i", c["file"], "-an", "-vf", vf, "-frames:v", str(n), "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    for _ in range(n):
        B = p.stdout.read(bw*bh*3)
        if len(B) < bw*bh*3: raise RuntimeError("thiếu khung: "+c["file"])
        yield Image.frombytes("RGB", (bw, bh), B)
    p.stdout.close(); p.wait()
@lru_cache(None)
def mask(w, h, r=40):
    m = Image.new("L", (w*2, h*2), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w*2-1, h*2-1], r*2, fill=255); return m.resize((w, h), Image.LANCZOS)
@lru_cache(None)
def border(w, h, c=CY, r=40):
    im = Image.new("RGBA", (w+80, h+80), (0,)*4); b = [38, 38, w+41, h+41]; G = im.copy(); ImageDraw.Draw(G).rounded_rectangle(b, r, outline=c+(255,), width=12)
    im.alpha_composite(G.filter(ImageFilter.GaussianBlur(12))); ImageDraw.Draw(im).rounded_rectangle(b, r, outline=c, width=5)
    ImageDraw.Draw(im).rounded_rectangle([44, 44, w+35, h+35], r-6, fill=(0,)*4); return im

def element(im, e, t, out):
    t0 = e["t"]; en = e.get("end", 1e9)
    if t < t0 or t >= en: return
    q = t-t0; a = min(out if not e.get("hold") else 1, clamp((en-t)/.18)); k = e["k"]; d0 = ImageDraw.Draw(im)
    def lines(segs, c, w):   # nét vẽ dần, có alpha
        L = Image.new("RGBA", (W, H), (0,)*4); d = ImageDraw.Draw(L)
        for s in segs: d.line(s, fill=c+(int(255*a),), width=w, joint="curve")
        im.alpha_composite(L)
    if k in ("pill", "text"):
        sp = pill(e["text"], e["size"], e.get("c", CY), e.get("fill"), e.get("fg", WHT)) if k == "pill" else text(tuple(e["parts"]), e["size"], e.get("st", 0))
        x, y = e["cx"], e["cy"]
        if e.get("x") is not None: x = e["x"]+sp.width/2-20
        if e.get("right") is not None: x = e["right"]-sp.width/2+20
        for t1, t2, x2, y2 in e.get("move", []):
            p = ease((t-t1)/(t2-t1)); x, y = x+(x2-x)*p, y+(y2-y)*p
        an = e.get("anim", "pop"); z = 1
        if an == "pop": z = back(q/.25); a *= clamp(q/.1)
        elif an == "fade": a *= clamp(q/.2)
        elif an == "slide": x -= 260*(1-ease(q/.35)); a *= clamp(q/.2)
        elif an == "drop": y -= 420*(1-ease(q/.4)); a *= clamp(q/.12)
        if e.get("pulse"): z *= 1+.035*math.sin(q*5)
        if e.get("dim_at"): t1, t2, v = e["dim_at"]; a *= 1-(1-v)*clamp((t-t1)/(t2-t1))   # mờ dần còn v
        if e.get("rot"): t1, t2, g = e["rot"]; g *= ease((t-t1)/(t2-t1)); sp = sp.rotate(g, expand=True, resample=Image.BICUBIC) if abs(g) > .2 else sp
        put(im, sp, x, y, a, z)
    elif k == "img":    # ảnh rời: file, w, ang; float = bay lơ lửng; to = [giây, giây, x, y, độ phóng cuối] bay tới rồi biến mất
        x, y, z = e["cx"], e["cy"], back(q/.3); y += e.get("float", 0)*math.sin(t*2.2+x)
        if e.get("to"):
            t1, t2, x2, y2, z2 = e["to"]; p = clamp((t-t1)/(t2-t1)); p = p*p
            if p >= 1: return
            x, y, z = x+(x2-x)*p, y+(y2-y)*p, z*(1+(z2-1)*p)
        put(im, sprite(e["file"], e["w"], e.get("ang", 0)), x, y, a*clamp(q/.1), z)
    elif k == "stack":  # hook chia-doi-man-hinh biến thể 11: khung đỏ CON NGHĨ chồng sách cao dần | khung xanh THẬT RA; books = giây rơi từng cuốn, on = giây sáng khung phải, shake = giây chồng sách lắc
        L = Image.new("RGBA", (W, H), (0,)*4); d = ImageDraw.Draw(L); g = clamp((t-e["on"])/.2); mix = lambda u, v: tuple(int(i+(j-i)*g) for i, j in zip(u, v))
        d.rounded_rectangle([50, 640, 530, 1660], 40, fill=(70, 18, 30), outline=RED, width=6); d.rounded_rectangle([550, 640, 1030, 1660], 40, fill=mix((20, 28, 54), (14, 60, 50)), outline=mix((70, 84, 130), GRN), width=6)
        d.text((290, 715), "CON NGHĨ", font=F(58), fill=WHT, anchor="mm"); d.text((790, 715), "THẬT RA", font=F(58), fill=mix((130, 142, 180), WHT), anchor="mm"); R = random.Random(5); s = t-e["shake"]
        for i, tb in enumerate(e["books"]):
            w, x = R.randint(300, 400), 290+R.randint(-28, 28)
            if t < tb: continue
            y = 1630-i*43-500*(1-ease((t-tb)/.22)); x += .9*i*math.sin(s*16)*math.exp(-s*1.6) if s > 0 else 0
            if y > 790: d.rounded_rectangle([x-w/2, y-39, x+w/2, y], 8, fill=((252, 250, 240), (225, 110, 40), (90, 150, 240), (255, 220, 110), (170, 120, 220))[i % 5], outline=(30, 30, 40), width=3)
        im.alpha_composite(L)
    elif k == "card":   # khung chữ nhật nền tối viền màu
        L = Image.new("RGBA", (W, H), (0,)*4); v = a*clamp(q/.2); ImageDraw.Draw(L).rounded_rectangle(e["box"], 40, fill=(10, 14, 28, int(215*v)), outline=e.get("c", CY)+(int(255*v),), width=5); im.alpha_composite(L)
    elif k == "pause":  # dấu tạm dừng (hook khung-hinh-tam-dung)
        sp = Image.new("RGBA", (300, 300), (0,)*4); d = ImageDraw.Draw(sp); d.ellipse([20, 20, 280, 280], fill=(10, 14, 28, 200), outline=WHT, width=8)
        for x in (100, 172): d.rounded_rectangle([x, 90, x+30, 210], 8, fill=WHT)
        put(im, sp, e["cx"], e["cy"], a, back(q/.25))
    elif k == "clock":  # đồng hồ quay nhanh; spin = vòng/giây của kim phút
        c, R0 = (e["cx"], e["cy"]), e["r"]; L = Image.new("RGBA", (W, H), (0,)*4); d = ImageDraw.Draw(L); f = (255, 255, 255, int(255*a)); pt = lambda g, r: (c[0]+r*math.sin(g), c[1]-r*math.cos(g))
        d.arc([c[0]-R0, c[1]-R0, c[0]+R0, c[1]+R0], -90, -90+360*ease(q/.5), fill=f, width=9)
        for i in range(12): d.line([pt(i*math.pi/6, R0*.84), pt(i*math.pi/6, R0*.92)], fill=f, width=7)
        g = q*e.get("spin", .9)*2*math.pi; d.line([c, pt(g, R0*.72)], fill=e.get("c", YEL)+(int(255*a),), width=11); d.line([c, pt(g/12-1.2, R0*.46)], fill=f, width=13); d.ellipse([c[0]-14, c[1]-14, c[0]+14, c[1]+14], fill=f); im.alpha_composite(L)
    elif k == "grid":   # ticks = giây đánh dấu từng ô; done = giây sáng cả bảng
        T = e["ticks"]; on = sum(t >= v for v in T); z = min(10, int((t-T[on-1])*50)) if on else 10; g = int(10*math.sin(math.pi*clamp((t-e["done"])/.6)))
        put(im, grid_im(on, z, max(0, g)), 540, e["cy"], a)
        if on: put(im, pill(f"CÒN {len(T)-on} TRANG" if e.get("left") else f"NGÀY {on} / {len(T)}", 54, YEL), 700, e["cy"]+395, a, 1+.12*(1-z/10))
    elif k == "chat":   # khung tin nhắn: old = [chữ, giây gạch đỏ] · head = [chữ, giây] · lines = [[câu, giây], …] · marks = [giây hiện dấu ? đỏ từng câu] · dots = giây con bắt đầu gõ
        C = Image.new("RGBA", (W, H), (0,)*4); d = ImageDraw.Draw(C); d.rounded_rectangle([90, 630, 990, 1640], 60, fill=(241, 244, 250), outline=(120, 140, 190), width=8); d.rounded_rectangle([94, 634, 986, 760], 56, fill=(40, 100, 220)); d.rectangle([94, 700, 986, 760], fill=(40, 100, 220))
        d.text((540, 697), e.get("name", "Con yêu"), font=F(50), fill=WHT, anchor="mm"); d.text((540, 1600), "minh họa", font=F(26), fill=(140, 148, 170), anchor="mm")
        o, ts = e["old"]; w = F(42).getlength(o); g = clamp((t-ts)/.25); c = tuple(int(u+(v-u)*g) for u, v in zip((48, 120, 245), (205, 212, 226))); d.rounded_rectangle([880-w, 800, 950, 900], 44, fill=c); d.text((915-w, 850), o, font=F(42), fill=tuple(int(255+(v-255)*g) for v in (120, 126, 145)), anchor="lm")
        if g > 0: d.line([905-w, 852, 905-w+(w+20)*ease(g), 852], fill=(225, 45, 55), width=9)
        im.alpha_composite(C); hx, th = e["head"]
        if t >= th:
            n = len(e["lines"]); B = Image.new("RGBA", (780, 90+82*n+70), (0,)*4); d = ImageDraw.Draw(B); d.rounded_rectangle([0, 0, 779, B.height-1], 44, fill=(48, 120, 245)); d.text((36, 56), hx, font=F(42), fill=(255, 226, 90), anchor="lm")
            for i, (x, tl) in enumerate(e["lines"]):
                f = clamp((t-tl)/.18)
                if f > 0: d.text((36, 140+i*82), f"{i+1}. {x}", font=F(38), fill=tuple(int(u+(255-u)*f) for u in (48, 120, 245)), anchor="lm")
            put(im, B, 560, 935+B.height/2, clamp((t-th)/.12), .9+.1*back((t-th)/.25))
            for i, tm in enumerate(e.get("marks", [])):
                if t >= tm: s = Image.new("RGBA", (76, 76), (0,)*4); d = ImageDraw.Draw(s); d.ellipse([0, 0, 75, 75], fill=(235, 45, 55), outline=WHT, width=4); d.text((38, 38), "?", font=F(48), fill=WHT, anchor="mm"); put(im, s, 945, 935+140+i*82, 1, back((t-tm)/.25))
        if t >= e["dots"]:
            C = Image.new("RGBA", (200, 100), (0,)*4); d = ImageDraw.Draw(C); d.rounded_rectangle([0, 0, 199, 99], 44, fill=(214, 221, 236))
            for j in range(3): y = 50-10*max(0, math.sin((t-e["dots"])*7-j*.9)); d.ellipse([42+j*46, y-14, 70+j*46, y+14], fill=(110, 120, 148))
            put(im, C, 230, 1490, 1, back((t-e["dots"])/.25))
    elif k == "icon": put(im, icon(e["name"], q/e.get("dur", .7), e["size"], e.get("c", WHT)), e["cx"], e["cy"]+(14*math.sin(q*6) if e.get("bob") else 0), a)
    elif k == "ring" and q < .7:
        r = e.get("r0", 90)+q*330; L = Image.new("RGBA", (W, H), (0,)*4); ImageDraw.Draw(L).ellipse([e["cx"]-r, e["cy"]-r, e["cx"]+r, e["cy"]+r], outline=(255, 255, 255, int(150*(1-q/.7)*a)), width=8); im.alpha_composite(L)
    elif k == "rect":
        x0, y0, x1, y1 = e["box"]; p = ease(q/.5); L = Image.new("RGBA", (W, H), (0,)*4); ImageDraw.Draw(L).rounded_rectangle([x0, y0, x1, y0+max(60, (y1-y0)*p)], 36, outline=e.get("c", YEL)+(int(255*a),), width=7); im.alpha_composite(L)
    elif k == "arrow":
        x, y0, y1 = e["x"], e["y0"], e["y1"]; y = y0+(y1-y0)*ease(q/.3); lines([[(x, y0), (x, y)], [(x-24, y-26), (x, y), (x+24, y-26)]], e.get("c", YEL), 9)
    elif k == "line":
        (x0, y0), (x1, y1) = e["p"]; p = ease(q/.25); lines([[(x0, y0), (x0+(x1-x0)*p, y0+(y1-y0)*p)]], e.get("c", RED), e.get("w", 9))
    elif k == "road":
        p = ease(q/.6) if not e.get("hold") else 1; y = e.get("y", 1040)
        lines([[(0, y), (W*p, y)], [(0, y+90), (W*p*.96 if p < 1 else W, y+90)]], WHT, 5); lines([[(x, y+45), (x+28, y+45)] for x in range(-int(t*30) % 46-46, int(W*p), 46)], (200, 205, 220), 3)

def render(job):
    s, prev, topic, nseg, out = job; n0, n1 = round(s["start"]*FPS), round(s["end"]*FPS); n = n1-n0; box = s.get("clip", {}).get("box")
    it = frames(s["clip"], n, s["start"]) if box else None; last = None
    if box and prev and prev.get("clip", {}).get("box") == box and not s.get("noslide"):
        for last in frames(prev["clip"], round(prev["end"]*FPS)-round(prev["start"]*FPS), prev["start"]): pass
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "13", "-preset", "veryfast",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out], stdin=subprocess.PIPE)
    chip, cc, cnt, prog = s.get("chip", ""), s.get("chip_c", WHT), s.get("count"), s.get("prog", (0, 0)); same = prev and prev.get("chip") == chip
    for i in range(n):
        t = (n0+i)/FPS; im = night().copy(); im.alpha_composite(stars(), (0, 0), (0, int(t*9) % H, W, int(t*9) % H+H)); fo = clamp((n1/FPS-t)/.18); q = t-s["start"]
        put(im, text(((topic, WHT),), 40), W/2, 150)
        if chip:
            sp = pill(chip, 32, cc); z = 1 if same else back(q/.25); put(im, sp, 70-45+sp.width/2, 250, 1, z)
            if cnt: put(im, pill(cnt, 32, (190, 195, 210)), 70-45+sp.width-90+14+pill(cnt, 32, (190, 195, 210)).width/2, 250, 1, 1 if same else back((q-.08)/.25))
        d = ImageDraw.Draw(im, "RGBA"); g = 940/nseg; v = prog[0]+(prog[1]-prog[0])*clamp(q/max(.1, s["end"]-s["start"]))
        for k in range(nseg):
            x = 70+k*g; d.rounded_rectangle([x, 316, x+g-14, 326], 5, fill=(70, 76, 96)); f = clamp(v-k)
            if f > .03: d.rounded_rectangle([x, 316, x+max(10, (g-14)*f), 326], 5, fill=(160, 235, 235))
        ts = s.get("title_size", 82)
        while max([sum(F(ts).getlength(w+" ") for _, w, _ in L) for L in s.get("title", [])] or [0]) > 965: ts -= 2
        for j, L in enumerate(s.get("title", [])):
            x = 70
            for t0, w, c in L:
                if t >= t0-.02: put(im, text(((w, c),), ts), x+F(ts).getlength(w)/2, 425+j*ts*1.24, fo*clamp((t-t0+.05)/.16))
                x += F(ts).getlength(w+" ")
        if box:
            fr = next(it); x0, y0, x1, y1 = box; bw, bh = fr.size; f = ease(q/.35)
            if last is not None and f < 1: C = last.copy(); C.paste(fr, (int(bw*(1-f)), 0)); fr = C
            fz = s.get("freeze"); fz = clamp((t-fz+.03)/.1) if fz is not None else 0   # đứng hình: mất màu, tối đi, viền đỏ
            if fz > 0: g = Image.blend(ImageOps.grayscale(fr).convert("RGB"), Image.new("RGB", fr.size, (14, 26, 62)), .32); fr = Image.blend(fr, g, .92*fz)
            al = 1 if last is not None or s.get("cut_in") or s.get("noslide") else clamp(q/.25); m = mask(bw, bh); al *= clamp((n1/FPS-t)/.2) if s.get("box_out") else 1
            im.paste(fr, (x0, y0), m if al >= 1 else m.point(lambda v: int(v*al))); put(im, border(bw, bh, RED if fz > .5 else s.get("box_c", CY)), x0+bw/2, y0+bh/2, al)
        for e in s.get("els", []): element(im, e, t, fo)
        p.stdin.write(im.convert("RGB").tobytes())
    p.stdin.close(); p.wait(); return os.path.basename(out)

def render_all(scenes, outdir, topic, nseg=5, only=None, workers=6):
    os.makedirs(outdir, exist_ok=True)
    J = [(s, scenes[i-1] if i else None, topic, nseg, os.path.join(outdir, f"c{i:02d}.mp4")) for i, s in enumerate(scenes) if only is None or i in only]
    with ProcessPoolExecutor(workers) as ex:
        for r in ex.map(render, J): print(r, flush=True)
