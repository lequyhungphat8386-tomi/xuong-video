# Sổ hướng dẫn kênh Tin Chay (tự đủ)

Sổ này đủ để một phiên Claude mới chạy kênh Tin Chay chỉ với kho này, **không cần** kho TOMI riêng tư.
Hai việc định kỳ: **Lô "Tin chay 3 video"** (8:17 sáng giờ VN hằng ngày gửi link bài, anh duyệt xong mới dựng) và **"Sửa video trong ngày"** (12:47 và 21:47 giờ VN).

> Kho này CÔNG KHAI. Tuyệt đối không ghi khóa, token, ID Google Sheet, ID dự án Supabase, workspace_id, email, số điện thoại hay dữ liệu cá nhân vào bất kỳ file nào.
> Những giá trị đó nằm trong **câu lệnh lịch / hướng dẫn dự án Claude** (riêng tư) hoặc trong **GitHub Secrets**.

## 1. Bản đồ

| Thứ | Ở đâu |
|---|---|
| Kịch bản | `kich-ban/tin-chay/<yyyy-mm-dd>-<slug>.json` (ngày = ngày ĐĂNG, giờ VN) |
| Máy dựng | `studio/tin-chay/dung_tin.py`; phong cách = dữ liệu ở `studio/kenh/tin-chay/phong-cach.json` |
| Thư viện chung | `studio/chung/giong_chu.py` (giọng Gemini/Edge, whisper, phụ đề) |
| Workflow | `.github/workflows/dung-video.yml` "Dựng video": chạy khi đẩy kịch bản lên **main** |
| Thành phẩm | nhánh `thanh-pham`: mp4 + ảnh khung `-qc3.jpg`, `-qc12.jpg`, `-qc25.jpg` + `-kich-ban.json` |
| Nơi nhận | app TOMI (Supabase, xác thực OIDC, không cần khóa) → mục **Chờ duyệt**; video lên Google Drive |
| Tiêu chuẩn QC | tab "Tiêu chuẩn QC" của Sheet Tin chay (ID trong hướng dẫn dự án). Tóm tắt ở mục 5 |

Secrets có sẵn trong kho: `TOMI_URL`, `AM_THANH_KEY`, `GEMINI_API_KEY`, `DRIVE_WEBAPP_URL`, `DRIVE_WEBAPP_TOKEN` (tùy chọn `PEXELS_API_KEY`, `PIXABAY_API_KEY`). Không cần đụng.

Quy trình của anh Phát: 3 video/ngày, giờ đăng **08:00, 12:00, 19:00**. Anh duyệt cả 3 lúc **20:00 tối hôm trước** trong app TOMI. Hiện Page FB tự đăng đang **tạm dừng** (Meta hạn chế), TikTok vào hộp nháp; anh tự đăng. Claude **không tự đăng** lên Page/TikTok.

## 2. Lô "Tin chay 3 video cho ngày mai"

> **Anh duyệt bài trước, dựng sau** (anh chốt 30/12): buổi sáng làm bước 1–4 rồi gửi anh khoảng 5 bài (link, báo, ngày, tóm tắt 2–3 câu) và **dừng chờ**. Chỉ làm bước 5–11 cho bài anh đã duyệt hoặc link anh gửi. Anh chưa trả lời thì không dựng; duyệt ít hơn 3 bài thì làm đúng số đó.

