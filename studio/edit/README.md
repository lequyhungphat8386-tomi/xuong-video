# Module Edit video TOMI (bản nháp 17/12/2026)

Mục tiêu: AI tự edit (chọn cảnh đắt giá, cắt, ghép chữ/nhạc/SFX/chuyển cảnh), anh sửa tay được trên app TOMI. Không làm timeline kéo thả như CapCut: dùng **storyboard thẻ cảnh**.

## Luồng
1. **Đơn edit** (bảng `edit_du_an`): 3 ô nguồn `tho` (clip thô), `mau` (video mẫu phong cách), `nguyen_lieu` (logo, ảnh, chữ).
2. **AI dựng storyboard** = 1 tệp `timeline` (chuẩn dưới đây), trạng thái `cho_duyet_storyboard`.
3. **App**: mỗi cảnh 1 thẻ. Sửa đoạn cắt, chữ, chuyển cảnh, hiệu ứng, SFX, nhạc bằng danh sách chọn từ `edit_thu_vien`. Cảnh anh sửa thì `khoa: true`, AI làm lại không ghi đè. Mỗi lần đổi timeline, Supabase tự lưu phiên bản cũ (`edit_phien_ban`) để hoàn tác.
4. Duyệt xong → xưởng (GitHub Actions kho này) xuất MP4 → Chờ duyệt.

## Thư viện (`thu-vien.json` → bảng `edit_thu_vien`)
`nhac` 30, `sfx` 309 (chỉ mô tả; tệp khóa bằng AM_THANH_KEY, giấy phép chưa rõ: chỉ dùng nội bộ tới khi thay), `chuyen_canh` 12, `hieu_ung` 16, `kieu_chu` 9, `phong_cach` 3. Chuyển cảnh ghi sẵn tên tương đương Remotion (`@remotion/transitions`) và FFmpeg `xfade`.

## Chuẩn timeline
```json
{
  "khung": {"rong": 1080, "cao": 1920, "fps": 30},
  "phong_cach": "huong_dan_toi",
  "nhac": {"ma": "tech", "am_luong": 0.12, "giam_khi_noi": true},
  "giong": {"loai": "goc | tts", "van_ban": "..."},
  "phu_de": {"bat": true, "kieu": "phu_de_tu_khoa"},
  "canh": [
    {
      "id": "c1",
      "nguon": {"loai": "clip | anh | nen", "tep": "tho/abc.mp4", "tu": 12.4, "den": 15.1},
      "chu": [{"kieu": "tieu_de_hero", "noi_dung": "...", "tu": 0, "den": 2.7}],
      "hieu_ung": ["ken_burns_vao"],
      "chuyen_vao": {"ma": "cat"},
      "sfx": [{"ma": "whoosh_2", "tai": 0}],
      "toc_do": 1.0,
      "ai": {"diem": 0.86, "ly_do": "khoảnh khắc đắt giá: món bốc khói"},
      "ung_vien": [{"tep": "tho/abc.mp4", "tu": 40.0, "den": 42.5, "diem": 0.71}],
      "khoa": false
    }
  ],
  "ket": {"kieu": "cta_cuoi", "noi_dung": "..."},
  "_nguoi_sua": "ai | tay"
}
```
- `ai.diem` 0–1: AI chấm cảnh (rõ nét, có chuyển động/cảm xúc, khớp lời). `ung_vien`: cảnh dự phòng để anh chọn tay nếu AI chọn chưa đúng.
- Thời gian tính bằng giây. `tu/den` của `chu` tính trong cảnh.
- Phong cách = dữ liệu (`edit_thu_vien` loại `phong_cach`), đổi phong cách không sửa code.

Phong cách `huong_dan_toi` rút từ video tham khảo anh gửi 17/12 (chỉ học cách dựng, không chép hình/thương hiệu).
