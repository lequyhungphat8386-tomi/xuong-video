"""TOMI · máy dựng POV (FB cá nhân + TikTok) từ phiếu Telegram — bản 3 "mẫu cố định kiểu CapCut".

Mỗi mẫu là 1 file studio/pov/mau/<A|B|C|D>.json (học từ 4 video anh gửi 07/12, đo từng khung hình):
nhịp cắt, mở đầu, màu, chữ (font, cỡ, vị trí, hiệu ứng gõ chữ/hiện), SFX, nhạc mặc định.
Anh chỉ gửi clip + chữ + tích chọn → máy gắn clip vào mẫu. Sửa mẫu = sửa file JSON, không sửa code.

Nguyên tắc (anh chốt 07/12):
- Cắt thẳng như video mẫu (không chuyển cảnh, không zoom giả → hết rung/giật).
- Giữ đúng số khung/giây của clip gốc (không ép 24/25 → 30, chính là nguyên nhân giật bản trước).
- Clip tích "giữ tiếng" → lọc ồn (RNNoise + afftdn), giữ giọng; clip còn lại tắt tiếng gốc.
- Nhạc nền chạy SUỐT video, chỉ hạ còn 25% khi có giọng. Nhạc: bài anh chọn (--nhac) hoặc nhạc mặc định của mẫu
  (studio/assets/music, tự tổng hợp). SFX tự tổng hợp (studio/assets/sfx), mức nhỏ, gặp giọng thì hạ thêm.
- Chữ vẽ thành 1 lớp khung-theo-khung (như CapCut): gõ chữ, hiện mờ, giữ nguyên bố cục khi gõ.

Cách dùng: python dung_pov.py job.json clips_dir out.mp4 [--mau A|B|C|D] [--nhac file|khong]
job.json = {"form": {...phiếu...}, "media": [{"stt":1, "duration":5}, ...]}; clip i ở clips_dir/clip-<stt>.mp4
"""
import json, math, os, re, shutil, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "assets", "fonts")
SFX_DIR = os.path.join(ROOT, "assets", "sfx")
MAU_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mau")
RNN = os.path.join(ROOT, "assets", "models", "rnnoise-std.rnnn")
W, H = 1080, 1920
FPS = 30
NHAC_TU = [("vui", "happy"), ("lofi", "lofi"), ("chill", "lofi"), ("piano", "piano_minimal"), ("buồn", "sad"),
           ("truyền cảm hứng", "inspire"), ("sôi động", "hype"), ("ấm", "acoustic_warm")]


def font(ten, size):
    return ImageFont.truetype(os.path.join(FONT, ten), size)


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def probe(f, entry, v=False):
    cmd = ["ffprobe", "-v", "error"] + (["-select_streams", "v:0"] if v else []) + ["-show_entries", entry, "-of", "csv=p=0", f]
    return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()


def wrap(draw, text, fnt, maxw, spacing=0):
    def dai(t):
        return draw.textlength(t, font=fnt) + spacing * len(t)
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if dai(t) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w_
    if cur:
        lines.append(cur)
    if len(lines) > 1:  # chia đều các dòng, tránh 1 chữ lẻ dòng cuối
        even = dai(text) / len(lines) * 1.08 + fnt.size
        if even < maxw:
            alt = wrap(draw, text, fnt, even, spacing) if even < maxw * 0.98 else lines
            if len(alt) == len(lines):
                return alt
    return lines


def tach_gio(text):
    for pat in (r"^\s*(\d{1,2}\s*[:hH]\s*\d{0,2}\s*(?:am|pm|sáng|chiều|tối)?)\s*[,\-–:]?\s*(.*)$",
                r"^\s*(\d{1,2}\s*giờ(?:\s*\d{1,2})?\s*(?:sáng|trưa|chiều|tối)?)\s*,?\s*(.*)$"):
        m = re.match(pat, text)
        if m and m.group(2):
            return m.group(1).strip(), m.group(2).strip()
    return None, text.strip()


def dinh_gio(gio, kieu):
    m = re.match(r"^(\d{1,2})\s*[:hH]\s*(\d{2})?$", gio or "")
    if not m:
        return gio
    h, mi = int(m.group(1)), m.group(2) or "00"
    if kieu == "am":
        return f"{h if h <= 12 else h - 12}:{mi} {'am' if h < 12 else 'pm'}"
    return f"{h}:{mi}"


def giu_tieng(form, n):
    v = str(form.get("tieng_goc", "không")).strip().lower()
    if v.startswith(("tất", "tat")) or v in ("có", "co", "all"):
        return set(range(1, n + 1))
    return {int(x) for x in re.findall(r"\d+", v)}


