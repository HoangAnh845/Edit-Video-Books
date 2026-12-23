# nhac.py – tự tạo nhạc nền piano ấm áp + hiệu ứng âm thanh (numpy, không dùng file ngoài, không bản quyền)
# Hook (0 → drop): Am–F–Dm–E căng, tích tắc + nhịp tim khẽ. Từ drop: C–G/B–Am–F 84 BPM dày dần
# (nhịp nhẹ sau drop+12s, chuông từ lift 1, cao trào từ lift 2), kết ngân hợp âm C, mờ 2s.
# Dùng: python -I nhac.py --total 74.3 --drop 8.92 --lifts 30.62,62.4 --events sfx.json --music music.wav --sfx sfx.wav
import argparse, json, sys, wave
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--total", type=float, required=True)
ap.add_argument("--drop", type=float, default=0.0, help="giây chuyển từ hook sang phần chính (0 = không có hook)")
ap.add_argument("--lifts", default="", help="2 mốc tăng cường độ, ví dụ 30.6,62.4")
ap.add_argument("--events", default="", help="json [[t, kind], ...] cho hiệu ứng âm thanh")
ap.add_argument("--music", default="music.wav")
ap.add_argument("--sfx", default="sfx.wav")
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--style", default="piano", help="piano (ấm áp 84 BPM) | vui-hoi-hop (vui tươi hồi hộp 128 BPM) | nhe-nhang (nhẹ nhàng 70 BPM)")
A_ = ap.parse_args()
SR = 48000
TOTAL = A_.total
DROP = A_.drop
BPM = 100
BEAT = 60 / BPM
N = int(TOTAL * SR) + SR
rng = np.random.default_rng(A_.seed)
L = np.zeros(N); R = np.zeros(N)


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def put(sig, t, pan=0.0, gain=1.0):
    i = int(t * SR)
    if i >= N: return
    sig = sig[: N - i] * gain
    L[i:i + len(sig)] += sig * (1 - max(0, pan))
    R[i:i + len(sig)] += sig * (1 + min(0, pan))


def env(n, a=0.005, d=0.3, s=0.0, rel=0.05, dur=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * (s + (1 - s) * np.exp(-t / d))
    if dur is not None:
        e *= np.clip((dur + rel - t) / rel, 0, 1)
    return e


def pluck(f, dur, bright=1.0):
    n = int((dur + 0.4) * SR); t = np.arange(n) / SR
    s = sum((0.6 / k) * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2.5 + k * 1.6 / bright)) for k in range(1, 6))
    return s * env(n, 0.003, 0.45)