1. Clone nông kho này (`git clone --depth 1`). Kiểm tra có `studio/tin-chay/dung_tin.py`; thiếu thì dừng, báo anh.
2. Kiểm tra `kich-ban/tin-chay/<ngày mai>-*.json`: khung giờ nào đã có (bài gấp làm trước) thì chỉ làm khung còn trống.
3. Nếu có connector Google Sheets: đọc Sheet Tin chay, tab **Mẫu video**, **Nguồn theo dõi**, **Chủ đề**, **Tiêu chuẩn QC** (chỉ đọc đúng vùng cần).
4. Chọn tin theo mục 3. **Không trùng bài**: grep URL/tiêu đề bài báo trong `kich-ban/tin-chay/` trước khi chọn. Không làm 2 video từ cùng 1 bài báo.
5. Đọc bài gốc bằng WebFetch, lấy **≥4 ảnh thật khác nhau** trong bài (mẹo ở mục 4). Soát mọi tên, số liệu, ngày tháng với bài gốc.
6. Viết kịch bản cho các bài đã duyệt (mục 6), mỗi file một `gio_dang` khác nhau: `"08:00"`, `"12:00"`, `"19:00"`.
7. Đẩy các file lên **main** trong **1 commit** (commit tiếng Việt, kết thúc bằng dòng `Co-Authored-By: Claude <noreply@anthropic.com>`). Không tạo nhánh, không mở PR, không sửa file khác.
8. Chờ workflow "Dựng video" xong. Xem log (dòng "Chia câu", "QC ảnh n: WxH") và ảnh khung `-qc3/-qc12/-qc25` trên nhánh `thanh-pham`. Chạy hết bảng QC (mục 5, gồm vùng an toàn B6).
9. Video lỗi: sửa kịch bản, tăng `phien_ban`, đẩy lại cùng tên file (TOMI ghi đè cùng bài). Tối đa 2 lần, **xong trước 19:45** (anh duyệt muộn thì làm ngay khi có duyệt).
10. Nếu có Sheets: ghi các bài đã làm vào tab **Chủ đề**, trạng thái "Chờ anh duyệt", kèm link báo.
11. Báo anh 1 tin ngắn: bài nào, giờ đăng, nguồn.

Giọng Gemini free chỉ ~10 lượt/ngày: **đừng dựng thử nhiều lần**; mỗi lần đẩy lên main là tốn lượt.

## 3. Tiêu chí chọn tin (anh đã chốt)

- Chỉ **tin nóng** hoặc **câu chuyện truyền cảm hứng có giá trị cộng đồng**, từ báo chính thống, **ghi nguồn**.
- Bài **mới**: ưu tiên ≤3 ngày, tối đa **≤30 ngày** (N2). Không dùng bài cũ (bài 2024 đã bị chê).
- **Ưu tiên trong nước**. Tin nước ngoài chỉ khi là tin hot, **tối đa 1/3** video/ngày, phải có ảnh thật đúng chủ đề.
- **KHÔNG** tin chi tiết sản phẩm/thương hiệu, bài PR, sự kiện có nhà tài trợ thương hiệu (N1). Doanh nghiệp chỉ khi có câu chuyện ý nghĩa.
- **KHÔNG** đụng hay nhắc đến **động vật** (N8), kể cả thịt nuôi cấy.
- **Đa dạng chủ đề, xoay vòng** (N9): câu chuyện chay, tin ngành chay, lối sống xanh, tập thể dục, ăn uống healthy/đúng cách, sống healthy, chia sẻ kinh nghiệm, văn hóa/Phật giáo và cộng đồng (bếp 0 đồng, từ thiện), cộng thêm (17/12):
  1. **Người cao tuổi ăn chay, dồi dào sức khỏe**: nhân vật thật, bài ghi rõ họ ăn chay. Chỉ nói "nhiều rau, sống xanh" thì nhãn "Sống khỏe", không gắn chữ ăn chay.
  2. **Sự kiện mới nhất ngành chay**: hội chợ, lễ hội, ngày hội ẩm thực chay, chính sách/số liệu ngành; không bài PR.
  3. **VĐV, ca sĩ, người nổi tiếng ăn chay**: chỉ phát ngôn chính chủ trên báo chính thống, không tin đồn, không gắn sản phẩm.
- Không tích hợp Douyin (anh đã chốt).

## 4. Nguồn và mẹo lấy ảnh