# ---------------- lớp chữ (khung theo khung, kiểu CapCut) ----------------
class Chu:
    """1 khối chữ: các dòng (text, font, gian_chu) bố cục cố định từ chữ đầy đủ; hiệu ứng go_chu (gõ từng chữ) hoặc hien (mờ dần)."""

    def __init__(self, dong, y, canh="giua", x=0.5, kieu="bong_nhe", hieu_ung="hien", a=0.0, b=1.0, toc_do_go=20, maxw=0.82):
        d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
        self.rows = []  # (dòng, font, gian_chu)
        for text, f, sp in dong:
            if text:
                self.rows += [(l, f, sp) for l in wrap(d, text, f, W * maxw, sp)]
        self.y, self.canh, self.x, self.kieu, self.hu = y, canh, x, kieu, hieu_ung
        self.a, self.b, self.tdg = a, b, toc_do_go
        self.n = sum(len(r[0]) for r in self.rows)
        self.cache = {}

    def trang_thai(self, t):
        """None nếu không hiện; ngược lại (số ký tự, alpha 0–255 làm tròn)."""
        if t < self.a or t >= self.b:
            return None
        ra = min(1.0, (self.b - t) / 0.18) if self.b - self.a > 0.6 else 1.0
        if self.hu == "go_chu":
            k = min(self.n, int((t - self.a) * self.tdg) + 1)
            return (k, int(255 * ra) // 32 * 32 if ra < 1 else 255)
        vao = min(1.0, (t - self.a) / 0.18)
        al = min(vao, ra)
        return (self.n, int(255 * al) // 32 * 32 if al < 1 else 255)

    def ve(self, st):
        if st in self.cache:
            return self.cache[st]
        k, al = st
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gap = 10
        tong = sum(f.size + gap for _, f, _ in self.rows) - gap
        y = int(H * self.y - tong / 2) if self.canh != "trai" else int(H * self.y)
        con = k
        items = []
        for l, f, sp in self.rows:
            hien = l[:max(0, con)]
            con -= len(l)
            full_w = ImageDraw.Draw(img).textlength(l, font=f) + sp * len(l)
            x0 = int(W * self.x) if self.canh == "trai" else int((W - full_w) / 2)
            if self.hu == "go_chu" and self.canh != "trai":  # gõ chữ canh giữa: dòng đang gõ tự canh giữa như CapCut
                x0 = int((W - (ImageDraw.Draw(img).textlength(hien, font=f) + sp * len(hien))) / 2)
            items.append((x0, y, hien, f, sp))
            y += f.size + gap

        def ve_dong(dr, dx, dy, fill, stroke=0, sfill=None):
            for x0, y0, s, f, sp in items:
                if not s:
                    continue
                if sp:
                    x = x0
                    for ch in s:
                        dr.text((x + dx, y0 + dy), ch, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
                        x += dr.textlength(ch, font=f) + sp
                else:
                    dr.text((x0 + dx, y0 + dy), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)

        if self.kieu in ("vien", "vien_mong"):
            sw = max(3, self.rows[0][1].size // (10 if self.kieu == "vien" else 16))
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ve_dong(ImageDraw.Draw(sh), 0, 3, (0, 0, 0, 150), sw + 2, (0, 0, 0, 150))
            img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(4)))
            ve_dong(ImageDraw.Draw(img), 0, 0, "white", sw, (20, 20, 20, 235))
        else:
            dam = self.kieu == "bong_dam"
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ve_dong(ImageDraw.Draw(sh), 0, 5 if dam else 2, (0, 0, 0, 190 if dam else 150))
            img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(8 if dam else 4)))
            ve_dong(ImageDraw.Draw(img), 0, 0, "white")
        if al < 255:
            a_ = img.getchannel("A").point(lambda v: v * al // 255)
            img.putalpha(a_)
        self.cache[st] = img
        return img


def lop_chu(khoi, total, out_dir):
    """Vẽ lớp chữ thành dãy PNG theo từng khung (khung giống nhau dùng chung file, tạo bằng hard link)."""
    os.makedirs(out_dir, exist_ok=True)
    trong = os.path.join(out_dir, "_trong.png")
    Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(trong)
    da_ve = {}
    n = int(math.ceil(total * FPS))
    for i in range(n):
        t = i / FPS
        key = tuple((j, s) for j, c in enumerate(khoi) if (s := c.trang_thai(t)) is not None)
        if key not in da_ve:
            if not key:
                da_ve[key] = trong
            else:
                img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                for j, s in key:
                    img = Image.alpha_composite(img, khoi[j].ve(s))
                p = os.path.join(out_dir, f"_k{len(da_ve)}.png")
                img.save(p, compress_level=1)
                da_ve[key] = p
        os.link(da_ve[key], os.path.join(out_dir, f"{i:05d}.png"))
    return n


# ---------------- cắt lời hỏng (ậm ừ, vấp, lặng dài) ----------------
TU_DEM = {"ừ", "ừm", "ưm", "ừa", "ờ", "ờm", "ơ", "ớ", "à", "ầ", "ậm", "ầm", "hừm", "hmm", "ừhm", "ê", "ể", "ì", "uhm", "um", "uh", "ah", "eh"}
_WHISPER = None


def _chuan(w):
    return re.sub(r"[^\w]", "", w, flags=re.UNICODE).lower()


def ti_le_giong(wav):
    st = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af",
                         "asetnsamples=8000,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level",
                         "-f", "null", "-"], capture_output=True, text=True).stderr
    lv = [float(x) for x in re.findall(r"RMS_level=(-?[\d.]+)", st.replace("-inf", "-120"))]
    return sum(v > -42 for v in lv) / max(1, len(lv))