def pad(freqs, dur):
    n = int((dur + 0.6) * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for f in freqs:
        for det in (-0.12, 0.12):
            s += np.sin(2 * np.pi * f * (1 + det / 100) * t + rng.random() * 6)
            s += 0.3 * np.sin(2 * np.pi * 2 * f * (1 + det / 100) * t)
    a = np.minimum(1, t / 0.35) * np.clip((dur + 0.6 - t) / 0.6, 0, 1)
    return s * a / (len(freqs) * 2.6)


def bass(f, dur):
    n = int((dur + 0.05) * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
    return s * env(n, 0.004, 0.5, 0.5, 0.04, dur)


def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def clap():
    n = int(0.25 * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n)
    s = np.convolve(s, np.ones(6) / 6, "same") - np.convolve(s, np.ones(40) / 40, "same")
    return s * np.exp(-t * 18) * 0.6


def hat(o=False):
    n = int((0.18 if o else 0.05) * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n); s = s - np.convolve(s, np.ones(8) / 8, "same")
    return s * np.exp(-t * (18 if o else 70)) * 0.35


def tick():
    n = int(0.03 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 200) * 0.5


# ================= NHẠC MỚI: piano ấm áp – truyền cảm hứng (84 BPM) =================
BPM = 84
BEAT = 60 / BPM
BAR = BEAT * 4
PL = np.zeros(N); PR = np.zeros(N)   # nhánh sẽ qua reverb


def pput(sig, t, pan=0.0, gain=1.0, wet=True):
    i = int(t * SR)
    if i >= N or t < 0: return
    sig = sig[: N - i] * gain
    tl, tr = (PL, PR) if wet else (L, R)
    tl[i:i + len(sig)] += sig * (1 - max(0, pan))
    tr[i:i + len(sig)] += sig * (1 + min(0, pan))


def piano(m, dur, vel=0.7):
    f = midi(m)
    n = int((dur + 0.6) * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 16000: break
        dec = 0.6 + 0.35 * k + f / 900
        s += (vel ** (0.6 + 0.25 * k)) / k ** 1.2 * np.sin(2 * np.pi * fk * t + 0.3 * k) * np.exp(-t * dec)
    s += rng.standard_normal(n) * np.exp(-t * 120) * 0.02 * vel
    damp = np.clip((dur + 0.35 - t) / 0.35, 0, 1)
    att = np.minimum(1, t / 0.004)
    return s * att * damp * 0.5


def strings(ms, dur, gain=1.0):
    n = int((dur + 1.2) * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for m in ms:
        f = midi(m)
        for det in (-0.25, 0, 0.25):
            ph = rng.random() * 6
            vib = 0.0025 * np.sin(2 * np.pi * 5.2 * t + ph)
            saw = sum(np.sin(2 * np.pi * f * (1 + det / 100) * k * t * (1 + vib) + ph * k) / k for k in range(1, 6))
            s += saw
    a = np.minimum(1, t / 0.6) * np.clip((dur + 1.2 - t) / 1.2, 0, 1)
    return s * a * gain / (len(ms) * 6)


def bell(m, dur=1.2):
    f = midi(m); n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 3) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6) \
        + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9)
    return s * np.minimum(1, t / 0.002) * 0.35


def shaker():
    n = int(0.09 * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n); s = s - np.convolve(s, np.ones(4) / 4, "same")
    return s * np.minimum(1, t / 0.015) * np.exp(-t * 45) * 0.18


def softkick():
    n = int(0.4 * SR); t = np.arange(n) / SR
    f = 45 + 60 * np.exp(-t * 25)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * 0.9


# ================= KIỂU "vui-hoi-hop": vui tươi + hồi hộp, 128 BPM (giống nhạc mẫu hook-phat-sang-canh-dai) =================
# Hook: Rê thứ, dây gảy pizzicato rón rén + tích tắc + trống trầm, dây kéo dâng dần tới drop.
# Từ drop: Fa trưởng F–C–Dm–Bb, bass gảy nảy, marimba giai điệu nhún nhảy, búng tay phách 2–4,
# lifts[0] thêm chuông glockenspiel, lifts[1] thêm vỗ tay + giai điệu lên quãng 8. Kết hợp âm Fa gảy ngắn + chuông.
def pizz(m, vel=0.7):
    f = midi(m); n = int(0.45 * SR); t = np.arange(n) / SR
    s = sum((1.0 / k ** 1.1) * np.sin(2 * np.pi * f * k * t + k) * np.exp(-t * (9 + 5 * k + f / 120)) for k in range(1, 8))
    return s * np.minimum(1, t / 0.0025) * vel * 0.55


def marimba(m, vel=0.7):
    f = midi(m); n = int(0.6 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 28) \
        + 0.12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60)
    return s * np.minimum(1, t / 0.0015) * vel * 0.5


def snap():
    n = int(0.08 * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n); s = s - np.convolve(s, np.ones(6) / 6, "same")
    return s * np.exp(-t * 70) * 0.35


def boom():
    n = int(0.7 * SR); t = np.arange(n) / SR
    f = 38 + 40 * np.exp(-t * 18)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5) * 0.9


