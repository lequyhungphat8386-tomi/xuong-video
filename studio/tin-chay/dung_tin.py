"""Máy dựng video kênh Tin Chay (mẫu cố định theo tab "Mẫu video" của Sheet Tin chay).

Bố cục 1080x1920 (9:16):
  - 3/4 trên: ảnh bài báo, phóng to chậm; góc trên trái ghi nguồn + ngày, dưới là nhãn chuyên mục;
    góc trên phải logo Tin Chay trên nền trắng.
  - 1/4 dưới: dải xanh lá đậm, logo tab bên trái, phụ đề chữ hoa trắng theo giọng đọc.
  - Cảnh 1 (3 giây đầu): tiêu đề tin cỡ lớn. Cảnh 2: thẻ bài báo gốc (báo, ngày, tiêu đề).
  - Cảnh cuối: logo + "Theo dõi Tin Chay" + nguồn.
Giọng: Gemini "Leda" (QC G3), whisper căn phụ đề theo từng từ; Edge TTS chỉ dùng khi dựng thử không có khóa Gemini.
Nhạc: studio/assets/music, giải mã từ ma-hoa/am-thanh.tar.gz.enc trên GitHub Actions.
Chuyển cảnh: "chuyen" ở từng câu của kịch bản (xem THU-VIEN.md); mặc định trong phong-cach.json.

python dung_tin.py <kich-ban.json> <ra.mp4> [--voice edge:vi-VN-HoaiMyNeural] [--no-tts]
"""
import argparse
import asyncio
import io
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "chung"))
import giong_chu as G  # noqa: E402  (giọng, whisper, phụ đề dùng chung mọi kênh)
from giong_chu import (  # noqa: E402,F401  (giữ tên cũ: máy dựng khác vẫn gọi dung_tin.xxx)
    _find_audio, _norm, align_words, balance, chunk_words, duration, fake_words, merge_back,
    spoken_form, tts_one, upper_vi, whisper_words, wrap)

# Phong cách kênh (màu, chữ, giọng, nhạc, bố cục) là DỮ LIỆU ở studio/kenh/tin-chay/phong-cach.json,
# tách khỏi code. Đặt PHONG_CACH=<đường dẫn> để dựng thử phong cách khác mà không sửa code.
PHONG_CACH_PATH = os.environ.get("PHONG_CACH") or os.path.join(HERE, "..", "kenh", "tin-chay", "phong-cach.json")
PC = json.load(open(PHONG_CACH_PATH, encoding="utf-8"))
_GIONG = PC["giong"]

W, H = PC["khung"]["rong"], PC["khung"]["cao"]
FPS = PC["khung"]["fps"]
BAND_Y = PC["bo_cuc"]["dai_xanh_y"]  # dải xanh chiếm đúng 1/4 dưới
FADE = PC["bo_cuc"]["chuyen_mo"]  # đoạn chuyển mờ từ ảnh sang dải xanh
# Vùng an toàn Reels/TikTok: app phóng video cho đầy màn hình điện thoại nên mất ~100px mỗi mép trái/phải;
# trên cùng ~250px là thanh trạng thái + nút; cột nút like/bình luận bên phải (x > 900) từ y ~1100 xuống.
SAFE_X = PC["bo_cuc"]["le_trai_phai"]
SAFE_TOP = PC["bo_cuc"]["le_tren"]  # anh duyệt 07/12: cụm nguồn + logo nhỏ, sát mép trên (vẫn dưới thanh tiêu đề Reels)
SAFE_RIGHT_BTN = PC["bo_cuc"]["cot_nut_phai"]
ASSETS = os.path.join(HERE, "..", "assets")
FONT_DIR = os.path.join(ASSETS, "fonts")
LOGO_PATH = os.path.join(ASSETS, "tin-chay", "logo.png")
LOGO_DRIVE_ID = "1corjw3m8mBc8DySCtticNwgUwInX4Rvx"
LOGO_WHITE_PATH = os.path.join(ASSETS, "tin-chay", "logo-trang.png")  # logo đã tách nền, chữ trắng
BAND_PATH = os.path.join(ASSETS, "tin-chay", "chan-video.png")
BAND_DRIVE_ID = "1l3FCrzgLV9BeLAKUquMg7gihy2DQiKfr"  # ảnh nền chân video anh Phát chọn
# giọng theo kiểu video: tin đọc nhanh, dứt khoát; kể chuyện chậm, trầm nhẹ
GIONG = _GIONG["edge_theo_kieu"]
# tăng tốc giọng Gemini sau khi đọc (atempo giữ nguyên cao độ)
TOC_DO_CHUAN = _GIONG["toc_do_chuan_tu_moi_giay"]  # từ/giây trên phần lời đọc, MỌI kiểu video cùng 1 mức (anh chốt 07/12: Đan Mạch 4,2 vẫn hơi nhanh; Hoàng Hên/Phước Tường ≈ 3,9–4,0 là chuẩn)
TEMPO = _GIONG["tempo_theo_kieu"]  # anh chốt 07/12: giữ tốc độ như video 12:00 và 19:00 ngày 07/12 (QC G1)

GREEN_DARK = tuple(PC["mau"]["xanh_dam"])
GREEN = tuple(PC["mau"]["xanh"])
GREEN_LIGHT = tuple(PC["mau"]["xanh_nhat"])
TAG_COLORS = {k: tuple(v) for k, v in PC["mau"]["nhan_theo_kieu"].items()}
MUSIC = PC["am_thanh"]["nhac_theo_kieu"]
MUSIC_VOL = PC["am_thanh"]["am_luong_nhac"]
LUFS = PC["am_thanh"]["lufs"]
CHU = PC["chu"]
# chuyển cảnh: mặc định "cat" (cắt thẳng, như bản anh đã duyệt); từng câu đổi bằng "chuyen" trong kịch bản
CHUYEN = PC.get("chuyen_canh", {"mac_dinh": "cat", "giay": 0.4})