def vung_noi(wav, dd):
    """Vùng có tiếng nói theo năng lượng (khung 20 ms) trên bản đã lọc ồn; gộp khoảng lặng < 0,35 giây."""
    import numpy as np
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, dtype=np.float32)
    n = len(x) // 320
    if n == 0:
        return [[0.0, dd]], x
    db = 10 * np.log10((x[:n * 320].reshape(n, 320) ** 2).mean(1) + 1e-10)
    nguong = max(-45.0, float(np.percentile(db, 90)) - 24)
    co = db > nguong
    vung, i = [], 0
    while i < n:
        if co[i]:
            j = i
            while j < n and co[j]:
                j += 1
            vung.append([i * 0.02, j * 0.02]); i = j
        else:
            i += 1
    gop = []
    for a, b in vung:
        if gop and a - gop[-1][1] < 0.35:
            gop[-1][1] = b
        else:
            gop.append([a, b])
    gop = [[max(0.0, a - 0.1), min(dd, b + 0.12)] for a, b in gop if b - a >= 0.15]
    return gop or [[0.0, dd]], x


def doan_giu(wav, dd, cache):
    """Các đoạn NÊN GIỮ của 1 clip giữ tiếng (giây từ đầu đoạn). Cách làm thận trọng (anh dặn 07/12 20:21, QC E7):
    1) vùng có tiếng nói theo năng lượng → bỏ lặng dài > 0,35 giây;
    2) faster-whisper nghe lời: CHỈ bỏ thêm từ đệm (ừ, ờ, à...) và cụm lặp do vấp khi máy nghe chắc chắn;
       máy nghe kém (độ tin trung bình thấp) thì không dùng, chỉ cắt lặng — tránh cắt nhầm lời thật."""
    if os.path.exists(cache):
        return json.load(open(cache))
    vung, x = vung_noi(wav, dd)
    bo_kh = []
    try:
        global _WHISPER
        from faster_whisper import WhisperModel
        import numpy as np
        if _WHISPER is None:
            _WHISPER = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
        segs, _ = _WHISPER.transcribe(x, language="vi", word_timestamps=True, condition_on_previous_text=False)
        words = [(w.start, w.end, w.word.strip(), w.probability) for sg in segs for w in (sg.words or [])]
        tin = sum(w[3] for w in words) / max(1, len(words))
        if words and tin >= 0.45:
            bo = set()
            for i, (a, b, w, p) in enumerate(words):
                if _chuan(w) in TU_DEM and p >= 0.4:
                    bo.add(i)
            for n in (4, 3, 2, 1):  # vấp: cụm lặp liền nhau, nghe chắc → bỏ lần đầu
                for i in range(len(words) - 2 * n + 1):
                    x1 = [_chuan(words[i + k][2]) for k in range(n)]
                    y1 = [_chuan(words[i + n + k][2]) for k in range(n)]
                    if x1 == y1 and all(x1) and min(words[i + k][3] for k in range(2 * n)) >= 0.5 \
                            and not (set(range(i, i + 2 * n)) & bo):
                        bo.update(range(i, i + n))
            for i in sorted(bo):
                bo_kh.append([words[i][0], words[i][1]])
            print(f"lời (tin {tin:.2f}): " + " ".join(("[" + w + "]") if i in bo else w for i, (_, _, w, _) in enumerate(words)), file=sys.stderr)
        else:
            print(f"lời: máy nghe không chắc (tin {tin:.2f}) → chỉ cắt khoảng lặng", file=sys.stderr)
    except Exception as e:
        print("whisper lỗi, chỉ cắt khoảng lặng:", e, file=sys.stderr)
    out = []
    for a, b in vung:  # trừ các khoảng từ hỏng khỏi vùng nói
        cur = [[a, b]]
        for c, d in bo_kh:
            moi = []
            for u, v in cur:
                if d <= u or c >= v:
                    moi.append([u, v])
                else:
                    if c - u > 0:
                        moi.append([u, c])
                    if v - d > 0:
                        moi.append([d, v])
            cur = moi
        out += [x_ for x_ in cur if x_[1] - x_[0] >= 0.25]
    out = out or [[0.0, dd]]
    json.dump(out, open(cache, "w"))
    return out


