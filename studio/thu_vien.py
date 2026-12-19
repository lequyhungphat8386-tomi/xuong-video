"""Tạo THU-VIEN.md: danh mục mọi thành phần dựng video có trong kho, để anh và các AI tra cứu nhanh.

Đọc trực tiếp dữ liệu thật (engine/hf/catalog.js, engine/packs/*.js, assets/...), nên chạy lại sau khi thêm thành phần:
    python studio/thu_vien.py
"""
import collections
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")


def doc_js_json(path, ten):
    s = open(path, encoding="utf-8").read()
    m = re.search(r"window\." + ten + r"\s*=\s*", s)
    return json.JSONDecoder().raw_decode(s[m.end():])[0]


def main():
    import sys
    sys.path.insert(0, os.path.join(HERE, "tin-chay"))
    from kiem_kich_ban import CHUYEN_CANH
    sys.path.pop(0)
    out = ["# Thư viện Xưởng Video (tự tạo bằng `python studio/thu_vien.py`, đừng sửa tay)", "",
           "Danh mục thành phần dựng video có trong kho. AI làm video: tra ở đây trước, chọn theo `id`.", ""]

    out += ["## 1. Chuyển cảnh kênh Tin Chay (`studio/tin-chay/dung_tin.py`)", "",
            "Khai trong kịch bản, từng câu: `\"chuyen\": \"<kiểu>\"`. Mặc định ở `studio/kenh/tin-chay/phong-cach.json` "
            "(`chuyen_canh.mac_dinh`, hiện là `cat`). Chỉ vùng ảnh chuyển, nguồn/logo/phụ đề đứng yên.", "",
            "| Kiểu | Hiệu ứng |", "|---|---|"]
    mo_ta = {"cat": "cắt thẳng", "mo": "mờ dần sang ảnh mới", "truot-trai": "ảnh mới trượt từ phải sang",
             "truot-len": "ảnh mới trượt từ dưới lên", "phong": "phóng to ảnh cũ rồi hòa sang ảnh mới",
             "loe": "lóe trắng rồi hiện ảnh mới"}
    out += [f"| `{k}` | {mo_ta.get(k, '')} |" for k in CHUYEN_CANH] + [""]

    nhom = {g["id"]: g for g in doc_js_json(os.path.join(HERE, "engine", "hf", "catalog.js"), "HF_GROUPS")}
    cat = doc_js_json(os.path.join(HERE, "engine", "hf", "catalog.js"), "HF_CATALOG")
    theo_nhom = collections.defaultdict(list)
    for k, b in cat.items():
        theo_nhom[b["group"]].append((k, b))
    out += [f"## 2. Khối hoạt ảnh HyperFrames ({len(cat)} khối, Apache-2.0)", "",
            "File `studio/engine/hf/<id>/index.html`. Dùng trong máy dựng HTML (`studio/engine`) dạng cảnh "
            "`{type:'hf', block:'<id>', t0, t1, texts:{i: 'chữ'}}`. Cột \"Chữ\" là số ô chữ thay được.", ""]
    for g, ds in theo_nhom.items():
        n = nhom.get(g, {"name": g})
        out += [f"### {n['name']} ({len(ds)})", "", "| id | Mô tả | Giây | Khung | Chữ |", "|---|---|---|---|---|"]
        out += [f"| `{k}` | {b.get('label', '')} | {b.get('dur', '')} | {b.get('layer', '')} | {len(b.get('texts', []))} |"
                for k, b in sorted(ds)] + [""]

    out += ["## 3. Bộ phong cách (packs) của máy dựng HTML", "",
            "File `studio/engine/packs/*.js`. Mỗi mục là một loại cảnh (`type`) dùng được trong timeline.", ""]
    for f in sorted(glob.glob(os.path.join(HERE, "engine", "packs", "*.js"))):
        s = open(f, encoding="utf-8").read()
        muc = re.findall(r"\{ type: '([\w-]+)', label: '([^']+)'", s)
        ten = re.findall(r"name: '([^']+)', icon", s)
        if not muc:
            continue
        out += [f"### {os.path.basename(f)}: {' / '.join(ten) or ''} ({len(muc)} loại cảnh)", ""]
        out += [f"- `{t}`: {l}" for t, l in muc] + [""]

    br = json.load(open(os.path.join(HERE, "assets", "broll", "catalog.json"), encoding="utf-8"))
    mau = collections.Counter(x["template"] for x in br)
    chu_de = sorted({x["topic"] for x in br})
    out += [f"## 4. B-roll đồ họa dựng sẵn ({len(br)} mẫu)", "",
            "File `studio/assets/broll/catalog.json` (tìm theo `tags`). Kiểu: " +
            ", ".join(f"`{k}` ({v})" for k, v in mau.most_common()) + ".", "",
            f"Chủ đề ({len(chu_de)}): " + ", ".join(chu_de), ""]

    emoji = json.load(open(os.path.join(HERE, "assets", "emoji", "index.json"), encoding="utf-8"))
    fonts = sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "assets", "fonts", "*.ttf")))
    out += ["## 5. Chữ, emoji, nhạc, âm thanh", "",
            f"- Phông (`studio/assets/fonts`, OFL): {', '.join(fonts)}",
            f"- Emoji Fluent: {len(emoji)} biểu tượng (`studio/assets/emoji/index.json`, tìm theo `kw`)",
            "- Nhạc nền: trong `ma-hoa/am-thanh.tar.gz.enc` (mã hóa, chỉ mở trên GitHub Actions). Tên theo tâm trạng: "
            "tech, corporate_upbeat, happy, hype, inspire, lofi, mellow, suspense, epic, acoustic_warm, real_estate_luxury, "
            "news_bg, piano_minimal. Tin Chay chọn nhạc ở `phong-cach.json` (`am_thanh.nhac_theo_kieu`) hoặc `\"nhac\"` trong kịch bản.",
            "- SFX: tự tổng hợp bằng `studio/scripts/gen_sfx.py`, tự chèn theo nhịp bằng `studio/scripts/auto_sfx.py`.", ""]
    open(os.path.join(ROOT, "THU-VIEN.md"), "w", encoding="utf-8").write("\n".join(out))
    print(f"Đã ghi THU-VIEN.md: {len(cat)} khối hoạt ảnh, {len(br)} b-roll, {len(emoji)} emoji")


if __name__ == "__main__":
    main()
