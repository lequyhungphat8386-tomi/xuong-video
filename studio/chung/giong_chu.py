"""Thư viện DÙNG CHUNG mọi kênh: giọng đọc (Edge, Gemini), căn thời gian từng chữ (whisper), phụ đề, ngắt dòng.

KHÔNG chứa phong cách của kênh nào (màu, nhạc, giọng mô tả, bố cục...). Phong cách nằm ở
studio/kenh/<kênh>/phong-cach.json. Sửa file này là ảnh hưởng MỌI kênh (Tin Chay, Behapy, Ommani...):
chỉ sửa lỗi hoặc thêm hàm mới, không đổi hành vi hàm cũ.

Dùng:  sys.path.insert(0, "<gốc kho>/studio/chung");  import giong_chu as G
"""
import asyncio
import json
import os
import re
import subprocess
import unicodedata
import urllib.error
import urllib.request

GEMINI_MODEL = os.environ.get("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
GEMINI_VOICE = os.environ.get("GEMINI_TTS_VOICE", "Leda")


def upper_vi(s):
    return unicodedata.normalize("NFC", s).upper()


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def balance(draw, text, fnt, max_w, n):
    """Chia text thành n dòng có độ dài gần bằng nhau (tránh 1 chữ mồ côi)."""
    ws = text.split()
    if n <= 1 or len(ws) <= n:
        return [text] if n <= 1 else ws
    best, best_cost = None, 1e9

    def rec(i, k, acc):
        nonlocal best, best_cost
        if k == 1:
            ln = acc + [" ".join(ws[i:])]
            widths = [draw.textlength(x, font=fnt) for x in ln]
            if max(widths) <= max_w:
                cost = max(widths) - min(widths)
                if cost < best_cost:
                    best, best_cost = ln, cost
            return
        for j in range(i + 1, len(ws) - k + 2):
            rec(j, k - 1, acc + [" ".join(ws[i:j])])
    rec(0, n, [])
    return best or wrap(draw, text, fnt, max_w)


async def tts_one(text, voice, rate, pitch, out_mp3):
    import edge_tts
    words = []
    for attempt in range(4):
        try:
            com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
            words, buf = [], bytearray()
            async for ch in com.stream():
                if ch["type"] == "audio":
                    buf += ch["data"]
                elif ch["type"] == "WordBoundary":
                    words.append((ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]))
            open(out_mp3, "wb").write(buf)
            return words
        except Exception as e:
            print("edge-tts lỗi, thử lại:", e)
            await asyncio.sleep(2 + attempt * 3)
    raise RuntimeError("Edge TTS không chạy được")


def _find_audio(obj):
    """Tìm dữ liệu âm thanh base64 trong phản hồi Gemini (Interactions hoặc generateContent)."""
    if isinstance(obj, dict):
        if obj.get("type") == "audio" and isinstance(obj.get("data"), str):
            return obj["data"]
        inl = obj.get("inlineData") or obj.get("inline_data")
        if isinstance(inl, dict) and isinstance(inl.get("data"), str):
            return inl["data"]
        for v in obj.values():
            r = _find_audio(v)
            if r:
                return r
    elif isinstance(obj, list):
        for v in reversed(obj):
            r = _find_audio(v)
            if r:
                return r
    return None


def gemini_tts(text, style, out_wav, voice=None, model=None):
    """Giọng Gemini (miễn phí qua Google AI Studio). Trả True nếu thành công.
    style = mô tả giọng (lấy từ phong-cach.json của kênh); voice/model mặc định theo biến môi trường."""
    voice = voice or GEMINI_VOICE
    model = model or GEMINI_MODEL
    import base64
    import time
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return False
    body = {
        "model": model,
        "input": [{"type": "user_input", "content": [{"type": "text", "text": text,
                   "annotations": [{"type": "speech_metadata", "style": style}]}]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": voice}]},
    }
    url = "https://generativelanguage.googleapis.com/v1beta/interactions"
    # QC G3 (anh hỏi 07/12 "các giọng khác nhau à?"): mọi video cùng 1 model giọng. Không tự chuyển sang flash-lite
    # (giọng Leda của lite nghe khác); chỉ dùng lite khi đặt GEMINI_CHO_LITE=1.
    models = [model] + ([m for m in ("gemini-3.8-flash-lite-tts",) if m != model] if os.environ.get("GEMINI_CHO_LITE") == "1" else [])
    for attempt in range(8):
        body["model"] = models[0]
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                         headers={"x-goog-api-key": key, "Content-Type": "application/json"})
            data = json.loads(urllib.request.urlopen(req, timeout=120).read())
            b64 = _find_audio(data)
            if not b64:
                raise RuntimeError("không thấy âm thanh trong phản hồi: " + json.dumps(data)[:300])
            raw = base64.b64decode(b64)
            if raw[:4] != b"RIFF":  # PCM trần 24 kHz 16-bit mono
                pcm = out_wav + ".pcm"
                open(pcm, "wb").write(raw)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", pcm, out_wav], check=True)
            else:
                open(out_wav, "wb").write(raw)
            # cắt khoảng lặng đầu/cuối
            tmp = out_wav + ".trim.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out_wav, "-af",
                            "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                            "silenceremove=start_periods=1:start_threshold=-45dB,areverse", tmp], check=True)
            os.replace(tmp, out_wav)
            print(f"Giọng Gemini: {body['model']} / {voice}")
            return True
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="ignore")[:300]
            print(f"Gemini TTS lỗi {e.code}: {msg}")
            if e.code == 429 and "per day" in msg:
                models.pop(0)  # hết lượt ngày của model này: thử model khác
                if not models:
                    return False
                continue
            if e.code in (429, 500, 503):
                time.sleep(25 * (attempt + 1))
                continue
            return False
        except Exception as e:
            print("Gemini TTS lỗi:", e)
            time.sleep(5)
    return False