def font(name, size):
    if name == "oswald":
        f = ImageFont.truetype(os.path.join(FONT_DIR, "Oswald-VF.ttf"), size)
        try:
            f.set_variation_by_name("Bold")
        except Exception:
            pass
        return f
    return ImageFont.truetype(os.path.join(FONT_DIR, f"BeVietnamPro-{name}.ttf"), size)



_PD = PC.get("phu_de", {})
_DO_DO = ImageDraw.Draw(Image.new("RGB", (8, 8)))
_F_PD = None


def _vua_khung_phu_de(text):
    """Đoạn phụ đề vừa dải xanh: tối đa 2 dòng, chữ hoa như lúc vẽ (Renderer.subtitle)."""
    global _F_PD
    if _F_PD is None:
        _F_PD = font(*CHU["tieu_de_dai_xanh"])
    return len(wrap(_DO_DO, upper_vi(text), _F_PD, SAFE_RIGHT_BTN - SAFE_X)) <= _PD.get("toi_da_dong", 2)


def chia_phu_de(words):
    """Phụ đề Tin Chay theo cụm nghĩa liền mạch (QC P5), không để 1 từ lẻ trôi sang đoạn sau."""
    return G.chunk_cum_nghia(words, vua=_vua_khung_phu_de, max_words=_PD.get("toi_da_tu", 10),
                             min_words=_PD.get("toi_thieu_tu", 3))

# ---------- tài nguyên ----------

def drive_image(path, file_id):
    if os.path.exists(path):
        return Image.open(path).convert("RGBA")
    url = f"https://drive.usercontent.google.com/download?id={file_id}&export=download"
    try:
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
        im = Image.open(io.BytesIO(data)).convert("RGBA")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        im.save(path)
        return im
    except Exception as e:
        print(f"::warning::không tải được ảnh Drive {file_id} (cần chia sẻ 'Bất kỳ ai có đường liên kết'):", e)
        return None