def compose_vui():
    global BPM, BEAT, BAR
    BPM = 128; BEAT = 60 / BPM; BAR = BEAT * 4
    E8 = BEAT / 2
    # ---- hook: Dm – Bb – Gm – A (rón rén) ----
    hk = [(38, [50, 53, 57, 53]), (34, [50, 53, 58, 53]), (43, [50, 55, 58, 55]), (45, [49, 52, 57, 52])]
    t0, b = 0.0, 0
    while t0 < DROP - 0.05:
        bm, arp = hk[b % 4]
        pput(boom(), t0, gain=0.35, wet=False)
        pput(pizz(bm, 0.8), t0, pan=-0.2, gain=0.8)
        for k in range(8):
            tk = t0 + k * E8
            if tk >= DROP - 0.05: break
            pput(pizz(arp[k % 4] + (12 if k in (3, 7) else 0), 0.6 if k % 2 == 0 else 0.45), tk, pan=0.25, gain=0.6)
            pput(tick(), tk, pan=0.45, gain=0.16, wet=False)
        d = min(BAR, DROP - t0)
        pput(strings([62, 65, 69] if b % 2 == 0 else [62, 65, 70], d, 1.0), t0, gain=0.18 + 0.25 * t0 / max(DROP, 1))
        t0 += BAR; b += 1
    # ---- chính: F – C – Dm – Bb ----
    prog = [(41, [65, 69, 72]), (36, [64, 67, 72]), (38, [65, 69, 74]), (34, [65, 70, 74])]
    mel = [[77, None, 81, None, 84, 81, None, 77], [76, None, 79, None, 84, 79, None, 76],
           [77, None, 81, None, 86, 84, 81, None], [77, 79, 81, None, 82, None, 79, None]]
    END = TOTAL - 2.5
    _lf = [float(x) for x in A_.lifts.split(",") if x.strip()]
    L1 = _lf[0] if _lf else DROP + (TOTAL - DROP) * 0.4
    L2 = _lf[1] if len(_lf) > 1 else DROP + (TOTAL - DROP) * 0.8
    t0, b = DROP, 0
    while t0 < END - 0.05:
        bm, ch = prog[b % 4]
        lvl = 0.8 if t0 < L1 else (0.9 if t0 < L2 else 1.0)
        for k in range(8):
            tk = t0 + k * E8
            if tk >= END: break
            if k in (0, 3, 4, 6):                       # bass gảy nảy, nhảy quãng 8
                pput(pizz(bm + (12 if k in (3, 6) else 0), 0.85), tk, pan=-0.15, gain=0.75 * lvl)
            if k % 2 == 1:                              # đệm gảy hợp âm phách lẻ
                for j, m in enumerate(ch):
                    pput(pizz(m - 12, 0.4), tk + j * 0.004, pan=0.2, gain=0.35 * lvl)
            m = mel[b % 4][k]
            if m and b >= 1:
                pput(marimba(m, 0.7), tk, pan=-0.25, gain=0.55 * lvl)
                if t0 >= L2:
                    pput(marimba(m + 12, 0.5), tk, pan=0.3, gain=0.3)
            if t0 >= L1 and m and k in (0, 4):
                pput(bell(m + 12, 0.8), tk, pan=0.35, gain=0.18 * lvl)
        for q in range(4):                               # nhịp
            tq = t0 + q * BEAT
            if tq >= END: break
            if q in (0, 2):
                pput(softkick(), tq, gain=0.28 * lvl, wet=False)
            if q in (1, 3):
                pput(snap(), tq, pan=0.3, gain=0.8 * lvl)
                if t0 >= L2:
                    pput(clap() * 0.5, tq, gain=0.3, wet=False)
            pput(shaker(), tq + E8, pan=0.4, gain=0.6 * lvl, wet=False)
        t0 += BAR; b += 1
    # kết: hợp âm Fa gảy + chuông
    for j, m in enumerate([41, 53, 60, 65, 69, 72, 77]):
        pput(pizz(m, 0.8), END + j * 0.03, gain=0.7)
    pput(marimba(77, 0.8), END + 0.25, gain=0.6)
    pput(bell(89, 2.0), END + 0.25, gain=0.25)
    pput(strings([53, 60, 69], 2.0, 1.0), END, gain=0.3)



