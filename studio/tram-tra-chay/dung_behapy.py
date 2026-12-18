"""Dựng video (TR-K22: cảnh trám quay thật, màu tươi) kênh Trạm trà & chay Behapy (9:16, 1080x1920).

Mỗi cảnh: nền (clip sản phẩm MUSE, hoặc thẻ màu có emoji) + chữ to + danh sách + nguồn; phụ đề theo giọng.
Giọng: Gemini gemini-3.8-flash-tts, giọng Sulafat (TR-K16), đọc "Behapy" là "Bi ha pi".
Giọng đọc được lưu lại (giong.wav + giong.txt) để dựng lại không tốn thêm lượt Gemini.

python dung_behapy.py <kich-ban.json> <ra.mp4>
"""
import hashlib
import json
import math
import os
import random
import shutil
import subprocess
import sys

os.environ.setdefault("GEMINI_TTS_VOICE", "Sulafat")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tin-chay"))
import dung_tin as T  # noqa: E402  (dùng chung giọng Gemini, whisper, căn từ)
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

W, H, FPS = 1080, 1920, 30
ASSETS = os.path.join(HERE, "..", "assets")
SFX = os.path.join(ASSETS, "sfx")
MUSIC = os.path.join(ASSETS, "music")
LOGO = os.path.join(ASSETS, "behapy", "logo.png")
PHONE = "0338.066.889"
WEB = "www.behapymart.com"
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
GREEN = (30, 92, 52)
GREEN_D = (16, 58, 32)
CREAM = (250, 246, 236)
MINT = (214, 236, 214)
YELLOW = (255, 226, 92)
SAFE_X = 110
T.GEMINI_STYLE["behapy"] = ("Friendly young Vietnamese female host of a healthy vegetarian food channel. "
                            "Warm, natural, smiling, medium pace. Clear northern Vietnamese pronunciation.")
SFX_CUT = ["whoosh_soft.flac", "swipe.flac", "transition_soft.flac", "whoosh_air.flac", "swipe_2.flac", "whoosh_soft_2.flac"]
SFX_POP = ["pop_soft.flac", "blip.flac", "pop_soft_2.flac", "ui_tap.flac", "bubble.flac"]


def F(name, size):
    return T.font(name, size)


def emoji_img(ch, size):
    try:
        f = ImageFont.truetype(EMOJI_FONT, 109)
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
        bb = im.getbbox()
        if bb:
            im = im.crop(bb)
        return im.resize((size, int(size * im.height / max(im.width, 1))), Image.LANCZOS)
    except Exception as e:
        print("emoji lỗi:", e)
        return None


def wrap(d, text, f, maxw):
    out = []
    for para in text.split("\n"):
        out += T.wrap(d, para, f, maxw)
    return out


def card_bg(seed):
    rnd = random.Random(seed)
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    for y in range(H):  # kem trên → xanh bạc hà dưới
        k = y / H
        c = tuple(int(CREAM[i] * (1 - k) + MINT[i] * k) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    blobs = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blobs)
    for _ in range(5):
        r = rnd.randint(180, 380)
        x, y = rnd.randint(-100, W + 100), rnd.randint(200, H)
        bd.ellipse([x - r, y - r, x + r, y + r], fill=(120, 190, 120, rnd.randint(28, 55)))
    blobs = blobs.filter(ImageFilter.GaussianBlur(60))
    im.paste(blobs, (0, 0), blobs)
    return im