_WHISPER = None


def whisper_words(path, text):
    """Lấy thời gian từng từ bằng faster-whisper rồi căn về câu gốc (cho giọng không có mốc từ)."""
    global _WHISPER
    try:
        from faster_whisper import WhisperModel
        if _WHISPER is None:
            _WHISPER = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
        import numpy as np
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                             capture_output=True, check=True).stdout
        audio = np.frombuffer(pcm, dtype=np.float32)
        segs, _ = _WHISPER.transcribe(audio, language="vi", word_timestamps=True, condition_on_previous_text=False)
        words = [(w.start, w.end, w.word.strip()) for sg in segs for w in (sg.words or [])]
        return align_words(text, words)
    except Exception as e:
        print("whisper lỗi:", e)
        return []


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def chunk_words(words, max_chars=30, max_words=7):
    """Gom từ thành cụm phụ đề, ngắt ở dấu câu."""
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        text = " ".join(x[2] for x in cur)
        if len(cur) >= max_words or len(text) >= max_chars or re.search(r"[,.;:!?]$", w[2]):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return [(c[0][0], c[-1][1], " ".join(x[2] for x in c)) for c in chunks]


# Chia phụ đề theo CỤM NGHĨA (Tin Chay, anh góp ý 15/12: "người ăn chay thiếu" / "chất" bị gãy).
# Ngắt ưu tiên: dấu câu > trước liên từ > trước giới từ; tránh kết đoạn bằng hư từ, tránh đoạn 1–2 từ lẻ.
# chunk_words ở trên GIỮ NGUYÊN vì máy dựng Behapy (nhánh behapy-video) đang gọi.
_NGAT_MANH = {"và", "nhưng", "hoặc", "hay", "vì", "nếu", "khi", "để", "mà", "rằng", "nên", "thì", "bởi", "do",
              "song", "còn", "tuy", "dù", "nhờ"}
_NGAT_VUA = {"của", "cho", "với", "tại", "ở", "từ", "trong", "theo", "về", "đến", "tới", "bằng", "qua", "như",
             "sau", "trước", "giữa", "cùng", "nhằm", "giúp", "gồm", "là", "được", "bị", "đã", "đang", "sẽ",
             "trên", "dưới"}
_KHONG_KET = _NGAT_MANH | _NGAT_VUA | {"các", "những", "một", "mỗi", "rất", "không", "chưa", "cũng",
                                     "vẫn", "đều", "ông", "bà", "anh", "chị", "cô", "chú", "hơn", "gần", "khoảng", "khắp", "rằng"}

_SO = {"một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín", "mười", "mươi", "trăm", "nghìn", "ngàn",
       "triệu", "tỷ", "tỉ", "rưỡi", "lăm", "mốt"}

_DON_VI = {"tấn", "kg", "g", "km", "m", "ha", "lít", "đồng", "usd", "phần", "trăm", "người", "suất", "tuổi",
           "năm", "tháng", "ngày", "giờ", "phút", "lần", "món", "loại", "chiếc", "cây", "tỷ", "triệu"}


def _tu_tron(w):
    return re.sub(r"[^\w]", "", unicodedata.normalize("NFC", w), flags=re.UNICODE).lower()