# ================= KIỂU "nhe-nhang": nhẹ nhàng, ấm, 70 BPM (giống nhạc mẫu quay-tay-lien-mach-uu-dai-3d) =================
# Gm – Eb – Bb – F. Đầu video (0 → drop): pad + đàn phím điện (Rhodes) + bass ngân; từ drop: thêm trống nhẹ
# (kick mềm, rim, hi-hat chổi 16 nốt); lifts[0] thêm giai điệu chuông; lifts[1] thêm vỗ tay khẽ. Kết Bb ngân.
def rhodes(m, dur, vel=0.6):
    f = midi(m); n = int((dur + 0.8) * SR); t = np.arange(n) / SR
    trem = 1 + 0.12 * np.sin(2 * np.pi * 4.5 * t)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 1.2) + 0.25 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 3) \
        + 0.12 * np.sin(2 * np.pi * f * 7.1 * t) * np.exp(-t * 18)
    damp = np.clip((dur + 0.5 - t) / 0.5, 0, 1)
    return s * trem * damp * np.minimum(1, t / 0.004) * vel * 0.45


def subbass(m, dur):
    f = midi(m); n = int((dur + 0.3) * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
    return s * np.minimum(1, t / 0.03) * np.clip((dur + 0.3 - t) / 0.3, 0, 1) * 0.5


def brush():
    n = int(0.12 * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n); s = s - np.convolve(s, np.ones(3) / 3, "same")
    return s * np.minimum(1, t / 0.01) * np.exp(-t * 35) * 0.12


def rim():
    n = int(0.1 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1700 * t) * 0.5 + rng.standard_normal(n) * 0.3) * np.exp(-t * 60) * 0.35


def compose_nhe():
    global BPM, BEAT, BAR
    BPM = 70; BEAT = 60 / BPM; BAR = BEAT * 4
    prog = [(43, [58, 62, 65, 70]), (39, [58, 63, 67, 70]), (46, [58, 62, 65, 69]), (41, [57, 60, 65, 69])]
    mel = [[74, 77, 74, 72], [70, 72, 74, 75], [74, 72, 70, 69], [72, 69, 65, 67]]
    END = TOTAL - 3.0
    _lf = [float(x) for x in A_.lifts.split(",") if x.strip()]
    L1 = _lf[0] if _lf else TOTAL * 0.5
    L2 = _lf[1] if len(_lf) > 1 else TOTAL * 0.85
    t0, b = 0.0, 0
    while t0 < END - 0.05:
        bm, ch = prog[b % 4]
        d = min(BAR, END - t0)
        beat_on = t0 >= DROP - 0.01
        lvl = 0.8 if t0 < L1 else (0.9 if t0 < L2 else 1.0)
        pput(subbass(bm, d), t0, gain=0.55 * lvl, wet=False)
        pput(strings(ch[:3], d, 1.0), t0, gain=0.22 * lvl)
        for k, (off, j) in enumerate([(0, 0), (1.5, 2), (2, 1), (3, 3), (3.5, 2)]):     # Rhodes rải thưa
            tk = t0 + off * BEAT
            if tk < END:
                pput(rhodes(ch[j], BEAT * 1.4, 0.55 if k == 0 else 0.42), tk, pan=0.15 * (j - 1.5), gain=0.6 * lvl)
        if t0 >= L1 - 0.01:
            for j, m in enumerate(mel[b % 4]):
                if t0 + j * BEAT < END:
                    pput(bell(m + (12 if t0 >= L2 else 0), 1.0), t0 + j * BEAT, pan=-0.3, gain=0.16 * lvl)
        if beat_on:
            for q in range(4):
                tq = t0 + q * BEAT
                if tq >= END: break
                if q == 0 or (q == 2 and b % 2 == 1):
                    pput(softkick(), tq, gain=0.3 * lvl, wet=False)
                if q in (1, 3):
                    pput(rim(), tq, pan=0.1, gain=0.5 * lvl)
                    if t0 >= L2:
                        pput(clap() * 0.4, tq, gain=0.22, wet=False)
                for s16 in range(4):
                    pput(brush(), tq + s16 * BEAT / 4, pan=0.35, gain=(1.0 if s16 % 2 == 0 else 0.6) * lvl, wet=False)
            pput(softkick(), t0 + 2.5 * BEAT, gain=0.18 * lvl, wet=False)
        t0 += BAR; b += 1
    for j, m in enumerate([46, 58, 62, 65, 70, 74]):
        pput(rhodes(m, 2.8, 0.55), END + j * 0.05, gain=0.6)
    pput(subbass(46, 2.6), END, gain=0.5, wet=False)
    pput(strings([58, 62, 65], 2.8, 1.0), END, gain=0.25)
    pput(bell(82, 2.0), END + 0.3, gain=0.18)


