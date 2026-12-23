# whisper_words.py – lấy mốc thời gian từng từ bằng faster-whisper (model medium, int8 CPU)
# Dùng: python -I whisper_words.py <audio/video> <out.json> [<audio2> <out2.json> ...]
# In ra từng câu và "từ|giây" để ghép phụ đề. Giải mã âm thanh bằng ffmpeg (tránh lỗi PyAV trên máy).
import sys, json, subprocess, os
import numpy as np
from faster_whisper import WhisperModel

def load(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()

m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
for src, out in zip(sys.argv[1::2], sys.argv[2::2]):
    segs, _ = m.transcribe(load(src), language="vi", word_timestamps=True, vad_filter=False)
    res = [{"start": s.start, "end": s.end, "text": s.text,
            "words": [{"w": w.word, "s": w.start, "e": w.end} for w in s.words]} for s in segs]
    json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.stdout.reconfigure(encoding="utf-8")
    for s in res:
        print(f"{s['start']:6.2f}-{s['end']:6.2f} {s['text'].strip()}")
        print("   " + " ".join(f"{w['w'].strip()}|{w['s']:.2f}" for w in s["words"]))