def chunk_cum_nghia(words, vua=None, max_chars=44, max_words=10, min_words=3):
    """Gom từ thành đoạn phụ đề LIỀN MẠCH: mỗi đoạn là 1 cụm nghĩa trọn vẹn.
    words: [(t0, t1, chữ)]; vua(text) -> True nếu đoạn vừa khung phụ đề (mặc định: <= max_chars).
    Bắt buộc ngắt ở . ! ? ; :  — trong câu dài thì chọn chỗ ngắt tốt nhất bằng quy hoạch động."""
    if vua is None:
        def vua(t):
            return len(t) <= max_chars
    cau, cur = [], []
    for w in words:  # tách theo dấu kết câu
        cur.append(w)
        if re.search(r"[.;:!?…]$", w[2]):
            cau.append(cur)
            cur = []
    if cur:
        cau.append(cur)

    def gia_ngat(seg, i):  # chi phí ngắt TRƯỚC seg[i]
        truoc, sau = seg[i - 1][2], seg[i][2]
        if re.search(r"[,–-]$", truoc):
            return -8
        a, b = _tu_tron(truoc), _tu_tron(sau)
        c = 0 if b in _NGAT_MANH else 3 if b in _NGAT_VUA else 14
        if a in _KHONG_KET:
            c += 30
        if (a.isdigit() or a in _SO) and (b.isdigit() or b in _SO or b in _DON_VI):
            c += 30  # không tách số khỏi số/đơn vị: "ba | nghìn", "20 | tấn"
        lang = seg[i][0] - seg[i - 1][1]  # giọng đọc ngừng = ranh giới cụm tự nhiên
        return c - min(max(lang, 0.0), 0.35) * 40

    out = []
    for seg in cau:
        n = len(seg)
        best = [0.0] + [1e18] * n
        prev = [0] * (n + 1)
        for i in range(1, n + 1):
            for j in range(i - 1, -1, -1):
                k = i - j
                text = " ".join(x[2] for x in seg[j:i])
                if k > 1 and (k > max_words or not vua(text)):
                    break
                c = best[j] + 10 + max(0, min_words - k) * 40 + abs(len(text) - 30) * 0.2
                if i < n:
                    c += gia_ngat(seg, i)
                if c < best[i]:
                    best[i], prev[i] = c, j
        cut, i = [], n
        while i > 0:
            cut.append((prev[i], i))
            i = prev[i]
        for j, i in reversed(cut):
            c = seg[j:i]
            out.append((c[0][0], c[-1][1], " ".join(x[2] for x in c)))
    return out


def _norm(t):
    return re.sub(r"[^\w]", "", unicodedata.normalize("NFC", t), flags=re.UNICODE).lower()


def align_words(text, words):
    """Gắn thời gian của Edge TTS (có thể gộp nhiều chữ, vd "3 tháng 12") vào từng chữ của câu gốc.
    Chữ không khớp được nội suy theo chữ kề bên, nên phụ đề không bao giờ mất."""
    import difflib
    toks = text.split()
    if not words or not toks:
        return []
    bt = []  # tách mỗi mốc thành từng chữ, chia đều thời gian
    for (a, b, w) in words:
        parts = w.split() or [w]
        step = (b - a) / len(parts)
        for k, p_ in enumerate(parts):
            bt.append((a + k * step, a + (k + 1) * step, p_))
    times = [None] * len(toks)
    sm = difflib.SequenceMatcher(a=[_norm(t) for t in toks], b=[_norm(x[2]) for x in bt], autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = (bt[blk.b + k][0], bt[blk.b + k][1])
    first, last = bt[0][0], bt[-1][1]
    known = [i for i, x in enumerate(times) if x]
    if len(known) < max(2, len(toks) // 3):
        return []
    for i in range(len(toks)):
        if times[i]:
            continue
        prev = max([k for k in known if k < i], default=None)
        nxt = min([k for k in known if k > i], default=None)
        t0 = times[prev][1] if prev is not None else first
        t1 = times[nxt][0] if nxt is not None else last
        lo = prev if prev is not None else -1
        hi = nxt if nxt is not None else len(toks)
        n = hi - lo - 1
        k = i - lo - 1
        step = max(0.0, t1 - t0) / max(n, 1)
        times[i] = (t0 + k * step, t0 + (k + 1) * step)
    return [(times[i][0], times[i][1], toks[i]) for i in range(len(toks))]


def spoken_form(text, dic):
    """Thay từ khó đọc (tên riêng, thương hiệu) bằng cách đọc; nhớ từ gốc để phụ đề vẫn ghi đúng chữ."""
    spoken, origin = [], []
    for i, tok in enumerate(text.split()):
        core = re.sub(r"^[^\w]+|[^\w]+$", "", tok, flags=re.UNICODE)
        rep = dic.get(core)
        parts = tok.replace(core, rep).split() if rep and core else [tok]
        spoken += parts
        origin += [i] * len(parts)
    return spoken, origin


def merge_back(orig_toks, spoken, origin, words):
    """Ghép thời gian từng từ đọc về từ gốc."""
    al = align_words(" ".join(spoken), words)
    if not al:
        return []
    out = {}
    for j, (a, b, t) in enumerate(al):
        o = origin[j]
        out[o] = (out[o][0], b) if o in out else (a, b)
    return [(out[i][0], out[i][1], tok) for i, tok in enumerate(orig_toks)]


def fake_words(text, dur):
    toks = text.split()
    total = sum(len(t) + 1 for t in toks)
    t, out = 0.05, []
    for tok in toks:
        d = (dur - 0.1) * (len(tok) + 1) / total
        out.append((t, t + d, tok))
        t += d
    return out
