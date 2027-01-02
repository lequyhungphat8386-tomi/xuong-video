# Xưởng dựng video TOMI

Module dựng video tự động của nền tảng TOMI (kênh Tin Chay, Ommani, Behapy…), chạy trên GitHub Actions.

- `kich-ban/<kênh>/*.json`: đẩy kịch bản mới lên `main` → workflow **Dựng video** tự dựng, gửi thành phẩm về TOMI (xác thực OIDC, không lưu khóa trong kho).
- `studio/`: máy dựng; mỗi kênh một thư mục cài đặt `studio/kenh/<kênh>/`.
- `ma-hoa/am-thanh.tar.gz.enc`: kho nhạc/sfx được mã hóa (chưa công khai vì chưa xác minh giấy phép); workflow mở bằng secret `AM_THANH_KEY`.

- `THU-VIEN.md`: danh mục mọi thành phần dựng (chuyển cảnh, 200+ khối hoạt ảnh, bộ phong cách, b-roll, phông, nhạc). Tạo lại bằng `python studio/thu_vien.py`.

Secrets cần có: `TOMI_URL`, `AM_THANH_KEY`, `GEMINI_API_KEY` (giọng đọc); tùy chọn `PEXELS_API_KEY`, `PIXABAY_API_KEY`, `DRIVE_WEBAPP_URL`, `DRIVE_WEBAPP_TOKEN`.

Ghi công: xem `CREDITS.md`, `studio/LICENSE` (MIT, Nguyễn Tất Kiểm) và `studio/NOTICE`.