if A_.style == "vui-hoi-hop":
    compose_vui()
elif A_.style == "nhe-nhang":
    compose_nhe()
else:
    # chord = (bass midi, [voicing tay phải])
    Am, F, Dm, E = (45, [60, 64, 69, 71]), (41, [60, 65, 69, 72]), (38, [62, 65, 69, 74]), (40, [59, 64, 68, 71])
    Cmaj, Gb, Amin, Fmaj = (36, [60, 64, 67, 72]), (35, [62, 67, 71, 74]), (33, [60, 64, 69, 72]), (29, [60, 65, 69, 72])
    PAT = [0, 2, 1, 3, 2, 1, 3, 2]   # ngón rải 8 nốt/ô nhịp

    # ---- hook: Am – F – Dm – E (căng, thưa) ----
    _r = [0.0, 0.32, 0.64, 0.832, 1.0]
    hook = [(DROP * _r[i], ch, DROP * (_r[i + 1] - _r[i])) for i, ch in enumerate([Am, F, Dm, E])] if DROP > 2 else []
    for t0, (b, ch), d in hook:
        pput(piano(b, d, 0.55), t0, gain=0.9)
        pput(piano(b + 12, d, 0.4), t0, gain=0.5)
        step = BEAT / 2
        k = 0
        while k * step < d - 0.05:
            m = ch[PAT[k % 8]] + (12 if k % 8 in (3, 6) else 0)
            pput(piano(m, step * 1.6, 0.42), t0 + k * step, pan=0.25 * ((m % 7) / 3.5 - 1), gain=0.55)
            k += 1
        pput(strings([x - 12 for x in ch[:3]], d, 0.7), t0, gain=0.6)
    t = 0.0
    while t < DROP - 0.1:            # tích tắc khẽ
        pput(tick(), t, pan=0.4, gain=0.18, wet=False); t += BEAT / 2
    for tt in np.arange(0, DROP - 0.5, BEAT * 2):  # nhịp tim trầm
        pput(softkick(), tt, gain=0.18, wet=False); pput(softkick(), tt + 0.22, gain=0.11, wet=False)

    # ---- chính: C – G/B – Am – F, lớp dần lên ----
    prog = [Cmaj, Gb, Amin, Fmaj]
    END_GROOVE = TOTAL - 3.0
    _lf = [float(x) for x in A_.lifts.split(",") if x.strip()]
    LIFT1 = _lf[0] if len(_lf) > 0 else DROP + (TOTAL - DROP) * 0.35
    LIFT2 = _lf[1] if len(_lf) > 1 else DROP + (TOTAL - DROP) * 0.8
    melody = [[76, 79, 81, 79], [74, 79, 78, 74], [72, 76, 79, 76], [72, 77, 76, 74]]
    t0, b = DROP, 0
    while t0 < END_GROOVE - 0.1:
        bass_m, ch = prog[b % 4]
        d = min(BAR, END_GROOVE - t0)
        lvl = 0.75 if t0 < LIFT1 else (0.9 if t0 < LIFT2 else 1.0)
        pput(piano(bass_m + 12, d, 0.6), t0, pan=-0.2, gain=0.85 * lvl)
        pput(piano(bass_m + 24, d, 0.45), t0, pan=-0.2, gain=0.45 * lvl)
        for k in range(8):
            tk = t0 + k * BEAT / 2
            if tk >= END_GROOVE: break
            m = ch[PAT[k]]
            pput(piano(m, BEAT * 0.9, 0.5 if k % 2 == 0 else 0.4), tk, pan=0.2, gain=0.5 * lvl)
        pput(strings(ch[:3], d, 1.0), t0, gain=(0.35 if t0 < LIFT1 else 0.55) * lvl)
        if t0 >= LIFT1 - 0.01:      # chuông giai điệu
            for j, m in enumerate(melody[b % 4]):
                if t0 + j * BEAT < END_GROOVE:
                    pput(bell(m + 12 if t0 >= LIFT2 else m), t0 + j * BEAT, pan=-0.35, gain=0.32 * lvl)
        if t0 >= DROP + 12.0:        # nhịp nhẹ
            for q in range(4):
                tq = t0 + q * BEAT
                if tq >= END_GROOVE: break
                if q in (0, 2) or (t0 >= LIFT2 and q == 3):
                    pput(softkick(), tq, gain=0.2 * lvl, wet=False)
                pput(shaker(), tq + BEAT / 2, pan=0.4, gain=0.8 * lvl, wet=False)
                if t0 >= LIFT1:
                    pput(shaker(), tq, pan=0.4, gain=0.5 * lvl, wet=False)
                if t0 >= LIFT2 and q in (1, 3):
                    pput(clap() * 0.5, tq, gain=0.35, wet=False)
        t0 += BAR; b += 1
    # kết: C ngân dài
    pput(piano(36, 2.8, 0.7), END_GROOVE, gain=0.9)
    for j, m in enumerate([48, 55, 60, 64, 67, 72]):
        pput(piano(m, 2.8 - j * 0.06, 0.5), END_GROOVE + j * 0.06, gain=0.45)
    pput(strings([48, 55, 64], 2.8, 1.0), END_GROOVE, gain=0.6)
    pput(bell(84, 2.5), END_GROOVE + 0.4, gain=0.3)