# ---------------- dựng ----------------
def main():
    global FPS
    job_f, clips_dir, out = sys.argv[1:4]
    job = json.load(open(job_f, encoding="utf-8"))
    form = job["form"]
    mau = (sys.argv[sys.argv.index("--mau") + 1] if "--mau" in sys.argv else str(form.get("mau", "B"))).strip().upper()[:1]
    mau = mau if os.path.exists(os.path.join(MAU_DIR, f"{mau}.json")) else "B"
    cfg = json.load(open(os.path.join(MAU_DIR, f"{mau}.json"), encoding="utf-8"))
    media = sorted([m for m in job["media"] if m.get("loai", "video") == "video"], key=lambda x: x["stt"])
    chu = form.get("chu") or {}
    giu = giu_tieng(form, len(media))
    tieu_de = str(form.get("tieu_de", "")).strip()
    tmp = tempfile.mkdtemp()

    # Chống giật (07/12): clip Telegram thường 24 fps nhưng chỉ ~18 khung khác nhau/giây (khung lặp mỗi 4 khung).
    # Ra cố định 30 fps; clip nào không phải 30 fps sạch → bỏ khung lặp (mpdecimate) rồi nội suy chuyển động (minterpolate)
    # ở độ phân giải gốc (≤1280 cao) cho nhanh, sau đó mới phóng lên 1080x1920.
    FPS = 30
    noi_suy = {}
    hdr = {}  # clip HDR → tonemap về SDR bt709 (giữ màu tự nhiên, E15)
    for m in media:
        src = os.path.join(clips_dir, f"clip-{m['stt']}.mp4")
        trc = probe(src, "stream=color_transfer", v=True).split("\n")[0].strip()
        if trc in ("arib-std-b67", "smpte2084"):
            hdr[src] = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
                        "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")
            print(f"clip {m['stt']}: HDR ({trc}) → chuyển SDR bt709", file=sys.stderr)
    for m in media:
        src = os.path.join(clips_dir, f"clip-{m['stt']}.mp4")
        r = probe(src, "stream=avg_frame_rate", v=True).split("\n")[0]
        try:
            a_, b_ = (r.split("/") + ["1"])[:2]
            f = float(a_) / float(b_)
        except (ValueError, ZeroDivisionError):
            f = 30.0
        qc = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-an", "-vf", "scale=270:-2,mpdecimate=hi=64*4:lo=64*2:frac=0.33",
                             "-f", "null", "-"], capture_output=True, text=True).stderr
        con = int((re.findall(r"frame=\s*(\d+)", qc) or ["0"])[-1])
        tong = int(probe(src, "stream=nb_frames", v=True) or 0) or max(con, 1)
        trung = 1 - con / tong
        noi_suy[m["stt"]] = abs(f - 30) > 1 or trung > 0.05
        print(f"clip {m['stt']}: {r} ({f:.1f} fps), khung lặp {trung:.0%} → {'nội suy lên 30' if noi_suy[m['stt']] else 'giữ nguyên'}", file=sys.stderr)

    clips = []
    for m in media:
        src = os.path.join(clips_dir, f"clip-{m['stt']}.mp4")
        clips.append(dict(stt=m["stt"], src=src, dur=float(probe(src, "format=duration") or m.get("duration") or 3),
                          text=str(chu.get(str(m["stt"]), "")).strip(), keep=m["stt"] in giu, ns=noi_suy[m["stt"]]))

    # ---- 1. kế hoạch cảnh ----
    nh = cfg["nhip"]
    md = cfg.get("mo_dau", {"kieu": "khong"})
    td_cfg = cfg.get("tieu_de") or {}
    shots = []  # dict(src, ss, d, clip(None = cảnh mở đầu), keep)
    if md["kieu"] in ("nha_truoc", "chuoi_tieu_de"):  # cảnh nhá trước / chuỗi cảnh dưới tiêu đề: lấy rải từ các clip
        n = md.get("so_canh") or max(4, round(md["dai"] / md["canh"]))
        L = md["canh"]
        for i in range(n):
            c = clips[i % len(clips)]
            vong = i // len(clips)
            pos = (0.35 + 0.5 * ((vong * 0.37 + i * 0.13) % 1)) * max(0.0, c["dur"] - L - 0.2)
            shots.append(dict(src=c["src"], ss=0.1 + pos, d=L, clip=None, keep=False, ns=c["ns"]))
    for ci, c in enumerate(clips):
        need = max(2.2, 1.0 + 0.06 * len(c["text"]))
        if ci == 0 and td_cfg.get("tren") == "clip_dau":
            need += float(td_cfg.get("dai", 2.2))
        if ci == 0 and cfg.get("logo_chu"):
            need = max(need, float(cfg["logo_chu"]["dai"]) + 1.2)
        c["giong"] = None
        if c["keep"] and "audio" in probe(c["src"], "stream=codec_type"):
            # lọc ồn trước, đo có lời nói không; có thì nghe lời để cắt ậm ừ, câu vấp, lặng dài (jump cut như vlog)
            ss0, dd = min(0.1, c["dur"] * 0.03), max(1.0, c["dur"] - 0.2)
            raw = f"{tmp}/r{ci}.wav"
            ff("-ss", f"{ss0:.3f}", "-t", f"{dd:.3f}", "-i", c["src"], "-vn", "-af",
               f"highpass=f=90,lowpass=f=8000,arnndn=m='{RNN}'", "-ac", "1", "-ar", "16000", raw)
            tl = ti_le_giong(raw)
            print(f"clip {c['stt']}: tỉ lệ có giọng {tl:.0%}", file=sys.stderr)
            if tl >= 0.3:
                g = f"{tmp}/g{ci}.wav"  # giọng đã lọc ồn + chuẩn âm lượng cho cả đoạn
                ff("-ss", f"{ss0:.3f}", "-t", f"{dd:.3f}", "-i", c["src"], "-vn", "-af",
                   f"highpass=f=90,lowpass=f=8000,arnndn=m='{RNN}',afftdn=nr=14:nf=-35,loudnorm=I=-15:TP=-1.5:LRA=9",
                   "-ac", "2", "-ar", "48000", g)
                c["giong"] = g
                doan = doan_giu(raw, dd, os.path.join(clips_dir, f"loi-{c['stt']}.json"))
                cat = dd - sum(b - a for a, b in doan)
                print(f"clip {c['stt']}: giữ {len(doan)} đoạn lời, cắt {cat:.1f}s ậm ừ/vấp/lặng", file=sys.stderr)
                parts = [(ss0 + a, b - a) for a, b in doan]
                c["ss0"] = ss0
            else:
                print(f"clip {c['stt']}: gần như không có lời nói sau lọc ồn → chỉ nhạc", file=sys.stderr)
                parts = [(ss0, dd)]
        elif c["keep"]:
            parts = [(min(0.1, c["dur"] * 0.03), max(1.0, c["dur"] - 0.2))]
        else:
            total = min(c["dur"] - 0.2, max(need, nh["canh"] * 2))
            k = max(1, min(5, round(total / nh["canh"])))
            L = total / k
            if L < nh["canh_ngan_nhat"] or c["dur"] < total + 0.4:
                k = max(1, int(total / nh["canh_ngan_nhat"])) if c["dur"] >= total + 0.4 else 1
                L = total / k
            span = max(0.0, c["dur"] - 0.2 - L)
            parts = [(0.1 + (span * j / (k - 1) if k > 1 else span / 2), L) for j in range(k)]  # jump cut rải đều trong clip
        for ss, d in parts:
            shots.append(dict(src=c["src"], ss=ss, d=d, clip=ci, keep=c["keep"], ns=c["ns"]))

    # ---- 2. dựng từng cảnh: khung 9:16, đúng fps gốc, màu theo mẫu, KHÔNG zoom ----
    # E15 (anh chốt 07/12 22:27): GIỮ NGUYÊN màu + chất lượng như clip gốc → không chỉnh màu theo mẫu (mau_sac để trống),
    # không phóng nhỏ trước khi nội suy, clip HDR (iPhone HLG/PQ) thì chuyển SDR bt709 đúng chuẩn chứ không để lệch màu.
    mau_sac = str(cfg.get("mau_sac") or "").strip()
    vf_sau = (f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,"
              + (f"{mau_sac}," if mau_sac else "") + "format=yuv420p")
    ns_vf = ("scale='if(gt(ih,1920),-2,iw)':'min(ih,1920)',mpdecimate=hi=64*4:lo=64*2:frac=0.33,"
             f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,")
    ds = os.path.join(tmp, "ds.txt")
    with open(ds, "w") as fds:
        for n_, s in enumerate(shots):
            s["v"] = f"{tmp}/v{n_}.mp4"
            vf = hdr.get(s["src"], "") + (ns_vf if s["ns"] else f"fps={FPS},") + vf_sau
            # cắt dư 0,3 giây đầu cho bộ nội suy có khung tham chiếu, rồi bỏ đi
            du = min(0.3, s["ss"]) if s["ns"] else 0.0
            ff("-ss", f"{s['ss'] - du:.3f}", "-t", f"{s['d'] + du:.3f}", "-i", s["src"], "-an",
               "-vf", (f"{vf},trim=start={du:.3f},setpts=PTS-STARTPTS" if du else vf), "-r", str(FPS),
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-video_track_timescale", str(FPS * 1000), s["v"])
            s["d"] = int(probe(s["v"], "stream=nb_frames", v=True) or round(s["d"] * FPS)) / FPS
            fds.write(f"file '{s['v']}'\n")
    t, start = 0.0, []
    for s in shots:
        start.append(t); t += s["d"]
    total = t
    noi = f"{tmp}/noi.mp4"
    ff("-f", "concat", "-safe", "0", "-i", ds, "-c", "copy", noi)  # cắt thẳng, giữ nguyên khung (không mã hóa lại)

    # khoảng thời gian của từng clip trên dòng thời gian
    cw = {}
    for n_, s in enumerate(shots):
        if s["clip"] is not None:
            a, _ = cw.get(s["clip"], (start[n_], 0))
            cw[s["clip"]] = (a, start[n_] + s["d"])
    t_chinh = min(a for a, _ in cw.values())  # lúc bắt đầu phần chính (sau mở đầu)

    # ---- 3. chữ theo mẫu ----
    khoi, su_kien = [], []  # su_kien: (sfx, giây, âm lượng)
    sk = cfg.get("sfx") or {}

    def sfx(ten, ts, k=None):
        v = sk.get(ten)
        if v:
            su_kien.append((v[0], ts, v[1]))

    if md["kieu"] == "nha_truoc":
        for n_, s in enumerate(shots):
            if s["clip"] is None and n_ % 2 == 0:
                sfx("nha_truoc", start[n_])
    lg = cfg.get("logo_chu")
    if lg:  # 'Daily Vlog' serif nghiêng gõ từng chữ, góc trên trái
        c_ = Chu([(lg["chu"], font(lg["font"], lg["co"]), 0)], lg["y"], "trai", lg["x"], "bong_nhe", lg["hieu_ung"],
                 t_chinh + 0.15, t_chinh + lg["dai"], lg.get("toc_do_go", 10))
        khoi.append(c_)
        v = sk.get("go_chu")
        if v and len(v) > 2:
            su_kien.append((v[0], t_chinh + 0.15, v[1]))
    if td_cfg and tieu_de:
        td = re.sub(r"^\s*POV\s*:\s*", "", tieu_de, flags=re.I) if (td_cfg.get("bo_tien_to_pov") or td_cfg.get("tien_to")) else tieu_de
        td = td_cfg.get("tien_to", "") + td
        dong = []
        if td_cfg.get("dong_tren"):
            dong.append((td_cfg["dong_tren"], font(td_cfg["font"], td_cfg["co"]), 0))
        dong.append((td, font(td_cfg["font"], td_cfg["co"]), 0))
        pd = td_cfg.get("phu_de")
        if pd and form.get(pd.get("lay_tu", "ghi_chu")):
            dong.append((str(form[pd["lay_tu"]]).strip(), font(pd["font"], pd["co"]), pd.get("gian_chu", 0)))
        if td_cfg["tren"] == "mo_dau":
            a, b = 0.0, t_chinh
        elif td_cfg["tren"] == "ca_video":
            a, b = 0.0, total
        else:
            a, b = t_chinh + 0.1, t_chinh + float(td_cfg.get("dai", 2.2))
        khoi.append(Chu(dong, td_cfg["y"], td_cfg.get("canh", "giua"), 0.5, td_cfg["kieu"], td_cfg["hieu_ung"], a, b,
                        td_cfg.get("toc_do_go", 20), 0.84))
        sfx("tieu_de", a)
        if td_cfg["hieu_ung"] == "go_chu":
            n_ky = khoi[-1].n
            for j in range(0, n_ky, 3):
                if a + j / td_cfg.get("toc_do_go", 20) < b:
                    sfx("go_chu", a + j / td_cfg.get("toc_do_go", 20))
    cc = cfg["chu_clip"]
    for ci, c in enumerate(clips):
        if not c["text"] or ci not in cw:
            continue
        a, b = cw[ci]
        if ci == 0:
            if td_cfg.get("tren") == "clip_dau" and tieu_de:
                a = t_chinh + float(td_cfg.get("dai", 2.2)) + 0.1
            if lg:
                a = max(a, t_chinh + 0.6)
        b = b - (0.1 if ci < len(clips) - 1 else 0.3)
        if b - a < 0.8:
            continue
        gio, con = tach_gio(c["text"]) if cc.get("gio_rieng_dong") else (None, c["text"])
        if gio and cc.get("gio_y"):  # mốc giờ ở vị trí riêng (mẫu C)
            khoi.append(Chu([(dinh_gio(gio, cc.get("gio_kieu")), font(cc["gio_font"], cc["gio_co"]), 0)], cc["gio_y"], "giua", 0.5,
                            cc["kieu"], cc["hieu_ung"], a + 0.05, b, cc.get("toc_do_go", 22)))
            dong = [(con, font(cc["font"], cc["co"]), 0)]
        else:
            dong = ([(dinh_gio(gio, cc.get("gio_kieu")), font(cc["gio_font"], cc["gio_co"]), 0)] if gio else []) + \
                   [(con, font(cc["font"], cc["co"]), 0)]
        khoi.append(Chu(dong, cc["y"], cc.get("canh", "giua"), 0.5, cc["kieu"], cc["hieu_ung"], a + 0.05, b, cc.get("toc_do_go", 22), 0.78))
        sfx("chu", a + 0.05)
        if cc["hieu_ung"] == "go_chu":  # chữ từng clip: 1 tiếng gõ nhẹ lúc bắt đầu (không gõ liên tục cho đỡ ồn)
            sfx("go_chu", a + 0.05)
    lop = os.path.join(tmp, "chu")
    lop_chu(khoi, total, lop)

    # ---- 4. âm thanh: giọng lọc ồn + nhạc xuyên suốt (hạ khi có giọng) + SFX ----
    a_in, a_lbl, fc = [], [], []
    base = 0  # âm thanh trộn riêng ra mix.wav rồi mới ghép với hình (tránh lệch mốc bắt đầu)

    def idx():
        return base + sum(x == "-i" for x in a_in)
    merged = []
    for n_, sh in enumerate(shots):  # giọng: mỗi đoạn lời giữ lại đặt đúng chỗ cảnh của nó (khớp hình), vào/ra mềm 15 ms
        c = clips[sh["clip"]] if sh["clip"] is not None else None
        if not c or not c.get("giong"):
            continue
        a0 = sh["ss"] - c["ss0"]
        i_ = idx(); a_in += ["-i", c["giong"]]
        ms = int(start[n_] * 1000)
        fc.append(f"[{i_}:a]atrim={a0:.3f}:{a0 + sh['d']:.3f},asetpts=N/SR/TB,afade=t=in:d=0.015,"
                  f"afade=t=out:st={max(0, sh['d'] - 0.03):.3f}:d=0.03,adelay={ms}|{ms}[g{n_}]")
        a_lbl.append(f"[g{n_}]")
        if merged and start[n_] - merged[-1][1] < 0.6:
            merged[-1] = (merged[-1][0], start[n_] + sh["d"])
        else:
            merged.append((start[n_], start[n_] + sh["d"]))
    nhac_arg = sys.argv[sys.argv.index("--nhac") + 1] if "--nhac" in sys.argv else ""
    if nhac_arg == "khong" or str(form.get("nhac_id", "")) == "khong":
        nhac, ten = None, "không nhạc"
    elif nhac_arg and os.path.exists(nhac_arg):
        nhac, ten = nhac_arg, form.get("nhac_ten") or os.path.basename(nhac_arg)
    else:
        nhac_txt = str(form.get("nhac", "")).lower()
        ten = next((v for k, v in NHAC_TU if k in nhac_txt), cfg["nhac_mac_dinh"])
        nhac = os.path.join(ROOT, "assets", "music", ten + ".mp3")
    if nhac:
        i_ = idx(); a_in += ["-stream_loop", "-1", "-i", nhac]
        R = 0.35
        duck = "*".join(f"(1-0.75*clip(min((t-{a - R:.2f})/{R}\\,({b + R:.2f}-t)/{R})\\,0\\,1))" for a, b in merged) or "1"
        fc.append(f"[{i_}:a]loudnorm=I=-20:TP=-2:LRA=11,aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total:.3f},asetpts=N/SR/TB,"
                  f"volume='{duck}':eval=frame,afade=t=in:d=0.4,afade=t=out:st={max(0, total - 1.5):.2f}:d=1.5[m]")
        a_lbl.append("[m]")
    for k, (ten_sfx, ts, vol) in enumerate(su_kien):
        f_sfx = os.path.join(SFX_DIR, ten_sfx + ".flac")
        if not os.path.exists(f_sfx) or ts >= total - 0.2:
            continue
        if any(a <= ts <= b for a, b in merged):
            vol *= 0.5
        i_ = idx(); a_in += ["-i", f_sfx]
        ms = int(ts * 1000)
        fc.append(f"[{i_}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol:.2f},adelay={ms}|{ms}[s{k}]")
        a_lbl.append(f"[s{k}]")
    # nền im lặng đủ dài làm mốc 0 → tiếng luôn bắt đầu từ 0 giây và dài đúng bằng hình
    fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{total:.3f}[nen]"); a_lbl.insert(0, "[nen]")
    fc.append(f"{''.join(a_lbl)}amix=inputs={len(a_lbl)}:duration=first:normalize=0,aresample=48000:async=1:first_pts=0,"
              f"apad=whole_dur={total:.3f},atrim=0:{total:.3f},asetpts=N/SR/TB,alimiter=limit=0.95[a]")
    mix = f"{tmp}/mix.wav"
    ff(*a_in, "-filter_complex", ";".join(fc), "-map", "[a]", "-t", f"{total:.3f}", "-c:a", "pcm_s16le", "-ar", "48000", mix)
    dmix = float(probe(mix, "format=duration") or 0)
    print(f"QC tiếng: dài {dmix:.2f}s / hình {total:.2f}s", file=sys.stderr)
    fv = f"[0:v][1:v]overlay=0:0:format=auto,fade=t=out:st={max(0, total - 0.4):.2f}:d=0.4,format=yuv420p[v]"
    ff("-i", noi, "-framerate", str(FPS), "-i", f"{lop}/%05d.png", "-i", mix, "-filter_complex", fv,
       "-map", "[v]", "-map", "2:a", "-t", f"{total:.3f}", "-r", str(FPS),
       "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
       "-color_trc", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "192k",
       "-ar", "48000", "-movflags", "+faststart", out)
    st_a = probe(out, "stream=codec_type,start_time,duration")
    print("QC luồng: " + st_a.replace("\n", " | "), file=sys.stderr)
    shutil.rmtree(lop, ignore_errors=True)

    # QC giật: khung trùng lặp (dấu hiệu ép fps) — phải ~0%
    qc = subprocess.run(["ffmpeg", "-hide_banner", "-i", out, "-vf", "mpdecimate=hi=64*4:lo=64*2:frac=0.33", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    con = int((re.findall(r"frame=\s*(\d+)", qc) or ["0"])[-1])
    tong = int(probe(out, "stream=nb_frames", v=True) or 0)
    trung = round(100 * (1 - con / tong), 1) if tong else 0
    print(f"QC giật: {tong - con}/{tong} khung trùng ({trung}%) ở {FPS} fps", file=sys.stderr)

    # QC màu (E15): độ sáng / độ bão hòa trung bình bản dựng so với clip gốc, lệch phải ≤ 3%
    def do_mau(f, them=""):
        r_ = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-an", "-vf", f"{them}fps=2,scale=270:-2,signalstats,"
                             "metadata=print:file=-", "-f", "null", "-"], capture_output=True, text=True).stdout
        y_ = [float(x) for x in re.findall(r"YAVG=([\d.]+)", r_)]
        s_ = [float(x) for x in re.findall(r"SATAVG=([\d.]+)", r_)]
        return (sum(y_) / len(y_) if y_ else 0, sum(s_) / len(s_) if s_ else 0, len(y_))
    goc = [do_mau(c["src"], hdr.get(c["src"], "")) for c in clips]
    n_ = sum(g[2] for g in goc) or 1
    y0 = sum(g[0] * g[2] for g in goc) / n_; s0 = sum(g[1] * g[2] for g in goc) / n_
    y1, s1, _ = do_mau(out)
    ly, ls_ = (abs(y1 - y0) / y0 * 100 if y0 else 0), (abs(s1 - s0) / s0 * 100 if s0 else 0)
    print(f"QC màu: sáng gốc {y0:.1f} → {y1:.1f} (lệch {ly:.1f}%), bão hòa gốc {s0:.1f} → {s1:.1f} (lệch {ls_:.1f}%)"
          + ("  ⚠ VƯỢT 3%" if (ly > 3 and abs(y1 - y0) > 2) or (ls_ > 3 and abs(s1 - s0) > 1) else "  OK"), file=sys.stderr)
    print(json.dumps({"out": out, "mau": mau, "ten_mau": cfg["ten"], "fps": FPS, "khung_trung_pt": trung, "duration": round(total, 2),
                      "nhac": ten, "so_canh": len(shots), "sfx": len(su_kien), "giu_tieng": sorted(giu)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