def ensure_logo():
    if os.path.exists(LOGO_PATH):
        return Image.open(LOGO_PATH).convert("RGBA")
    os.makedirs(os.path.dirname(LOGO_PATH), exist_ok=True)
    url = f"https://drive.usercontent.google.com/download?id={LOGO_DRIVE_ID}&export=download"
    try:
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
        im = Image.open(io.BytesIO(data)).convert("RGBA")
        bbox = im.getchannel("A").getbbox()
        if bbox:
            im = im.crop(bbox)
        im.save(LOGO_PATH)
        return im
    except Exception as e:  # không tải được: dùng chữ thay logo
        print("::warning::không tải được logo:", e)
        im = Image.new("RGBA", (600, 160), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text((300, 80), "TIN CHAY", font=font("ExtraBold", 110), fill=(27, 58, 31, 255), anchor="mm")
        return im


def load_image(src, base_dir):
    if re.match(r"https?://", src):
        req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0", "Referer": src})
        data = urllib.request.urlopen(req, timeout=40).read()
        return Image.open(io.BytesIO(data)).convert("RGB")
    return Image.open(os.path.join(base_dir, src)).convert("RGB")


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im2 = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    x, y = (im2.width - w) // 2, (im2.height - h) // 2
    return im2.crop((x, y, x + w, y + h))


def logo_pill(logo, height):
    pad_x, pad_y = int(height * 0.35), int(height * 0.16)
    lh = height - 2 * pad_y
    lw = int(logo.width * lh / logo.height)
    pill = Image.new("RGBA", (lw + 2 * pad_x, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(pill)
    d.rounded_rectangle((0, 0, pill.width - 1, height - 1), radius=height // 2, fill=(255, 255, 255, 245))
    pill.alpha_composite(logo.resize((lw, lh), Image.LANCZOS), (pad_x, pad_y))
    return pill


# ---------- giọng đọc ----------

GEMINI_MODEL = G.GEMINI_MODEL
GEMINI_VOICE = os.environ.get("GEMINI_TTS_VOICE", _GIONG.get("gemini_giong", "Leda"))  # Leda: nữ, trẻ trung
GEMINI_STYLE = dict(_GIONG["gemini_mo_ta_theo_kieu"])


def gemini_tts(text, kieu, out_wav):
    """Giọng Gemini theo kiểu video (mô tả giọng ở phong-cach.json). Code gọi API nằm ở studio/chung/giong_chu.py."""
    return G.gemini_tts(text, GEMINI_STYLE.get(kieu, GEMINI_STYLE["tin-nong"]), out_wav, voice=GEMINI_VOICE, model=GEMINI_MODEL)


_WHISPER = None


# ---------- vẽ khung ----------

class Painter:
    def __init__(self, spec, imgs, logo):
        self.spec = spec
        self.imgs = imgs
        self.logo = logo
        self.kieu = spec.get("kieu", "tin-nong")
        self.tag_color = TAG_COLORS.get(self.kieu, TAG_COLORS["tin-nong"])
        self.f_src = font(*CHU["nguon"])
        self.f_cap = font(*CHU["chu_thich_anh"])
        self.f_tag = font(*CHU["nhan"])
        self.f_tag_sm = font(*CHU["nhan_nho"])
        self.f_sub = font(*CHU["phu_de"])
        self.f_head = font(*CHU["tieu_de_mo_dau"])
        self.f_card_pub = font(*CHU["the_bao_ten"])
        self.f_card_date = font(*CHU["the_bao_ngay"])
        self.f_card_title = font(*CHU["the_bao_tieu_de"])
        self.f_outro = font(*CHU["ket_thuc"])
        self.f_outro_s = font(*CHU["ket_thuc_nho"])
        self.f_date = font(*CHU["ngay"])
        self.f_band_head = font(*CHU["tieu_de_dai_xanh"])
        self.logo_w = Image.open(LOGO_WHITE_PATH).convert("RGBA") if os.path.exists(LOGO_WHITE_PATH) else None
        self.blur_cache = {}
        self.photo_cache = {}
        self.static = self._static_overlay()

    def blurred(self, idx):
        if idx not in self.blur_cache:
            im = cover(self.imgs[idx], W // 4, H // 4).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
            dark = Image.new("RGB", (W, H), (0, 0, 0))
            self.blur_cache[idx] = Image.blend(im, dark, 0.55).convert("RGBA")
        return self.blur_cache[idx]

    def photo(self, idx):
        if idx not in self.photo_cache:
            # ảnh to hơn khung 12% để phóng/trượt chậm
            self.photo_cache[idx] = cover(self.imgs[idx], int(W * 1.12), int((BAND_Y + 40) * 1.12))
        return self.photo_cache[idx]

    def _band_gradient(self, d):
        for y in range(BAND_Y, H):
            k = (y - BAND_Y) / (H - BAND_Y)
            c = tuple(int(GREEN[i] * (1 - k) + GREEN_DARK[i] * k) for i in range(3))
            d.line([(0, y), (W, y)], fill=c + (255,))
        # vân sóng mờ trong dải xanh
        for r in range(260, 1400, 70):
            d.ellipse((W // 2 - r, H + 200 - r, W // 2 + r, H + 200 + r), outline=(255, 255, 255, 14), width=2)
        d.rectangle((0, BAND_Y, W, BAND_Y + 5), fill=GREEN_LIGHT + (255,))

    def _static_overlay(self):
        o = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(o)
        # bóng tối phía trên để chữ nguồn dễ đọc
        for y in range(0, 300):
            a = int(150 * (1 - y / 300) ** 1.6)
            d.line([(0, y), (W, y)], fill=(0, 0, 0, a))
        band = drive_image(BAND_PATH, BAND_DRIVE_ID)
        if band is not None:  # ảnh nền chân video của anh, mờ dần lên ảnh phía trên (kiểu theanh28)
            top = BAND_Y - FADE
            bimg = cover(band.convert("RGB"), W, H - top).convert("RGBA")
            mask = Image.new("L", (1, H - top))
            for y in range(H - top):
                k = min(1.0, y / (FADE + 60))
                k = k * k * (3 - 2 * k)
                mask.putpixel((0, y), int(255 * k))
            bimg.putalpha(mask.resize((W, H - top)))
            o.alpha_composite(bimg, (0, top))
        else:
            self._band_gradient(d)
        # nguồn + ngày (góc trên trái)
        src = self.spec["nguon"]
        line = f"Nguồn: {src['bao']} · {src['ngay']}"
        tw = d.textlength(line, font=self.f_src)
        sx, ty0 = SAFE_X, SAFE_TOP
        d.rounded_rectangle((sx, ty0, sx + tw + 28, ty0 + 40), radius=10, fill=(0, 0, 0, 120))
        d.text((sx + 14, ty0 + 20), line, font=self.f_src, fill=(255, 255, 255, 235), anchor="lm")
        # nhãn chuyên mục
        tag = upper_vi(self.spec.get("nhan", "Tin ngành chay"))
        tw = d.textlength(tag, font=self.f_tag_sm)
        y1 = ty0 + 50
        d.rounded_rectangle((sx, y1, sx + tw + 58, y1 + 42), radius=21, fill=self.tag_color + (255,))
        d.ellipse((sx + 14, y1 + 13, sx + 30, y1 + 29), fill=(255, 255, 255, 255))
        d.text((sx + 40, y1 + 21), tag, font=self.f_tag_sm, fill=(255, 255, 255, 255), anchor="lm")
        # logo góc trên phải: logo đã tách nền, chữ trắng, bóng mờ nhẹ cho dễ đọc
        if self.logo_w is not None:
            lh = 58
            lg = self.logo_w.resize((int(self.logo_w.width * lh / self.logo_w.height), lh), Image.LANCZOS)
            pos = (W - lg.width - SAFE_X, SAFE_TOP + 4)
            sh = Image.new("RGBA", lg.size, (0, 0, 0, 0))
            sh.putalpha(lg.getchannel("A").point(lambda v: int(v * 0.55)))
            sh = sh.filter(ImageFilter.GaussianBlur(5))
            o.alpha_composite(sh, (pos[0] + 2, pos[1] + 3))
            o.alpha_composite(lg, pos)
        else:
            lp = logo_pill(self.logo, 64)
            o.alpha_composite(lp, (W - lp.width - SAFE_X, SAFE_TOP - 6))
        self._band_title(o)
        return o

    def _band_title(self, o):
        """Dải chân kiểu theanh28: tab xanh có logo trắng, chip NGÀY ĐĂNG, tiêu đề chữ hoa."""
        d = ImageDraw.Draw(o)
        # nhóm chữ dải chân đặt cao hơn mép dưới để không bị tên trang + caption của Reels/TikTok che
        x0, ty, th = SAFE_X, BAND_Y - 150, 76
        if self.logo_w is not None:
            lh = th - 26
            lg = self.logo_w.resize((int(self.logo_w.width * lh / self.logo_w.height), lh), Image.LANCZOS)
            tw = lg.width + 56
            tab = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
            td = ImageDraw.Draw(tab)
            for y in range(th):  # xanh lá chuyển nhẹ trên xuống
                k = y / th
                c = tuple(int(a * (1 - k) + b * k) for a, b in zip((34, 197, 94), (21, 128, 61)))
                td.line([(0, y), (tw, y)], fill=c + (255,))
            m = Image.new("L", (tw, th), 0)
            ImageDraw.Draw(m).rounded_rectangle((0, 0, tw - 1, th - 1), radius=16, fill=255)
            tab.putalpha(m)
            ImageDraw.Draw(tab).rounded_rectangle((0, 0, tw - 1, th - 1), radius=16, outline=(255, 255, 255, 200), width=3)
            tab.alpha_composite(lg, (28, 13))
            o.alpha_composite(tab, (x0, ty))
        else:
            tab = logo_pill(self.logo, th)
            o.alpha_composite(tab, (x0, ty))
        # chip ngày đăng
        txt = f"NGÀY ĐĂNG: {self.spec.get('ngay_dang') or self.spec['nguon']['ngay']}"
        cy = ty + th + 18
        cw = d.textlength(txt, font=self.f_date)
        d.rounded_rectangle((x0, cy, x0 + cw + 32, cy + 46), radius=8, fill=(0, 0, 0, 150))
        d.text((x0 + 16, cy + 23), txt, font=self.f_date, fill=(255, 255, 255, 240), anchor="lm")
        self.sub_y = cy + 66  # phụ đề chạy ngay dưới chip ngày đăng, trong dải xanh

    def subtitle(self, frame, text):
        """Phụ đề chạy trong dải xanh, chỗ tiêu đề kiểu theanh28 (chữ hoa, canh trái)."""
        d = ImageDraw.Draw(frame)
        txt = upper_vi(text)
        f, x0, maxw = self.f_band_head, SAFE_X, SAFE_RIGHT_BTN - SAFE_X
        n = len(wrap(d, txt, f, maxw))
        lines = balance(d, txt, f, maxw, min(n, 2)) if n <= 2 else wrap(d, txt, f, maxw)[:2]
        for i, ln in enumerate(lines):
            y = self.sub_y + i * 82
            d.text((x0 + 3, y + 3), ln, font=f, fill=(0, 0, 0, 150))
            d.text((x0, y), ln, font=f, fill=(255, 255, 255, 255))

    def scene_photo(self, frame, idx, t, dur, n):
        ph = self.photo(idx)
        k = min(1.0, t / max(dur, 0.1))
        k = k * k * (3 - 2 * k)
        zoom_in = n % 2 == 0
        s = 1.0 + 0.10 * (k if zoom_in else 1 - k)
        # nhịp cắt: 7 khung đầu phóng nhẹ rồi về
        if t < 0.23:
            s += 0.05 * (1 - t / 0.23)
        cw, ch = W / s, (BAND_Y + 40) / s
        cx = ph.width / 2 + (ph.width - cw) / 2 * (0.4 if n % 3 == 1 else -0.4 if n % 3 == 2 else 0) * k
        cy = ph.height / 2
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        crop = ph.resize((W, BAND_Y + 40), Image.BICUBIC, box=box)
        frame.paste(crop, (0, 0))
        cap = self.spec["anh"][idx].get("chu_thich") if idx < len(self.spec["anh"]) else None
        if cap:
            d = ImageDraw.Draw(frame)
            tw = d.textlength(cap, font=self.f_cap)
            cy0 = SAFE_TOP + 96
            d.rounded_rectangle((W - SAFE_X - tw - 28, cy0, W - SAFE_X, cy0 + 46), radius=10, fill=(0, 0, 0, 130))
            d.text((W - SAFE_X - 14, cy0 + 23), cap, font=self.f_cap, fill=(255, 255, 255, 230), anchor="rm")

    def scene_intro(self, frame, idx, t):
        frame.alpha_composite(self.blurred(idx))
        d = ImageDraw.Draw(frame)
        tag = upper_vi(self.spec.get("nhan", "Tin ngành chay"))
        a = 1.0  # QC H2: chữ hiện rõ ngay khung đầu (khung đầu = ảnh xem trước trên bảng tin)
        y0 = 560
        d.text((W // 2, y0), tag, font=self.f_tag, fill=self.tag_color + (int(255 * a),), anchor="mm")
        tw = d.textlength(tag, font=self.f_tag)
        d.line([(W // 2 - tw / 2 - 90, y0), (W // 2 - tw / 2 - 20, y0)], fill=(255, 255, 255, int(200 * a)), width=3)
        d.line([(W // 2 + tw / 2 + 20, y0), (W // 2 + tw / 2 + 90, y0)], fill=(255, 255, 255, int(200 * a)), width=3)
        head = upper_vi(self.spec["tieu_de_man_hinh"])
        fh, mw = self.f_head, W - 2 * SAFE_X - 40
        for size in (104, 92, 82, 74):  # tiêu đề dài thì thu nhỏ chữ, không bao giờ cắt mất chữ
            fh = font("oswald", size)
            if len(wrap(d, head, fh, mw)) <= 4:
                break
        lines = balance(d, head, fh, mw, len(wrap(d, head, fh, mw)))
        lh = int(fh.size * 1.2)
        hl = self.spec.get("nhan_manh", "")
        for i, ln in enumerate(lines):
            ti = t - 0.08 * i
            ai = 1.0  # không mờ dần từ 0 (QC H2), chỉ trượt nhẹ
            dy = int(16 * (1 - max(0.0, min(1.0, ti / 0.25))))
            y = y0 + 70 + i * lh + dy
            col = (250, 204, 21) if hl and upper_vi(hl) in ln else (255, 255, 255)
            d.text((W // 2, y), ln, font=fh, fill=col + (int(255 * ai),), anchor="mt")

    def scene_card(self, frame, idx, t):
        frame.alpha_composite(self.blurred(idx))
        src = self.spec["nguon"]
        card = Image.new("RGBA", (W - 2 * SAFE_X, 560), (0, 0, 0, 0))
        d = ImageDraw.Draw(card)
        d.rounded_rectangle((0, 0, card.width - 1, card.height - 1), radius=28, fill=(18, 22, 20, 235), outline=(255, 255, 255, 50), width=2)
        d.ellipse((40, 40, 110, 110), fill=self.tag_color + (255,))
        d.text((75, 75), src["bao"][:1].upper(), font=self.f_card_pub, fill=(255, 255, 255), anchor="mm")
        d.text((130, 50), src["bao"], font=self.f_card_pub, fill=(255, 255, 255))
        d.text((130, 92), src["ngay"], font=self.f_card_date, fill=(190, 190, 190))
        lines = wrap(d, src["tieu_de_bai"], self.f_card_title, card.width - 80)[:4]
        for i, ln in enumerate(lines):
            d.text((40, 150 + i * 70), ln, font=self.f_card_title, fill=(255, 255, 255))
        d.text((card.width - 40, card.height - 40), f"Nguồn: {src['bao']}", font=self.f_card_date, fill=(250, 204, 21), anchor="rb")
        a = min(1.0, t / 0.3)
        a = a * a * (3 - 2 * a)
        y = int(470 + 60 * (1 - a))
        card.putalpha(card.getchannel("A").point(lambda v: int(v * a)))
        frame.alpha_composite(card, (SAFE_X, y))

    def scene_outro(self, frame, idx, t):
        frame.alpha_composite(self.blurred(idx))
        d = ImageDraw.Draw(frame)
        a = min(1.0, t / 0.3)
        if self.logo_w is not None:
            lp = self.logo_w.resize((int(self.logo_w.width * 170 / self.logo_w.height), 170), Image.LANCZOS)
        else:
            lp = logo_pill(self.logo, 190)
        lp.putalpha(lp.getchannel("A").point(lambda v: int(v * a)))
        frame.alpha_composite(lp, ((W - lp.width) // 2, 520))
        d.text((W // 2, 800), "THEO DÕI TIN CHAY", font=self.f_outro, fill=(255, 255, 255, int(255 * a)), anchor="mt")
        d.text((W // 2, 880), "Tin tức mới nhất và câu chuyện ngành chay", font=self.f_outro_s, fill=(220, 220, 220, int(255 * a)), anchor="mt")
        src = self.spec["nguon"]
        d.text((W // 2, 1000), f"Nguồn: {src['bao']}, {src['ngay']}", font=self.f_outro_s, fill=(250, 204, 21, int(255 * a)), anchor="mt")

    def nen(self, sc, t):
        """Hình của cảnh, chưa có lớp cố định (nguồn, logo, dải xanh) và phụ đề."""
        fr = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        if sc["loai"] == "intro":
            self.scene_intro(fr, sc["anh"], t)
        elif sc["loai"] == "the-bao":
            self.scene_card(fr, sc["anh"], t)
        elif sc["loai"] == "outro":
            self.scene_outro(fr, sc["anh"], t)
        else:
            self.scene_photo(fr, sc["anh"], t, sc["dur"], sc["n"])
        return fr

    def frame(self, sc, t, sub, chuyen=None):
        """chuyen = (kiểu, hình cuối cảnh trước, tiến độ 0–1): lớp cố định và phụ đề đứng yên khi chuyển cảnh."""
        fr = self.nen(sc, t)
        if chuyen:
            fr = chuyen_canh(chuyen[0], chuyen[1], fr, chuyen[2])
        fr.alpha_composite(self.static)
        if sub:
            self.subtitle(fr, sub)
        return fr


# ---------- chuyển cảnh ----------

def chuyen_canh(kieu, a, b, p):
    """Trộn khung cuối cảnh trước (a) với khung cảnh mới (b), p: 0→1. Chỉ vùng ảnh trên dải xanh, phụ đề giữ nguyên.
    Danh sách kiểu phải khớp kiem_kich_ban.CHUYEN_CANH."""
    p = p * p * (3 - 2 * p)  # mượt đầu và cuối
    box = (0, 0, W, BAND_Y)
    ta, tb = a.crop(box), b.crop(box)
    if kieu == "mo":
        top = Image.blend(ta, tb, p)
    elif kieu in ("truot-trai", "truot-len"):
        top = ta.copy()
        dx, dy = (int(W * p), 0) if kieu == "truot-trai" else (0, int(BAND_Y * p))
        top.paste(ta, (-dx, -dy))
        top.paste(tb, (W - dx if dx else 0, BAND_Y - dy if dy else 0))
    elif kieu == "phong":
        k = 1 + 0.25 * p
        z = ta.resize((int(W * k), int(BAND_Y * k)))
        z = z.crop(((z.width - W) // 2, (z.height - BAND_Y) // 2, (z.width - W) // 2 + W, (z.height - BAND_Y) // 2 + BAND_Y))
        top = Image.blend(z, tb, p)
    elif kieu == "loe":
        trang = Image.new(ta.mode, ta.size, (255, 255, 255, 255))
        top = Image.blend(ta, trang, p * 2) if p < 0.5 else Image.blend(trang, tb, (p - 0.5) * 2)
    else:
        return b
    out = b.copy()
    out.paste(top, (0, 0))
    return out


# ---------- chính ----------

def _scene_base(spec, imgs):
    return [{"loai": c.get("loai", "anh"), "anh": min(c.get("anh", 0), len(imgs) - 1), "doc": c["doc"], "n": n}
            for n, c in enumerate(spec["cau"])]


def edge_scenes(spec, imgs, tmp, voice, rate, pitch, no_tts, voice_wav):
    """Edge TTS: đọc từng câu, nối lại có khoảng lặng."""
    scenes = _scene_base(spec, imgs)
    for sc in scenes:
        n, doc = sc["n"], sc["doc"]
        mp3 = os.path.join(tmp, f"c{n}.mp3")
        if no_tts:
            d = max(1.6, len(doc) / 15)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", f"{d:.2f}", mp3], check=True)
            words = fake_words(doc, d)
        else:
            spoken, origin = spoken_form(doc, spec.get("phat_am", {}))
            words = asyncio.run(tts_one(" ".join(spoken), voice, rate, pitch, mp3))
            words = merge_back(doc.split(), spoken, origin, words) or fake_words(doc, duration(mp3))
        gap = 0.35 if sc["loai"] == "outro" else 0.18
        sc.update(mp3=mp3, dur=duration(mp3) + gap, subs=chia_phu_de(words))
        if sc["loai"] == "outro":
            sc["subs"] = []
            sc["dur"] = max(sc["dur"], 2.5)
    lst = os.path.join(tmp, "voice.txt")
    with open(lst, "w") as f:
        for i, sc in enumerate(scenes):
            sil = os.path.join(tmp, f"s{i}.wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sc["mp3"], "-ar", "24000", "-ac", "1", "-af",
                            f"apad=whole_dur={sc['dur']:.3f}", "-t", f"{sc['dur']:.3f}", sil], check=True)
            f.write(f"file '{sil}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", voice_wav], check=True)
    return scenes


def _load16k(path):
    import numpy as np
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(pcm, dtype=np.float32)


def _do_dai_doc(d):
    """Ước lượng độ dài lời đọc: chữ số đọc ra dài hơn nhiều so với số ký tự (102 = "một trăm linh hai")."""
    return len(d) + 5 * len(re.findall(r"\d", d))


def moc_cau_whisper(path, docs):
    """Mốc ranh giới câu (giây) lấy từ whisper trên CẢ bài đọc: chính xác hơn ước lượng theo độ dài chữ
    (video Long dị nhân 11/12 lệch câu vì nhiều số và dấu phẩy). Lỗi thì trả None."""
    full = " ".join(docs)
    w = whisper_words(path, full)
    if len(w) != len(full.split()):
        return None
    moc, k = [], 0
    for d in docs[:-1]:
        k += len(d.split())
        moc.append((w[k - 1][1] + w[k][0]) / 2)
    return moc


def split_sentences(audio, docs, sr=16000, moc=None):
    """Chia lời đọc liền thành từng câu theo các khoảng lặng (Gemini ngắt nghỉ giữa câu).
    moc: mốc ranh giới dự kiến (giây, từ whisper) → chọn khoảng lặng GẦN mốc nhất, không lấy nhầm chỗ ngắt dấu phẩy."""
    import numpy as np
    hop = int(sr * 0.02)
    n = len(audio) // hop
    rms = np.array([np.sqrt((audio[k * hop:(k + 1) * hop] ** 2).mean() + 1e-12) for k in range(n)])
    db = 20 * np.log10(rms)
    thr = db.max() - 32
    voiced = db > thr
    idx = np.where(voiced)[0]
    if len(idx) == 0:
        return None
    s0, s1 = idx[0], idx[-1] + 1
    runs, k = [], s0
    while k < s1:  # các đoạn lặng bên trong
        if not voiced[k]:
            st = k
            while k < s1 and not voiced[k]:
                k += 1
            if k - st >= 8:  # >= 0.16 s
                runs.append((st, k))
        else:
            k += 1
    lens = [_do_dai_doc(d) for d in docs]
    total = sum(lens)
    nb = len(docs) - 1
    if len(runs) < nb:
        return None
    if moc and len(moc) == nb:
        exps, wt = [m / 0.02 for m in moc], 0.6  # lệch 1 giây = -30 điểm, mạnh hơn độ dài khoảng lặng
    else:
        exps, wt = [s0 + (s1 - s0) * sum(lens[:b]) / total for b in range(1, len(docs))], 0.04

    def sc(r, b):  # khoảng lặng dài và gần vị trí dự kiến thì tốt
        return (r[1] - r[0]) - wt * abs((r[0] + r[1]) / 2 - exps[b])
    # quy hoạch động: chọn nb khoảng lặng theo thứ tự, tổng điểm lớn nhất
    NEG = -1e18
    dp = [[NEG] * len(runs) for _ in range(nb)]
    bk = [[-1] * len(runs) for _ in range(nb)]
    for r in range(len(runs)):
        dp[0][r] = sc(runs[r], 0)
    for b in range(1, nb):
        best, arg = NEG, -1
        for r in range(len(runs)):
            if r - 1 >= 0 and dp[b - 1][r - 1] > best:
                best, arg = dp[b - 1][r - 1], r - 1
            if best > NEG:
                dp[b][r] = best + sc(runs[r], b)
                bk[b][r] = arg
    r = max(range(len(runs)), key=lambda x: dp[nb - 1][x])
    if dp[nb - 1][r] <= NEG / 2:
        return None
    chosen = []
    for b in range(nb - 1, -1, -1):
        chosen.append(runs[r])
        r = bk[b][r]
    chosen.reverse()
    edges = [s0] + [x for r in chosen for x in r] + [s1]
    return [(edges[2 * i] * 0.02, edges[2 * i + 1] * 0.02) for i in range(len(docs))]


def gemini_scenes(spec, imgs, tmp, voice_wav):
    """Gemini: đọc cả video trong 1 lần gọi (gói miễn phí ~10 lần/ngày), chia câu theo khoảng lặng,
    phụ đề từng câu canh bằng whisper (lỗi thì chia theo độ dài chữ)."""
    scenes = _scene_base(spec, imgs)
    dic = spec.get("phat_am", {})
    for sc in scenes:  # đọc theo cách phát âm (tên riêng), phụ đề vẫn ghi chữ gốc
        sp, og = spoken_form(sc["doc"], dic)
        sc["noi"], sc["goc"] = " ".join(sp), og
    full = " ".join(sc["noi"] for sc in scenes)
    raw = os.path.join(tmp, "gemini.wav")
    if not gemini_tts(full, spec.get("kieu"), raw):
        print("::warning::Gemini TTS không chạy, dùng giọng Edge")
        return None
    tempo = TEMPO.get(spec.get("kieu"), 1.0)
    # Gemini đọc nhanh chậm khác nhau giữa các lần: chỉnh tempo để tốc độ lời luôn ≈ TOC_DO_CHUAN từ/giây
    # (mức anh duyệt: video Hoàng Hên, Phước Tường 08/12 ≈ 3,9–4,0 từ/giây cả video; QC G1)
    raw_rate = len(full.split()) / max(1.0, duration(raw))
    tempo = round(min(1.25, max(0.8, TOC_DO_CHUAN / raw_rate)), 3)
    print(f"Tốc độ đọc gốc {raw_rate:.2f} từ/giây → tempo {tempo} (chuẩn {TOC_DO_CHUAN})")
    if tempo != 1.0:
        fast = os.path.join(tmp, "gemini-fast.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"atempo={tempo}", fast], check=True)
        raw = fast
        print("Tăng tốc giọng x", tempo)
    dur = duration(raw)
    audio = _load16k(raw)
    docs = [sc["noi"] for sc in scenes]
    moc = moc_cau_whisper(raw, docs)
    print("Mốc câu whisper:", [round(x, 2) for x in moc] if moc else "không có (chia theo độ dài chữ)")
    segs = split_sentences(audio, docs, moc=moc)
    if not segs:
        print("::warning::không chia được câu theo khoảng lặng, dùng giọng Edge")
        return None
    debug = []
    for sc, (a0, a1) in zip(scenes, segs):
        part = os.path.join(tmp, f"g{sc['n']}.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ss", f"{a0:.3f}", "-to", f"{a1:.3f}", part], check=True)
        w = whisper_words(part, sc["noi"])
        if w and len(w) == len(sc["goc"]):  # ghép thời gian từ đọc về từ gốc
            toks, m = sc["doc"].split(), {}
            for (x, y, _), o in zip(w, sc["goc"]):
                m[o] = (m[o][0], y) if o in m else (x, y)
            w = [(m[i][0], m[i][1], t) for i, t in enumerate(toks)] if len(m) == len(toks) else []
        if not w or w[-1][1] > (a1 - a0) + 0.5:
            w = fake_words(sc["doc"], a1 - a0)
        sc["w"] = [(x + a0, y + a0, t) for (x, y, t) in w]
        debug.append({"cau": sc["doc"], "tu": round(a0, 2), "den": round(a1, 2)})
    print("Chia câu:", json.dumps(debug, ensure_ascii=False))
    bounds = [0.0] + [(segs[i][1] + segs[i + 1][0]) / 2 for i in range(len(segs) - 1)]
    end = dur + 0.4
    if scenes[-1]["loai"] == "outro":
        end = max(end, bounds[-1] + 2.5)
    bounds.append(end)
    for i, sc in enumerate(scenes):
        t0 = bounds[i]
        sc["dur"] = max(0.5, bounds[i + 1] - t0)
        sc["subs"] = [] if sc["loai"] == "outro" else chia_phu_de([(x - t0, y - t0, w) for (x, y, w) in sc["w"]])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ar", "24000", "-ac", "1", "-af",
                    f"apad=whole_dur={end:.3f}", "-t", f"{end:.3f}", voice_wav], check=True)
    return scenes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("out")
    ap.add_argument("--voice", default="edge:vi-VN-HoaiMyNeural")
    ap.add_argument("--no-tts", action="store_true", help="thử bố cục, không gọi giọng đọc (im lặng)")
    ap.add_argument("--seconds", type=float, default=0, help="chỉ dựng N giây đầu (thử nhanh)")
    a = ap.parse_args()

    spec = json.load(open(a.script, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.script))
    if not spec.get("ngay_dang"):
        m = re.match(r"(\d{4})-(\d{2})-(\d{2})", os.path.basename(a.script))
        if m:
            spec["ngay_dang"] = f"{m.group(3)}/{m.group(2)}/{m.group(1)}"
    voice = a.voice.split(":", 1)[-1]
    g = GIONG.get(spec.get("kieu"), GIONG["tin-nong"])
    rate, pitch = spec.get("toc_do", g["rate"]), spec.get("cao_do", g["pitch"])
    tmp = tempfile.mkdtemp(prefix="tinchay-")

    imgs = []
    for x in spec["anh"]:
        try:
            im = load_image(x["file"] if "file" in x else x["url"], base)
            if x.get("cat"):  # cắt 1 phần ảnh lớn (tỉ lệ 0–1: trái, trên, phải, dưới) làm 1 cảnh riêng; phần cắt vẫn phải ≥ 900px (QC V1)
                l, t, r, b = x["cat"]
                im = im.crop((int(l * im.width), int(t * im.height), int(r * im.width), int(b * im.height)))
            imgs.append(im)
            print(f"QC ảnh {len(imgs)}: {imgs[-1].width}x{imgs[-1].height}" + ("  ::warning::ảnh nhỏ (< 900px ngang) sẽ bị mờ, tìm ảnh gốc lớn hơn (QC V1)" if imgs[-1].width < 900 else ""))
        except Exception as e:
            # QC A1: ảnh lỗi làm lệch chỉ số "anh" và lặp ảnh → dừng TRƯỚC khi gọi giọng (không tốn lượt Gemini)
            sys.exit(f"QC A1: không tải được ảnh {x.get('url') or x.get('file')}: {e}. Thay link ảnh (vnecdn phải có ?w=..&s=..) rồi dựng lại.")
    # QC A1 (anh chốt 07/12): ít nhất 4 ảnh khác nhau, không cảnh nào dùng lại ảnh của cảnh liền trước
    if len(imgs) < 4 and os.environ.get("CHO_IT_ANH") != "1":
        sys.exit(f"QC A1: chỉ có {len(imgs)} ảnh, cần ít nhất 4 ảnh khác nhau từ bài báo/nguồn chính thống.")
    chi_so = [c.get("anh", 0) for c in spec["cau"] if c.get("loai") != "outro"]
    lap = [i for i in range(1, len(chi_so)) if chi_so[i] == chi_so[i - 1]]
    if lap:
        sys.exit(f"QC A1: cảnh {lap} dùng lại ảnh của cảnh liền trước, đổi chỉ số 'anh'.")
    if any(not (0 <= i < len(imgs)) for i in chi_so):
        sys.exit("QC A1: chỉ số 'anh' vượt số ảnh có.")
    # tự kiểm kịch bản (N2, N5, thẻ bài báo, trùng bài, chuyển cảnh, N7) trước khi tốn lượt Gemini
    import kiem_kich_ban
    loi, canh_bao = kiem_kich_ban.kiem(spec, a.script)
    for x in canh_bao:
        print(f"::warning::{x}")
    if loi:
        sys.exit("Kịch bản chưa đạt:\n- " + "\n- ".join(loi))

    scenes = None
    voice_wav = os.path.join(tmp, "voice.wav")
    if not a.no_tts and os.environ.get("GEMINI_API_KEY"):
        scenes = gemini_scenes(spec, imgs, tmp, voice_wav)
    if scenes is None and not a.no_tts and os.environ.get("GEMINI_API_KEY") and os.environ.get("CHO_GIONG_EDGE") != "1":
        # không trộn giọng Edge vào kênh (QC G3): bỏ video này, dựng lại khi Gemini có lượt (sau ~15:00 VN)
        sys.exit("Gemini hết lượt/lỗi: KHÔNG dựng bằng giọng khác (QC G3). Dựng lại sau khi Gemini mở lượt.")
    if scenes is None:
        scenes = edge_scenes(spec, imgs, tmp, voice, rate, pitch, a.no_tts, voice_wav)
    total = sum(sc["dur"] for sc in scenes)
    if a.seconds:
        total = min(total, a.seconds)

    # hình: vẽ từng khung, đẩy thẳng vào ffmpeg
    painter = Painter(spec, imgs, ensure_logo())
    silent = os.path.join(tmp, "video.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", silent],
                           stdin=subprocess.PIPE)
    nframes = int(total * FPS)
    starts, acc = [], 0.0
    for sc in scenes:
        starts.append(acc)
        acc += sc["dur"]
    si, cuoi_truoc = 0, [None, None]
    for fi in range(nframes):
        t = fi / FPS
        while si + 1 < len(scenes) and t >= starts[si + 1]:
            si += 1
        sc = scenes[si]
        lt = t - starts[si]
        sub = ""
        for (s0, s1, txt) in sc["subs"]:
            if lt >= s0 - 0.05:
                sub = txt
        if sc["subs"] and lt > sc["subs"][-1][1] + 0.4:
            sub = ""
        kieu, chuyen = spec["cau"][sc["n"]].get("chuyen", CHUYEN["mac_dinh"]), None
        if si > 0 and kieu != "cat" and lt < CHUYEN["giay"]:
            if cuoi_truoc[0] != si:  # hình cuối cảnh trước, vẽ 1 lần cho mỗi lần chuyển
                cuoi_truoc[:] = [si, painter.nen(scenes[si - 1], scenes[si - 1]["dur"] - 1 / FPS)]
            chuyen = (kieu, cuoi_truoc[1], lt / CHUYEN["giay"])
        enc.stdin.write(painter.frame(sc, lt, sub, chuyen).convert("RGB").tobytes())
    enc.stdin.close()
    enc.wait()

    # âm thanh: giọng + nhạc nền nhỏ, chuẩn hóa -14 LUFS
    music = os.path.join(ASSETS, "music", spec.get("nhac", MUSIC.get(spec.get("kieu"), "news_bg.mp3")))
    fc = (f"[1:a]volume={MUSIC_VOL},afade=t=in:d=0.6,afade=t=out:st={max(0, total - 1.5):.2f}:d=1.5[m];"
          f"[0:a]aresample=48000,volume=1.0[v];[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I={LUFS}:TP=-1.5:LRA=11[a]")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice_wav, "-stream_loop", "-1", "-i", music, "-i", silent,
                    "-filter_complex", fc, "-map", "2:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-t", f"{total:.3f}", "-movflags", "+faststart", a.out], check=True)
    print(f"Xong: {a.out} ({total:.1f}s, {len(scenes)} cảnh)")


if __name__ == "__main__":
    main()