# reverb phòng hòa nhạc (IR nhiễu suy giảm, FFT)
ir_n = int(2.4 * SR); ti = np.arange(ir_n) / SR
irL = rng.standard_normal(ir_n) * np.exp(-ti * 2.9); irR = rng.standard_normal(ir_n) * np.exp(-ti * 2.9)
pre = int(0.022 * SR)
irL[:pre] = 0; irR[:pre] = 0
for ir in (irL, irR):     # mềm phần cao
    ir[:] = np.convolve(ir, np.ones(5) / 5, "same")
irL /= np.sqrt(np.sum(irL ** 2)); irR /= np.sqrt(np.sum(irR ** 2))
M = 1 << int(np.ceil(np.log2(N + ir_n)))
wetL = np.fft.irfft(np.fft.rfft(PL, M) * np.fft.rfft(irL, M), M)[:N]
wetR = np.fft.irfft(np.fft.rfft(PR, M) * np.fft.rfft(irR, M), M)[:N]
L += PL * 0.85 + wetL * 0.32
R += PR * 0.85 + wetR * 0.32
mus = np.stack([L, R], 1)[: int(TOTAL * SR)]
mus /= np.max(np.abs(mus)) + 1e-9
mus *= 0.8
fo = int(2.0 * SR)
mus[-fo:] *= np.linspace(1, 0, fo)[:, None]

# ---------- hiệu ứng âm thanh ----------
S2 = np.zeros((int(TOTAL * SR), 2))


def sput(sig, t, gain=1.0):
    i = int(t * SR)
    sig = sig[: len(S2) - i] * gain
    S2[i:i + len(sig)] += sig[:, None]


