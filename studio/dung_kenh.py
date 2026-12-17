"""Bộ chọn máy dựng theo kênh: mỗi kênh có máy dựng + phong cách riêng ở studio/kenh/<kênh>/.

python studio/dung_kenh.py <kich-ban.json> <ra.mp4> [--voice edge:vi-VN-HoaiMyNeural] [--quality 1080] [--them "--stock"] [tham số riêng của máy dựng]
python studio/dung_kenh.py --kenh <kich-ban.json>        # chỉ in tên kênh sẽ dùng

Chọn kênh (giữ tương thích kịch bản cũ):
  1. trường "may_dung" trong kịch bản (vd "tin-chay"), nếu không có thì
  2. tên thư mục chứa kịch bản (kich-ban/<kênh>/...) nếu kenh.json của kênh đó có "theo_thu_muc": true, còn lại
  3. kênh "mac-dinh" (máy dựng chung studio/scripts/topic_video.mjs) — y như trước khi tách kênh.
Lệnh dựng lấy từ studio/kenh/<kênh>/kenh.json → "may_dung" (danh sách, có chỗ trống {kich_ban} {ra} {giong} ...).
Sửa máy dựng/phong cách của 1 kênh chỉ chạm thư mục của kênh đó, không ảnh hưởng kênh khác.

Mã thoát: 0 xong (hoặc bỏ qua kênh đã hủy, không có file ra), khác 0 = lỗi.
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
KENH_DIR = os.path.join(ROOT, "studio", "kenh")


def doc_kenh(ma):
    p = os.path.join(KENH_DIR, ma, "kenh.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def chon_kenh(kb):
    spec = json.load(open(kb, encoding="utf-8"))
    ma = str(spec.get("may_dung") or "").strip()
    if ma and doc_kenh(ma):
        return ma, spec
    thu_muc = os.path.basename(os.path.dirname(os.path.abspath(kb)))
    k = doc_kenh(thu_muc)
    if k and k.get("theo_thu_muc"):  # kênh cho phép nhận kịch bản theo thư mục, không cần trường may_dung
        return thu_muc, spec
    return "mac-dinh", spec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kich_ban")
    ap.add_argument("ra", nargs="?")
    ap.add_argument("--kenh", action="store_true", help="chỉ in tên kênh")
    ap.add_argument("--voice", default="edge:vi-VN-HoaiMyNeural")
    ap.add_argument("--quality", default="1080")
    ap.add_argument("--them", default="", help="tham số thêm cho máy dựng chung (vd --stock / --images dir)")
    a, du = ap.parse_known_args()  # tham số lạ (vd --no-tts --seconds 4) chuyển thẳng cho máy dựng của kênh

    ma, spec = chon_kenh(a.kich_ban)
    if a.kenh:
        print(ma)
        return 0
    if not a.ra:
        sys.exit("thiếu đường dẫn video ra")
    k = doc_kenh(ma)
    print(f"Kênh: {ma} ({k.get('ten', '')}) · phong cách: {k.get('phong_cach')}")
    if k.get("trang_thai") == "huy":
        print(f"::notice::Kênh {ma} đã hủy: bỏ qua {a.kich_ban} (không tốn phút Actions)")
        return 0
    lenh = k.get("may_dung")
    if not lenh:  # kênh chưa đưa máy dựng riêng về nhánh này: dùng máy dựng chung như trước (Đường A sổ vận hành)
        print(f"::notice::Kênh {ma} chưa có máy dựng riêng trên nhánh này, dùng máy dựng chung")
        lenh = doc_kenh("mac-dinh")["may_dung"]
        k = dict(k, ra_tim_trong=doc_kenh("mac-dinh")["ra_tim_trong"])

    ten = os.path.splitext(os.path.basename(a.kich_ban))[0]
    o = {"kich_ban": a.kich_ban, "ra": a.ra, "giong": a.voice, "chat_luong": a.quality,
         "ten": ten, "tieu_de": spec.get("title", ten)}
    cmd = []
    for t in lenh:
        if t == "{them}":
            cmd += a.them.split()
        else:
            cmd.append(t.format(**o))
    cmd += du
    if not os.path.exists(os.path.join(ROOT, cmd[1])):
        sys.exit(f"Kênh {ma}: không thấy máy dựng {cmd[1]} trên nhánh này")
    print("Lệnh:", " ".join(cmd))
    r = subprocess.run(cmd, cwd=ROOT)
    if r.returncode:
        return r.returncode
    if k.get("ra_tim_trong") and not os.path.exists(a.ra):  # máy dựng tự đặt tên file: tìm rồi chép ra
        found = sorted(glob.glob(os.path.join(ROOT, k["ra_tim_trong"].format(**o), "**", "*.mp4"), recursive=True))
        if not found:
            sys.exit(f"không thấy video trong {k['ra_tim_trong'].format(**o)}")
        os.makedirs(os.path.dirname(os.path.abspath(a.ra)), exist_ok=True)
        shutil.copy(found[0], a.ra)
    return 0


if __name__ == "__main__":
    sys.exit(main())