class Clip:
    """Đọc khung hình của một clip (lặp nếu ngắn), đã cắt khít 1080x1920."""

    def __init__(self, path, dur):
        vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},eq=saturation=1.18:brightness=0.03:contrast=1.04"
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-i", path, "-t", f"{dur + 0.5:.2f}",
                                   "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.last = None

    def frame(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3:
            self.last = Image.frombytes("RGB", (W, H), b)
        return self.last.copy() if self.last else Image.new("RGB", (W, H), CREAM)

    def close(self):
        try:
            self.p.kill()
        except Exception:
            pass


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def pill(d, xy, text, f, fill, color, pad=(26, 14), r=None):
    x, y = xy
    tw = d.textlength(text, font=f)
    bb = f.getbbox("Ag")
    h = bb[3] - bb[1] + pad[1] * 2
    d.rounded_rectangle([x, y, x + tw + pad[0] * 2, y + h], radius=r or h // 2, fill=fill)
    d.text((x + pad[0], y + h / 2), text, font=f, fill=color, anchor="lm")
    return tw + pad[0] * 2, h


def main():
    kb, out = sys.argv[1], sys.argv[2]
    spec = json.load(open(kb, encoding="utf-8"))
    base = os.path.dirname(kb)
    work = os.path.join(base, spec["ten"])
    os.makedirs(work, exist_ok=True)
    scenes = spec["canh"]
    text = " ".join(s["loi"].strip() for s in scenes)
    toks = text.split()
    dic = spec.get("phat_am", {})
    spoken, origin = T.spoken_form(text, dic)
    spoken_text = " ".join(spoken)

    # 1. giọng (dùng lại bản đã đọc nếu lời không đổi)
    wav, txt = os.path.join(work, "giong.wav"), os.path.join(work, "giong.txt")
    if not (os.path.exists(wav) and os.path.exists(txt) and open(txt, encoding="utf-8").read() == spoken_text):
        if not T.gemini_tts(spoken_text, "behapy", wav):
            sys.exit("Không lấy được giọng Gemini (hết lượt hoặc thiếu GEMINI_API_KEY)")
        open(txt, "w", encoding="utf-8").write(spoken_text)
    tempo = float(spec.get("toc_do", 1.0))
    voice = "/tmp/behapy-voice.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-af", f"atempo={tempo}", "-ar", "48000", "-ac", "2", voice], check=True)
    vdur = T.duration(voice)

    # 2. thời gian từng chữ
    words = []
    try:
        from faster_whisper import WhisperModel  # noqa: F401
        T._WHISPER = None
        raw = T.whisper_words(voice, spoken_text)
        words = T.merge_back(toks, spoken, origin, [(a, b, w) for a, b, w in raw]) if raw else []
    except Exception as e:
        print("căn chữ lỗi:", e)
    if len(words) != len(toks):
        print("không căn được chữ, chia đều theo độ dài")
        words = T.fake_words(text, vdur)

    # mốc cảnh
    starts, i = [], 0
    for s in scenes:
        starts.append(words[i][0] if i < len(words) else vdur)
        i += len(s["loi"].split())
    starts[0] = 0.0
    END = float(spec.get("cuoi", 2.0))
    total = vdur + END
    bounds = [(starts[k], starts[k + 1] if k + 1 < len(starts) else total) for k in range(len(scenes))]
    print("cảnh:", [(round(a, 2), round(b, 2)) for a, b in bounds], "tổng", round(total, 2))

    # cảnh ẩn ("an": true): cắt khỏi giọng đã thu, không tốn thêm lượt Gemini (TR-K26 bỏ giá)
    tok_rng, i = [], 0
    for s_ in scenes:
        n_ = len(s_["loi"].split()); tok_rng.append((i, i + n_)); i += n_
    if any(s_.get("an") for s_ in scenes):
        keep = [k for k in range(len(scenes)) if not scenes[k].get("an")]
        segs_a, new_words, new_scenes, new_toks, cur = [], [], [], [], 0.0
        for k in keep:
            a0 = bounds[k][0]
            a1 = bounds[k][1] if k + 1 < len(scenes) else vdur
            if k + 1 < len(scenes):
                a1 = bounds[k + 1][0]
            a1 = min(a1, vdur)
            segs_a.append((a0, a1))
            i0, i1 = tok_rng[k]
            for (x0, x1, w_) in words[i0:i1]:
                new_words.append((x0 - a0 + cur, x1 - a0 + cur, w_))
            new_toks += toks[i0:i1]
            new_scenes.append(scenes[k])
            cur += a1 - a0
        fc_ = "".join(f"[0:a]atrim={a0:.3f}:{a1:.3f},asetpts=PTS-STARTPTS[c{j}];" for j, (a0, a1) in enumerate(segs_a))
        fc_ += "".join(f"[c{j}]" for j in range(len(segs_a))) + f"concat=n={len(segs_a)}:v=0:a=1[o]"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-filter_complex", fc_, "-map", "[o]", "/tmp/behapy-voice2.wav"], check=True)
        voice = "/tmp/behapy-voice2.wav"
        vdur = T.duration(voice)
        scenes, words, toks = new_scenes, new_words, new_toks
        starts, i = [], 0
        for s_ in scenes:
            starts.append(words[i][0] if i < len(words) else vdur)
            i += len(s_["loi"].split())
        starts[0] = 0.0
        total = vdur + END
        bounds = [(starts[k], starts[k + 1] if k + 1 < len(starts) else total) for k in range(len(scenes))]
        print("sau khi cắt cảnh ẩn:", [(round(a, 2), round(b, 2)) for a, b in bounds], "tổng", round(total, 2))

    # thời điểm giọng đọc tới một từ (chữ minh họa / đổi nền hiện đúng lúc, TR-K26)
    def khop_t(k, key):
        i0 = sum(len(x["loi"].split()) for x in scenes[:k])
        n_ = len(scenes[k]["loi"].split())
        kt = [T._norm(x) for x in key.split()]
        for j in range(i0, i0 + n_ - len(kt) + 1):
            if all(T._norm(words[j + m][2]).startswith(kt[m]) for m in range(len(kt))):
                return max(bounds[k][0], words[j][0] - 0.08)
        print(f"::warning::không thấy '{key}' trong cảnh {k}")
        return None

    # nền: mỗi cảnh 1 cảnh chính, có thể đổi nền theo từ ("nen": [{"khop","kho"}]) hoặc theo mục danh sách có "kho"
    bgs = []
    for k, s_ in enumerate(scenes):
        a, b = bounds[k]
        c = s_.get("clip")
        p0 = os.path.join(base, c) if c and os.path.exists(os.path.join(base, c)) else (os.path.join(base, s_["kho"]) if s_.get("kho") else None)
        pts = [(a, p0)]
        for e in s_.get("nen", []) + [it for it in s_.get("ds", []) if it.get("kho")]:
            tt = khop_t(k, e["khop"]) if e.get("khop") else None
            if tt is not None:
                pts.append((tt, os.path.join(base, e["kho"])))
        pts.sort(key=lambda x: x[0])
        for j, (tt, pp) in enumerate(pts):
            t1 = pts[j + 1][0] if j + 1 < len(pts) else b
            if t1 - tt > 0.05:
                bgs.append([tt, t1, pp, k, None])
    for it_k, s_ in enumerate(scenes):
        for it in s_.get("ds", []) + s_.get("tron", []):  # "tron": ô tròn thành phần bật lên khi đọc tới (TR-K29)
            if it.get("khop"):
                tt = khop_t(it_k, it["khop"])
                if tt is not None:
                    it["t"] = tt - bounds[it_k][0]

    # phụ đề: cụm chữ, không vắt qua 2 cảnh
    subs = []
    i = 0
    for k, s in enumerate(scenes):
        n = len(s["loi"].split())
        subs += T.chunk_words(words[i:i + n], max_chars=26, max_words=6)
        i += n

    # 3. nền: clip mở khi tới đoạn, thẻ màu nếu thiếu
    cards, emo = {}, {}
    for bg in bgs:
        if not (bg[2] and os.path.exists(bg[2])):
            cards[bg[3]] = card_bg(bg[3] * 7 + 3)

    # Xuất dữ liệu cho Remotion (TR-K28): --props <file.json> <thu-muc-public>
    if "--props" in sys.argv:
        pj, pub = sys.argv[sys.argv.index("--props") + 1], sys.argv[sys.argv.index("--props") + 2]
        os.makedirs(pub, exist_ok=True)
        def pub_copy(src, name):
            dst = os.path.join(pub, name)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
            return name
        ten = spec["ten"]
        vo = pub_copy(voice, f"{ten}/giong.wav")
        bgl = []
        for j, (t0, t1, pp, k, _) in enumerate(bgs):
            if pp and os.path.exists(pp):
                nm = pub_copy(pp, f"{ten}/nen{j}.mp4")
                bgl.append({"t0": t0, "t1": t1, "src": nm, "dur": T.duration(pp), "k": k})
        sc = []
        for k, s_ in enumerate(scenes):
            tr = []
            for j, it in enumerate(s_.get("tron", [])):
                src_ = os.path.join(base, it["kho"]) if it.get("kho") else None
                if src_ and os.path.exists(src_):
                    ext = os.path.splitext(src_)[1].lower()
                    tr.append({"chu": it["chu"], "t": it.get("t", 0), "src": pub_copy(src_, f"{ten}/tron{k}-{j}{ext}"),
                               "anh": ext in (".jpg", ".jpeg", ".png", ".webp")})
            sc.append({"a": bounds[k][0], "b": bounds[k][1], "chu": s_.get("chu", ""), "so": s_.get("so"),
                       "nguon": s_.get("nguon"), "ds": [{"chu": it["chu"], "t": it.get("t", 0)} for it in s_.get("ds", [])],
                       "tron": tr})
        sb = []
        for (a0, a1, tx) in subs:
            ws = [{"t0": w0, "t1": w1, "w": ww} for (w0, w1, ww) in words if w0 >= a0 - 0.02 and w1 <= a1 + 0.02]
            sb.append({"t0": a0, "t1": a1, "words": ws or [{"t0": a0, "t1": a1, "w": tx}]})
        fx = []
        for k in range(1, len(scenes)):
            f_ = SFX_CUT[(k - 1) % len(SFX_CUT)]
            if os.path.exists(os.path.join(SFX, f_)):  # kho âm thanh mã hóa: thiếu AM_THANH_KEY thì bỏ sfx
                fx.append({"t": max(0, bounds[k][0] - 0.15), "src": pub_copy(os.path.join(SFX, f_), f"sfx/{f_}"), "v": 0.35})
        mus = spec.get("nhac", "acoustic_warm.mp3")
        mus_src = pub_copy(os.path.join(MUSIC, mus), f"music/{mus}") if os.path.exists(os.path.join(MUSIC, mus)) else None
        props = {"ten": ten, "total": total, "vdur": vdur, "voice": vo, "music": mus_src,
                 "musicVol": float(spec.get("nhac_vol", 0.22)), "bgs": bgl, "scenes": sc, "subs": sb, "sfx": fx,
                 "logo": pub_copy(LOGO, "behapy/logo.png"), "phone": PHONE, "web": WEB}
        for fn in ("BeVietnamPro-ExtraBold.ttf", "BeVietnamPro-Bold.ttf", "BeVietnamPro-Medium.ttf"):
            pub_copy(os.path.join(ASSETS, "fonts", fn), f"fonts/{fn}")
        json.dump(props, open(pj, "w"), ensure_ascii=False, indent=1)
        print("Đã xuất props Remotion:", pj)
        return

    f_head = F("ExtraBold", 92)
    f_head_s = F("ExtraBold", 74)
    f_item = F("ExtraBold", 62)
    f_sub = F("ExtraBold", 58)
    f_src = F("Medium", 30)
    f_brand = F("ExtraBold", 38)
    f_big = F("ExtraBold", 150)
    f_cta = F("ExtraBold", 84)
    f_cta_s = F("Bold", 44)

    logo = Image.open(LOGO).convert("RGBA")
    logo_s = logo.resize((250, int(250 * logo.height / logo.width)), Image.LANCZOS)
    a = Image.new("L", (logo_s.width + 40, logo_s.height + 40), 0)
    a.paste(logo_s.getchannel("A"), (20, 20))
    a = a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(8)).point(lambda v: min(255, int(v * 1.3)))
    logo_glow = Image.new("RGBA", a.size, (255, 255, 255, 0))
    logo_glow.putalpha(a)
    logo_b = logo.resize((560, int(560 * logo.height / logo.width)), Image.LANCZOS)
    f_tick = F("ExtraBold", 40)
    unit = f"   Gọi/Zalo {PHONE}   •   {WEB}   •"
    tw0 = int(ImageDraw.Draw(Image.new("RGBA", (10, 10))).textlength(unit, font=f_tick))
    tick_w = tw0
    tick_img = Image.new("RGBA", (tick_w, 70), (0, 0, 0, 0))
    ImageDraw.Draw(tick_img).text((0, 35), unit, font=f_tick, fill=(255, 255, 255, 255), anchor="lm")
    n_rep = W // tick_w + 3
    tick_strip = Image.new("RGBA", (tick_w * n_rep, 70), (0, 0, 0, 0))
    for r in range(n_rep):
        tick_strip.alpha_composite(tick_img, (r * tick_w, 0))
    TICK_Y = 1470

    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                            "-pix_fmt", "yuv420p", "/tmp/behapy-video.mp4"], stdin=subprocess.PIPE)
    nf = int(math.ceil(total * FPS))
    for fi in range(nf):
        t = fi / FPS
        k = max(j for j in range(len(scenes)) if bounds[j][0] <= t + 1e-6)
        s = scenes[k]
        a, b = bounds[k]
        lt = t - a
        bg_ = next((x for x in bgs if x[0] <= t + 1e-6 < x[1]), bgs[-1])
        is_clip = bool(bg_[2] and os.path.exists(bg_[2]))
        if is_clip:
            if bg_[4] is None:
                for x in bgs:
                    if x is not bg_ and x[4] is not None:
                        x[4].close(); x[4] = None
                bg_[4] = Clip(bg_[2], bg_[1] - bg_[0])
            im = bg_[4].frame()
        else:
            z = 1.0 + 0.04 * (lt / max(b - a, 0.1))
            bg = cards.get(k) or card_bg(3)
            cw, ch = int(W / z), int(H / z)
            im = bg.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H))
        im = im.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        if is_clip:  # làm tối nhẹ phần trên và dưới cho chữ dễ đọc
            for y in range(0, 700):
                d.line([(0, y), (W, y)], fill=(0, 0, 0, int(120 * (1 - y / 700))))
            for y in range(1150, H):
                d.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * (y - 1150) / (H - 1150))))

        # logo góc trên (TR-K23)
        ov.alpha_composite(logo_s, (SAFE_X, 150))

        # emoji lớn (thẻ màu)
        if False:
            e = emo[k]
            bob = int(14 * math.sin(t * 2.2))
            sc = 0.6 + 0.4 * ease(lt / 0.35)
            ew = int(e.width * sc)
            eh = int(e.height * sc)
            ov.alpha_composite(e.resize((max(ew, 1), max(eh, 1))), ((W - ew) // 2, 1010 - eh // 2 + bob))

        # chữ to
        head = s.get("chu", "") if t < vdur else ""
        if head:
            fh = f_head if max(len(x) for x in head.split("\n")) <= 14 else f_head_s
            lines = wrap(d, head, fh, W - 2 * SAFE_X)
            y = 300
            sc = ease(lt / 0.3)
            for ln in lines:
                col = (255, 255, 255, int(255 * sc)) if is_clip else GREEN_D + (int(255 * sc),)
                x = W // 2
                if is_clip:
                    d.text((x + 4, y + 4 + (1 - sc) * 40), ln, font=fh, fill=(0, 0, 0, int(160 * sc)), anchor="mt")
                d.text((x, y + (1 - sc) * 40), ln, font=fh, fill=col, anchor="mt")
                y += fh.size + 14
            if s.get("so"):  # con số lớn
                sc2 = ease((lt - 0.3) / 0.35)
                if sc2 > 0:
                    d.text((W // 2, y + 40), s["so"], font=f_big, fill=(GREEN if not is_clip else (255, 255, 255)) + (int(255 * sc2),), anchor="mt")

        # danh sách: hiện đúng lúc giọng đọc tới (TR-K26), kiểu thẻ chữ gọn, không emoji
        ds = s.get("ds", [])
        if ds:
            span = max((b - a) - 0.6, 0.5)
            y = 560
            for j, it in enumerate(ds):
                appear = it.get("t", j * span / max(len(ds), 1) * 0.8)
                al = ease((lt - appear) / 0.22)
                if al <= 0:
                    continue
                label = it["chu"]
                tw = d.textlength(label, font=f_item) + 96
                x0 = SAFE_X + (1 - al) * -40
                d.rounded_rectangle([x0, y, x0 + tw, y + 112], radius=18, fill=(255, 255, 255, int(240 * al)))
                d.rounded_rectangle([x0, y, x0 + 16, y + 112], radius=8, fill=GREEN + (int(255 * al),))
                d.text((x0 + 52, y + 56), label, font=f_item, fill=GREEN_D + (int(255 * al),), anchor="lm")
                y += 132

        # nguồn
        if s.get("nguon"):
            pill(d, (SAFE_X, 1240), s["nguon"], f_src, (0, 0, 0, 150), (255, 255, 255, 240), pad=(20, 10))

        # phụ đề
        if t < vdur + 0.15:
            cur = [c for c in subs if c[0] - 0.05 <= t <= c[1] + 0.12]
            if cur:
                line = cur[-1][2]
                ls = wrap(d, line, f_sub, W - 2 * SAFE_X - 80)
                y = 1310
                for ln in ls:
                    d.text((W // 2, y), ln, font=f_sub, fill=(255, 255, 255, 255), anchor="mt",
                           stroke_width=5, stroke_fill=(10, 40, 20, 255))
                    y += 74

        # end card
        if t >= vdur:
            al = ease((t - vdur) / 0.3)
            d.rounded_rectangle([90, 470, W - 90, 1290], radius=48, fill=CREAM + (int(235 * al),))  # TR-K27: cảnh sản phẩm vẫn chạy phía sau
            lb = logo_b.copy()
            lb.putalpha(lb.getchannel("A").point(lambda v: int(v * al)))
            ov.alpha_composite(lb, ((W - lb.width) // 2, 520))
            y0 = 520 + lb.height + 70
            d.text((W // 2, y0), spec.get("cta_chu", "Gọi / Zalo"), font=f_cta_s, fill=GREEN + (int(255 * al),), anchor="mm")
            d.rounded_rectangle([140, y0 + 50, W - 140, y0 + 170], radius=60, fill=GREEN + (int(255 * al),))
            d.text((W // 2, y0 + 110), PHONE, font=f_cta, fill=(255, 255, 255, int(255 * al)), anchor="mm")
            d.text((W // 2, y0 + 240), WEB, font=F("ExtraBold", 52), fill=GREEN_D + (int(255 * al),), anchor="mm")

        im.alpha_composite(ov)
        enc.stdin.write(im.convert("RGB").tobytes())
    enc.stdin.close()
    enc.wait()
    for x in bgs:
        if x[4] is not None:
            x[4].close()

    # 4. âm thanh: giọng + nhạc nền (≥ 22%) + SFX chuyển cảnh không lặp liền
    inputs = ["-i", voice, "-stream_loop", "-1", "-i", os.path.join(MUSIC, spec.get("nhac", "acoustic_warm.mp3"))]
    fx, n = [], 3
    sfx_events = []
    # TR-K25 (anh chốt 10/12): SFX chỉ dùng ở chuyển cảnh, mỗi lần một tiếng khác nhau
    for k in range(1, len(scenes)):
        sfx_events.append((bounds[k][0] - 0.15, SFX_CUT[(k - 1) % len(SFX_CUT)], 0.35))
    for k, s in enumerate(scenes):
        pass  # TR-K25: SFX chỉ ở chuyển cảnh, không nhấn từng mục
    sfx_events.append((vdur, "chime_soft.flac", 0.4))
    for (at, f, vol) in sfx_events:
        p = os.path.join(SFX, f)
        if not os.path.exists(p):
            continue
        inputs += ["-i", p]
        ms = max(0, int(at * 1000))
        fx.append(f"[{n}:a]volume={vol},adelay={ms}|{ms},aformat=channel_layouts=stereo[s{n}]")
        n += 1
    mv = float(spec.get("nhac_vol", 0.22))
    fc = [f"[2:a]volume={mv},afade=t=in:d=0.6,afade=t=out:st={total - 1.2:.2f}:d=1.2,atrim=0:{total:.2f}[m]",
          "[1:a]apad[v]"] + fx
    mix = "[v][m]" + "".join(f"[s{j}]" for j in range(3, n))
    fc.append(f"{mix}amix=inputs={n - 1}:duration=first:normalize=0,atrim=0:{total:.2f},alimiter=limit=0.95[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/behapy-video.mp4", *inputs, "-filter_complex", ";".join(fc),
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}",
                    "-movflags", "+faststart", out], check=True)
    print("Xong:", out, round(T.duration(out), 2), "giây")
    json.dump({"canh": bounds, "tong": total, "phu_de": subs}, open(os.path.join(work, "moc.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