def whoosh(d=0.45):
    n = int(d * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n)
    out = np.zeros(n); y = 0
    for i in range(n):  # lọc thông thấp quét
        a = 0.02 + 0.25 * np.sin(np.pi * i / n)
        y += a * (s[i] - y); out[i] = y
    return out * np.sin(np.pi * t / d) ** 2 * 2.2


def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR
    f = 500 + 900 * (1 - np.exp(-t * 40))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35) * 0.8


def riser(d=1.35):
    n = int(d * SR); t = np.arange(n) / SR
    f = 200 * (1 + 6 * (t / d) ** 2)
    s = 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * rng.standard_normal(n) * (t / d)
    return s * (t / d) ** 2


def impact(big=True):
    n = int((1.0 if big else 0.5) * SR); t = np.arange(n) / SR
    f = 40 + 120 * np.exp(-t * 18)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (4 if big else 8))
    s += rng.standard_normal(n) * np.exp(-t * 25) * 0.4
    return s


def ding():
    n = int(1.2 * SR); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * dcy) for f, a, dcy in
            [(1318.5, 0.6, 3), (1975.5, 0.35, 4), (2637, 0.2, 6), (1567.98, 0.3, 3.5)])
    return s * 0.7


def swish(d=0.32):
    """chuyển cảnh: tiếng gió lướt ngắn, sáng hơn whoosh, đỉnh rơi đúng điểm cắt"""
    n = int(d * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n)
    hp = s - np.convolve(s, np.ones(12) / 12, "same")
    lp = np.convolve(hp, np.ones(3) / 3, "same")
    e = (t / d) ** 2 * np.exp(-((t / d) - 0.75) ** 2 * 18) / 0.5
    return lp * np.clip(e, 0, 1) * 1.4


def zoomwhoosh(d=0.55):
    """hút vào rồi bật ra: nhiễu + sóng quét lên, đỉnh ở ~0.25s"""
    n = int(d * SR); t = np.arange(n) / SR
    f = 120 + 900 * (t / d) ** 1.5
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35
    s = rng.standard_normal(n); s = s - np.convolve(s, np.ones(10) / 10, "same")
    e = np.exp(-((t - 0.25) / 0.11) ** 2)
    return (tone + s * 0.6) * e * 1.3


def flash(d=0.7):
    """chớp sáng: tiếng 'shimmer' cao + nhiễu trắng tắt dần"""
    n = int(d * SR); t = np.arange(n) / SR
    sh = sum(np.sin(2 * np.pi * f * t) for f in (2093, 2637, 3136, 4186)) * 0.15
    s = rng.standard_normal(n); s = s - np.convolve(s, np.ones(6) / 6, "same")
    e = np.minimum(1, t / 0.2) * np.exp(-np.maximum(0, t - 0.2) * 6)
    return (sh + s * 0.4) * e


def tick_t():
    n = int(0.06 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1800 * t) * 0.5 + rng.standard_normal(n) * 0.2) * np.exp(-t * 90)


# ---- bộ âm thanh chuyển cảnh (mỗi kiểu một tiếng, đỉnh ở ~0.15s sau mốc cắt) ----
def lp_noise(n, a):
    s = rng.standard_normal(n); out = np.zeros(n); y = 0.0
    for i in range(n):
        y += a[i] * (s[i] - y); out[i] = y
    return out


def tr_soft():   # gió nhẹ, mềm
    d = 0.35; n = int(d * SR); t = np.arange(n) / SR
    return lp_noise(n, 0.03 + 0.08 * np.sin(np.pi * t / d)) * np.sin(np.pi * t / d) ** 3 * 3


def tr_low():    # vút trầm
    d = 0.45; n = int(d * SR); t = np.arange(n) / SR
    return lp_noise(n, 0.01 + 0.05 * np.sin(np.pi * t / d)) * np.sin(np.pi * t / d) ** 2 * 5


