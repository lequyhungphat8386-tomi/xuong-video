"""Kiểm tra nhanh xưởng dựng trước khi gộp (chạy trong CI cho mọi PR sửa studio/).

1. Mọi studio/kenh/*/kenh.json, phong-cach.json đọc được; máy dựng khai báo có tồn tại.
2. Mọi kịch bản trong kich-ban/ chọn được kênh (tương thích ngược trường may_dung).
3. Tên cũ trong dung_tin.py mà máy dựng kênh khác (Behapy...) đang dùng vẫn còn.
4. Dựng thử 4 giây Tin Chay không giọng, ảnh tự tạo (không cần mạng, không tốn lượt Gemini).
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "studio"))
sys.path.insert(0, os.path.join(ROOT, "studio", "tin-chay"))
loi = []

for p in sorted(glob.glob(os.path.join(ROOT, "studio", "kenh", "*", "*.json"))):
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        loi.append(f"{p}: JSON hỏng: {e}")
        continue
    if p.endswith("kenh.json") and d.get("may_dung"):
        f = d["may_dung"][1]
        if not os.path.exists(os.path.join(ROOT, f)):
            loi.append(f"{p}: không thấy máy dựng {f}")
print("1. cài đặt kênh: OK" if not loi else "\n".join(loi))

import dung_kenh  # noqa: E402
dem = {}
for kb in sorted(glob.glob(os.path.join(ROOT, "kich-ban", "**", "*.json"), recursive=True)):
    try:
        ma, _ = dung_kenh.chon_kenh(kb)
        dem[ma] = dem.get(ma, 0) + 1
    except Exception as e:
        loi.append(f"{kb}: {e}")
print("2. kịch bản → kênh:", dem)

import dung_tin as T  # noqa: E402
CAN = ["GEMINI_STYLE", "GEMINI_VOICE", "_WHISPER", "_norm", "chunk_words", "duration", "fake_words", "font",
       "gemini_tts", "merge_back", "spoken_form", "whisper_words", "wrap", "balance", "align_words", "upper_vi", "tts_one"]
thieu = [n for n in CAN if not hasattr(T, n)]
if thieu:
    loi.append(f"dung_tin.py mất tên đang được máy dựng khác dùng: {thieu}")
print("3. tên dùng chung trong dung_tin:", "OK" if not thieu else thieu)

from PIL import Image, ImageDraw  # noqa: E402
tmp = tempfile.mkdtemp()
# lấy kịch bản Tin Chay mới nhất (đúng định dạng đang dùng), thay ảnh báo bằng ảnh tự tạo
moi = sorted(p for p in glob.glob(os.path.join(ROOT, "kich-ban", "tin-chay", "20*.json"))
             if json.load(open(p, encoding="utf-8")).get("may_dung") == "tin-chay")[-1]
spec = json.load(open(moi, encoding="utf-8"))
print("   kịch bản mẫu:", os.path.basename(moi))
for i in range(len(spec["anh"])):
    im = Image.new("RGB", (1200, 900), (30 + 40 * i % 200, 120, 160))
    ImageDraw.Draw(im).ellipse((200, 150, 800, 750), fill=(240, 200, 40))
    im.save(os.path.join(tmp, f"a{i}.jpg"))
    spec["anh"][i] = {"file": f"a{i}.jpg"}
kb = os.path.join(tmp, "2026-12-12-kiem-tra.json")
json.dump(spec, open(kb, "w", encoding="utf-8"), ensure_ascii=False)
ra = os.path.join(tmp, "ra.mp4")
r = subprocess.run([sys.executable, os.path.join(ROOT, "studio", "dung_kenh.py"), kb, ra, "--no-tts", "--seconds", "4"])
if r.returncode or not os.path.exists(ra):
    loi.append("dựng thử Tin Chay lỗi")
print("4. dựng thử Tin Chay 4 giây:", "OK" if os.path.exists(ra) else "LỖI")

if loi:
    print("\n".join("::error::" + x for x in loi))
    sys.exit(1)
print("Xưởng dựng OK")
