"""Tự kiểm kịch bản Tin Chay TRƯỚC khi gọi giọng Gemini (không tốn lượt nếu kịch bản sai).

Lỗi (dừng dựng): thiếu nguồn (N2), câu kết sai (N5), thẻ bài báo sai chỗ, trùng bài báo với kịch bản khác (không làm
2 video từ cùng 1 bài; bài chia phần thì tên file có "phan-"), chuyển cảnh không có trong danh sách.
Cảnh báo (vẫn dựng): số từ ngoài 150–280 (N7).

python kiem_kich_ban.py <kich-ban.json> [...]   → in lỗi/cảnh báo, mã thoát 1 nếu có lỗi
"""
import glob
import json
import os
import sys

CAU_KET = "Theo dõi Tin Chay để cập nhật tin tức mới nhất và những câu chuyện về ngành chay."
CHUYEN_CANH = ("cat", "mo", "truot-trai", "truot-len", "phong", "loe")  # phải khớp dung_tin.chuyen_canh
TU_MIN, TU_MAX = 150, 280


def kiem(spec, path=None):
    loi, canh_bao = [], []
    nguon = spec.get("nguon") or {}
    thieu = [k for k in ("bao", "ngay", "url") if not nguon.get(k)]
    if thieu:
        loi.append(f"N2: nguồn thiếu {', '.join(thieu)}")
    cau = spec.get("cau") or []
    if not cau:
        return loi + ["kịch bản không có câu nào ('cau')"], canh_bao
    if cau[-1].get("loai") != "outro" or cau[-1].get("doc", "").strip() != CAU_KET:
        loi.append(f'N5: câu cuối phải là "loai": "outro" với đúng câu "{CAU_KET}"')
    the_bao = [i for i, c in enumerate(cau) if c.get("loai") == "the-bao"]
    if len(the_bao) != 1:
        loi.append(f"thẻ bài báo: cần đúng 1 câu \"loai\": \"the-bao\", đang có {len(the_bao)}")
    for i, c in enumerate(cau):
        if c.get("chuyen", "cat") not in CHUYEN_CANH:
            loi.append(f"câu {i + 1}: chuyển cảnh '{c['chuyen']}' không có, chọn 1 trong {', '.join(CHUYEN_CANH)}")
    tu = sum(len(c.get("doc", "").split()) for c in cau)
    if not TU_MIN <= tu <= TU_MAX:
        canh_bao.append(f"N7: lời đọc {tu} từ, nên {TU_MIN}–{TU_MAX} từ (45–90 giây)")
    if path and nguon.get("url") and "phan-" not in os.path.basename(path):
        for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(path)), "*.json")):
            if os.path.abspath(p) == os.path.abspath(path) or "phan-" in os.path.basename(p):
                continue
            try:
                khac = json.load(open(p, encoding="utf-8"))
            except Exception:
                continue
            if (khac.get("nguon") or {}).get("url") == nguon["url"]:
                loi.append(f"trùng bài báo với {os.path.basename(p)} (không làm 2 video từ cùng 1 bài)")
    return loi, canh_bao


if __name__ == "__main__":
    co_loi = False
    for p in sys.argv[1:]:
        loi, cb = kiem(json.load(open(p, encoding="utf-8")), p)
        for x in cb:
            print(f"::warning::{os.path.basename(p)}: {x}")
        for x in loi:
            print(f"::error::{os.path.basename(p)}: {x}")
        co_loi = co_loi or bool(loi)
    sys.exit(1 if co_loi else 0)