- Nguồn hay dùng: Thanh Niên, VnExpress, Tuổi Trẻ, Dân trí, Đại biểu Nhân dân, VOV, Sức khỏe & Đời sống, Giác Ngộ, phatgiao.org.vn, Báo Chính phủ; nước ngoài: vegconomist, Green Queen, Reuters. Danh sách chuẩn ở tab "Nguồn theo dõi".
- **Thanh Niên** dễ nhất: WebFetch `thanhnien.vn/doi-song.htm`, `/thoi-su/dan-sinh.htm`, `/gioi-tre.htm`, `/suc-khoe.htm` ra bài mới trong ngày; phân trang `/<muc>/trang-2.htm`… Ảnh `images2.thanhnien.vn`: bỏ `thumb_w/640/` là ra bản gốc. Ảnh tên `tnw-box-...` là ô chữ nhỏ, không dùng làm cảnh.
- **VnExpress**: ảnh `vnecdn.net` phải giữ nguyên tham số `?w=..&s=..` (thiếu chữ ký → 401 trên GitHub, ảnh lỗi làm lệch chỉ số ảnh). WebFetch trang danh mục VnExpress hay ra bản cũ.
- **Dân trí**: `icdn.dantri.com.vn` bỏ `thumb_w/30/`. ĐBND (`dbnd.1cdn.vn`), VOV lấy được URL đủ. Nhân Dân/Tiền Phong/Giác Ngộ thường thiếu URL ảnh hoặc chỉ 1 ảnh → dễ trượt A1.
- Bài sức khỏe dạng giải thích hay chỉ 1–2 ảnh hoặc ảnh AI → bỏ. Chọn bài **sự kiện / nhân vật thật**.
- Cloud không curl được báo VN: đọc bằng WebFetch; nếu cần, trình duyệt trên máy anh (Claude in Chrome / trình duyệt tích hợp) chạy JS fetch trang danh mục.
- Thiếu ảnh: dùng khóa `"cat": [l, t, r, b]` (tỉ lệ 0–1) để cắt cận một phần ảnh gốc lớn. Ảnh ngang bị cắt giữa khung dọc → `cat` để khung lấy đúng nhân vật. Mỗi ảnh gốc tối đa ~3 cảnh, không lặp ảnh liền nhau.
- Ảnh quá lớn (2560px) làm mp4 > ~40MB, cầu nối Drive treo → `cat` cho ảnh còn ~920px ngang.

## 5. Tiêu chuẩn QC (tóm tắt; bản chuẩn ở tab "Tiêu chuẩn QC")

| Mã | Yêu cầu |
|---|---|
| N1 | Đúng tiêu chí chọn tin (mục 3); không PR/thương hiệu/nhà tài trợ |
| N2 | Bài ≤30 ngày; nguồn chính thống, ghi đúng báo, ngày, tác giả |
| N5 | Câu kết cố định: "Theo dõi Tin Chay để cập nhật tin tức mới nhất và những câu chuyện về ngành chay." |
| N6 | Đủ các ý chính của bài báo, không cụt |
| N7 | 150–280 từ, video 45–90 giây |
| N8 | Không đụng/nhắc động vật |
| N9 | Đa dạng chủ đề trong lô và so với các ngày gần đây |
| N10 | Rà soát kỹ thông tin TRƯỚC khi dựng (anh chốt 18/12): đếm và đối chiếu đủ mọi mục trong bài gốc (danh sách quán, người, số liệu) với tiêu đề bài; con số nói trong video/caption phải khớp số mục thật. Bài gốc lệch (vd tiêu đề 25 mà chỉ có 24) thì báo anh trước khi dựng. Bài danh sách phải làm đủ, không tự cắt bớt; quá 90 giây thì chia phần, phần trước gợi xem phần sau |
| A1 | ≥4 ảnh thật khác nhau, không lặp ảnh liền nhau; ảnh lỗi thì máy dựng dừng |
| A2 | Ảnh đúng chủ đề (không ảnh rau củ chung chung cho tin cụ thể) |
| V1 | Ảnh gốc ≥900px, không thumbnail (bài gốc chỉ có ảnh nhỏ thì đa dạng ảnh ưu tiên hơn độ nét) |
| G1 | Một tốc độ đọc mọi kiểu (máy tự chỉnh ~4,0 từ/giây) |
| G3 | Chỉ giọng Gemini flash-tts "Leda"; không tự chuyển giọng khác (máy dựng dừng nếu hết lượt) |
| P1–P3 | Phụ đề đúng lời, khớp tiếng, trong dải xanh |
| P4 | Thuyết minh khớp chữ (kiểm log "Chia câu") |
| P5 | Mỗi đoạn phụ đề là 1 cụm nghĩa liền; tên người dài kẹp giữa 2 dấu phẩy |
| B6 | Vùng an toàn Reels: không chữ/logo sát mép, tránh cột nút bên phải |
| C1 | 2 caption: `caption` (FB chi tiết, kết "Theo <báo>") + `caption_tiktok` (1–2 câu) |
| S1 | Góp ý "Sửa" phải xử lý xong trong ngày |

Mọi góp ý mới của anh phải ghi thành 1 dòng QC (hoặc bổ sung dòng cũ) **trước** khi sửa, để không tái phạm.

## 6. Định dạng kịch bản

Mẫu thật gần nhất: xem file mới nhất trong `kich-ban/tin-chay/`. Khóa:

- `title` (tiêu đề bài báo), `may_dung: "tin-chay"`, `kieu`: `"tin-nong"` hoặc `"ke-chuyen"`, `nhan` (vd "Câu chuyện chay", "Tin ngành chay", "Lối sống xanh", "Sống khỏe", "Tập thể dục", "Người nổi tiếng ăn chay").
- `tieu_de_man_hinh` + `nhan_manh` (cụm CHỮ HOA được tô vàng; chỉ tô khi nằm trọn 1 dòng).
- `nguon`: `bao`, `ngay` (dd/mm/yyyy), `tieu_de_bai`, `tac_gia`, `url`. `sources`: `[{title, publisher, author, date (yyyy-mm-dd), page}]`.
- `phat_am`: tên dễ đọc sai → cách đọc (vd `{"My": "Mi"}`, `{"QR": "kiu a"}`); phụ đề vẫn giữ chữ gốc.
- `anh`: `[{url, chu_thich: "Ảnh: <tác giả>/<báo>", ghi_chu, cat?}]`.
- `cau`: `[{anh: <chỉ số ảnh>, doc: "<câu đọc>", loai?}]`. Câu đầu `"loai": "intro"`; **chỉ câu thứ 2** có `"loai": "the-bao"` (thẻ bài báo, mở bằng "Theo báo …"); câu giữa **không** ghi `loai`; câu cuối `"loai": "outro"` = câu kết N5.
- `caption`, `caption_tiktok`, `hashtags` (luôn có `tinchay`, `tintucnganhchay`, `nganhchay`), `qc` (ghi chú đã kiểm mã nào), `phien_ban` (bắt đầu 1), `gio_dang`.
- `chuyen` (tùy chọn, từng câu): chuyển cảnh vào câu đó: `cat` (mặc định), `mo`, `truot-trai`, `truot-len`, `phong`, `loe`. Xem `THU-VIEN.md` mục 1.
- Không emoji. Câu có nhiều số/dấu phẩy dễ làm lệch phụ đề → viết gọn.
- Máy dựng tự kiểm kịch bản trước khi gọi Gemini (`studio/tin-chay/kiem_kich_ban.py`): thiếu nguồn, câu kết N5 sai, thẻ bài báo không đúng 1 câu, trùng bài báo (bài chia phần thì tên file có `phan-`), chuyển cảnh sai tên → dừng, không tốn lượt. Số từ ngoài 150–280 → chỉ cảnh báo. Kiểm trước khi đẩy: `python studio/tin-chay/kiem_kich_ban.py <file>`.

## 7. "Sửa video trong ngày"

1. Chạy câu SQL trong lịch (connector Supabase, **chỉ SELECT**): bài Tin Chay ở trạng thái nháp có `review_note` mới (anh bấm "Sửa" trong app) chưa được dựng lại. **Không có dòng → dừng ngay**, không đọc gì thêm, không báo ai.
2. Có dòng: mở kịch bản ở `script_path`, đọc góp ý `review_note`. Ghi góp ý thành dòng QC trước.
3. Sửa kịch bản (tăng `phien_ban`; nếu `gio_dang` đã qua thì dời sang khung còn trống hôm nay/ngày mai). Đẩy lại **cùng đường dẫn** → TOMI ghi đè cùng bài về Chờ duyệt.
4. Nếu phải sửa máy dựng: chỉ sửa phong cách ở `phong-cach.json` khi được; sửa code thì mở PR, CI "Kiểm tra xưởng dựng" xanh rồi mới gộp. Không ảnh hưởng kênh khác.
5. Kiểm log "Chia câu" + QC rồi báo anh 1 tin ngắn: bài nào, sửa gì, đã vào Chờ duyệt.

## 8. Bài học đã gặp

- Gemini đọc tên tiếng Việt như tiếng Anh ("My" → "Mài"): khai `phat_am`.
- Nếu ghi `the-bao` cho mọi câu thì cảnh nào cũng hiện thẻ bài báo.
- WebFetch có hạn mức: đọc ít trang, chọn tin sớm; bài chỉ 1 ảnh thì bỏ ngay.
- Đừng đánh "từ chối" bản cũ trong app trước khi dựng lại; gửi cùng `script_path` là ghi đè.
- Trước khi chọn bài nên kiểm `kich-ban/tin-chay/` trước: có thể ngày mai đã có bài gấp.