def tr_b():      # vút sáng ngắn
    return swish(0.32) * 0.8


def tr_paper():  # lật giấy: nhiều tiếng sột soạt nhỏ
    d = 0.32; n = int(d * SR); out = np.zeros(n)
    for k in range(7):
        st = int((0.02 + k * 0.035 + rng.random() * 0.01) * SR)
        m = int(0.03 * SR)
        b = rng.standard_normal(m); b = b - np.convolve(b, np.ones(3) / 3, "same")
        b *= np.exp(-np.arange(m) / SR * 90) * (0.5 + 0.5 * np.sin(np.pi * k / 6))
        out[st:st + m] += b[: n - st]
    return out * 0.9


def tr_glitch():  # nhiễu số
    d = 0.22; n = int(d * SR); t = np.arange(n) / SR; out = np.zeros(n)
    for k in range(4):
        st = int(k * 0.05 * SR); m = int(0.035 * SR); f = [880, 1320, 660, 1760][k]
        tt = np.arange(m) / SR
        out[st:st + m] += np.sign(np.sin(2 * np.pi * f * tt)) * 0.25 * np.exp(-tt * 40)
    return out


def tr_shimmer():  # lấp lánh nhẹ
    d = 0.6; n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t + i) * np.exp(-np.maximum(0, t - 0.05 * i) * 7) * (t >= 0.05 * i)
            for i, f in enumerate((1568, 2093, 2637, 3136)))
    return s * 0.18


def tr_thump():   # nhịp "bụp" mềm
    n = int(0.3 * SR); t = np.arange(n) / SR
    f = 70 + 80 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * 0.8


def tr_wind():    # gió quét
    d = 0.55; n = int(d * SR); t = np.arange(n) / SR
    return lp_noise(n, 0.02 + 0.12 * (t / d) * np.sin(np.pi * t / d)) * np.sin(np.pi * t / d) ** 2 * 3.5


ev = json.load(open(A_.events)) if A_.events else []
for t, k in ev:
    if k == "pop": sput(pop(), t, 0.55)
    elif k == "whoosh": sput(whoosh(), max(0, t - 0.15), 0.45)
    elif k == "riser": sput(riser(DROP - t), t, 0.5)
    elif k == "impact": sput(impact(True), t, 0.8)
    elif k == "impact_s": sput(impact(False), t, 0.55)
    elif k == "ding": sput(ding(), t, 0.6)
    elif k == "swish": sput(swish(0.40), max(0, t - 0.15), 0.4)
    elif k == "tr_soft": sput(tr_soft(), max(0, t - 0.02), 0.45)
    elif k == "tr_low": sput(tr_low(), max(0, t - 0.07), 0.45)
    elif k == "tr_b": sput(tr_b(), max(0, t - 0.09), 0.4)
    elif k == "tr_a": sput(swish(0.40), max(0, t - 0.15), 0.35)
    elif k == "tr_paper": sput(tr_paper(), t, 0.5)
    elif k == "tr_glitch": sput(tr_glitch(), t + 0.05, 0.35)
    elif k == "tr_shimmer": sput(tr_shimmer(), t, 0.4)
    elif k == "tr_thump": sput(tr_thump(), t + 0.12, 0.5)
    elif k == "tr_wind": sput(tr_wind(), max(0, t - 0.12), 0.4)
    elif k == "tr_zoom": sput(zoomwhoosh(), max(0, t - 0.10), 0.45)
    elif k == "tr_flash": sput(flash(), max(0, t - 0.05), 0.45)
    elif k == "zoomwhoosh": sput(zoomwhoosh(), max(0, t - 0.25), 1.0)
    elif k == "flash": sput(flash(), max(0, t - 0.2), 0.9)
    elif k == "tick_t": sput(tick_t(), t, 0.3)
S2 = np.clip(S2, -1, 1)


def save(path, x):
    x = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())


save(A_.music, mus)
save(A_.sfx, S2)
print("ok")
