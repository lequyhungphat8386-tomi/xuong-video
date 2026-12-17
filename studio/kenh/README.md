# Xưởng dựng tách theo kênh

Anh chốt 10/12/2026: mỗi kênh có phong cách edit riêng, sửa kênh này không được ảnh hưởng kênh khác.
Vẫn **một** kho, **một** workflow `dung-video.yml`, **một** app TOMI (ngôi nhà chung). Phần tách là theo kênh:

```
studio/
  dung_kenh.py            bộ chọn máy dựng: đọc kịch bản → tìm kênh → chạy máy dựng của kênh đó
  kiem_tra_xuong.py       kiểm tra tự động (CI "Kiểm tra xưởng dựng" chạy ở mọi PR sửa studio/)
  chung/giong_chu.py      thư viện DÙNG CHUNG: giọng Edge/Gemini, whisper căn chữ, phụ đề, ngắt dòng (không có phong cách)
  kenh/<kênh>/kenh.json   đăng ký kênh: trạng thái, người phụ trách, lệnh máy dựng, chỗ để phong cách, QC
  kenh/<kênh>/phong-cach.json   phong cách edit = DỮ LIỆU (màu, chữ, giọng, nhạc, bố cục, nhịp)
  <kênh>/...              code máy dựng riêng của kênh (vd studio/tin-chay/dung_tin.py)
```

## Kênh hiện có

| Kênh | Trạng thái | Phụ trách | Máy dựng | Phong cách |
|---|---|---|---|---|
| `tin-chay` | đang chạy | Claude tài khoản chính | `studio/tin-chay/dung_tin.py` | `kenh/tin-chay/phong-cach.json` |
| `pov` | tạm hoãn | Claude tài khoản chính | workflow riêng `dung-pov.yml` → `studio/pov/dung_pov.py` | `studio/pov/mau/<A–D>.json` (anh chốt B) |
| `ommani` | đang chạy | Claude tk2 | nhánh `ommani-thu` (`studio/ommani/dung.py`); trên main tạm dùng máy chung | tk2 tạo `kenh/ommani/phong-cach.json` |
| `tram-tra-chay` | đang chạy | Claude tk2 | nhánh `behapy-video` (`studio/tram-tra-chay/dung_behapy.py`); trên main tạm dùng máy chung | tk2 tạo `kenh/tram-tra-chay/phong-cach.json` |
| `5-phut-healthy` | hủy | | bỏ qua (không tốn phút Actions) | |
| `mac-dinh` | | | `studio/scripts/topic_video.mjs` (bài thử, kênh chưa có máy riêng) | |

## Chọn kênh cho 1 kịch bản (tương thích ngược)

1. Trường `"may_dung"` trong kịch bản (vd `"tin-chay"`), nếu có và kênh đã đăng ký.
2. Nếu không: tên thư mục `kich-ban/<kênh>/` khi `kenh.json` có `"theo_thu_muc": true`.
3. Còn lại: `mac-dinh`, y như trước khi tách.

Kênh có `"trang_thai": "huy"` bị bỏ qua. Kênh có `"may_dung": null` trên main thì dựng bằng máy chung.

## Quy tắc khi sửa

- **Đổi phong cách** (màu, cỡ chữ, nhạc, giọng, tốc độ, bố cục): sửa `kenh/<kênh>/phong-cach.json`, không sửa code.
  Mọi góp ý của anh phải ghi vào bảng Tiêu chuẩn QC / Khuôn dựng của kênh TRƯỚC khi sửa.
- **Dựng thử phong cách khác** không đụng bản đang chạy: `PHONG_CACH=duong/dan/thu.json python studio/tin-chay/dung_tin.py ...`.
- **Thêm kênh mới**: tạo `kenh/<kênh>/kenh.json` (+ `phong-cach.json`), máy dựng ở `studio/<kênh>/`. Không sửa máy dựng kênh khác.
- **Sửa `chung/giong_chu.py`** là ảnh hưởng mọi kênh: chỉ sửa lỗi hoặc thêm hàm mới, không đổi hành vi hàm cũ.
  Giọng mô tả (style) truyền vào từ phong cách của kênh, không đặt cứng trong thư viện chung.
- `studio/tin-chay/dung_tin.py` vẫn giữ các tên cũ (`gemini_tts`, `whisper_words`, `chunk_words`, `font`, `wrap`...) để máy dựng
  Behapy đang `import dung_tin as T` không gãy. Máy dựng mới nên `import giong_chu` thay vì import máy dựng của kênh khác.

## Hướng nhiều người dùng (sau này)

Phong cách đã là dữ liệu, nên "mỗi người dùng 1 phong cách" = mỗi người 1 bộ `phong-cach.json` (sau này lưu trong Supabase theo
workspace), máy dựng giữ nguyên. Chưa làm phần nhiều người dùng.

## Quota GitHub Actions

Tài khoản free có 2.000 phút/tháng cho kho riêng tư, dùng chung cho mọi kênh và cả nhánh của Claude tk2. Xem mức dùng:
GitHub → Settings → Billing and plans → Usage. CI kiểm tra xưởng chỉ chạy khi PR sửa `studio/` (~2 phút/lần).
