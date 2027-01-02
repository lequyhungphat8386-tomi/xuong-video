# Thư viện Xưởng Video (tự tạo bằng `python studio/thu_vien.py`, đừng sửa tay)

Danh mục thành phần dựng video có trong kho. AI làm video: tra ở đây trước, chọn theo `id`.

## 1. Chuyển cảnh kênh Tin Chay (`studio/tin-chay/dung_tin.py`)

Khai trong kịch bản, từng câu: `"chuyen": "<kiểu>"`. Mặc định ở `studio/kenh/tin-chay/phong-cach.json` (`chuyen_canh.mac_dinh`, hiện là `cat`). Chỉ vùng ảnh chuyển, nguồn/logo/phụ đề đứng yên.

| Kiểu | Hiệu ứng |
|---|---|
| `cat` | cắt thẳng |
| `mo` | mờ dần sang ảnh mới |
| `truot-trai` | ảnh mới trượt từ phải sang |
| `truot-len` | ảnh mới trượt từ dưới lên |
| `phong` | phóng to ảnh cũ rồi hòa sang ảnh mới |
| `loe` | lóe trắng rồi hiện ảnh mới |

## 2. Khối hoạt ảnh HyperFrames (203 khối, Apache-2.0)

File `studio/engine/hf/<id>/index.html`. Dùng trong máy dựng HTML (`studio/engine`) dạng cảnh `{type:'hf', block:'<id>', t0, t1, texts:{i: 'chữ'}}`. Cột "Chữ" là số ô chữ thay được.

### Sản phẩm & demo app (35)

| id | Mô tả | Giây | Khung | Chữ |
|---|---|---|---|---|
| `app-showcase` | 3 điện thoại giới thiệu app | 5.5 | full | 16 |
| `browser-device-stage` | Khung trình duyệt / app | 5 | full | 0 |
| `camera-rig-depth-stack` | Chồng thẻ chiều sâu | 5 | full | 2 |
| `constellation-hub` | Sơ đồ tính năng sáng dần | 4.5 | full | 0 |
| `cuboid-carousel` | Băng chuyền khối hộp | 6.67 | full | 1 |
| `cursor-drag-drop` | Con trỏ kéo thả thẻ | 3.6 | full | 8 |
| `cursor-zoom-follow` | Quay màn hình tự zoom | 5.8 | over | 8 |
| `device-frame-stage` | Khung điện thoại / máy tính bảng | 5 | over | 0 |
| `exploded-stack` | Tách lớp sản phẩm 3D | 5 | full | 0 |
| `filmed-screen` | Quay lại từ màn hình | 8 | full | 3 |
| `gesture-tap` | Chạm nút trên điện thoại | 3 | full | 3 |
| `glass-hero` | Khối kính + tiêu đề lớn | 5 | full | 0 |
| `grid-card-assemble` | Lưới thẻ tính năng | 4.5 | full | 0 |
| `mk-placeholder-grid` | Lưới ảnh 2–6 ô | 8 | over | 0 |
| `modal-morph` | Thẻ nhỏ mở thành bảng | 4 | full | 2 |
| `multi-device-splay` | Điện thoại + tablet + laptop | 4.5 | full | 0 |
| `onboarding-stepper-flow` | Các bước hướng dẫn | 5 | full | 4 |
| `orbit-card` | Thẻ tính năng bay quanh | 10 | full | 1 |
| `pan-stations` | Lia qua các tính năng | 4 | full | 0 |
| `parallax-device-dive` | Lao vào màn hình điện thoại | 4.5 | over | 8 |
| `perspective-marquee` | Dải chữ chạy 3D | 5 | full | 4 |
| `press-ripple` | Con trỏ bấm nút | 2.4 | full | 0 |
| `product-turntable` | Sản phẩm xoay 360° | 6 | full | 0 |
| `radial-surround` | Tính năng bao quanh sản phẩm | 5 | full | 0 |
| `screen-flow-carousel` | Dải màn hình app | 5 | full | 0 |
| `settings-toggle-flow` | Bật tắt cài đặt | 5 | full | 6 |
| `signup-flow` | Màn đăng ký tài khoản | 5 | full | 6 |
| `split-tilt-cards` | Hai thẻ đối xứng | 4.5 | full | 0 |
| `spotlight-card` | Thẻ có đèn rọi | 5 | full | 2 |
| `spring-stack-shuffle` | Xáo chồng thẻ | 4 | over | 5 |
| `stagger-cascade` | Lưới ô hiện lần lượt | 4 | full | 0 |
| `sticky-mock-swap` | Đổi trạng thái màn hình app | 6 | full | 0 |
| `tilt-card` | Thẻ nghiêng 3D | 5 | full | 2 |
| `ui-3d-reveal` | Giao diện lật 3D | 13 | full | 16 |
| `ui-focus-zoom` | Zoom vào giao diện | 4.5 | full | 0 |

### Số liệu & biểu đồ (21)

| id | Mô tả | Giây | Khung | Chữ |
|---|---|---|---|---|
| `animated-bar-chart` | Thẻ biểu đồ cột | 5 | full | 10 |
| `apple-money-count` | Đếm tiền tăng vọt | 5 | full | 1 |
| `bar-chart-race` | Đua top bảng xếp hạng | 12 | full | 5 |
| `chart-story` | Biểu đồ kể chuyện | 5 | full | 0 |
| `conic-progress-ring` | Vòng tiến độ | 4 | over | 0 |
| `count-up` | Đếm số | 3 | full | 0 |
| `data-chart` | Biểu đồ cột + đường | 15 | full | 5 |
| `decline-chart` | Biểu đồ đi xuống | 4 | full | 0 |
| `flowchart` | Sơ đồ quyết định | 12 | full | 8 |
| `flowchart-vertical` | Sơ đồ quyết định dọc | 12 | full | 8 |
| `hw-pipeline` | Quy trình vẽ tay | 7 | over | 0 |
| `mk-line-graph` | Đồ thị đường tăng trưởng | 7 | over | 0 |
| `mk-progress-stat` | Con số lớn + thanh tiến độ | 7 | over | 0 |
| `number-pop-in` | Số bật lên | 5 | full | 0 |
| `number-wheel` | Số cuộn bánh xe | 5 | full | 1 |
| `pull-back-reveal` | Lùi camera lộ số liệu | 4.5 | full | 6 |
| `slot-machine-roll` | Số quay kiểu máy xèng | 5 | full | 1 |
| `split-flap-board` | Bảng lật chữ sân bay | 3.5 | full | 0 |
| `state-chip-rail` | Dải trạng thái | 5 | full | 0 |
| `ticker-takeover` | Quay chọn từ khoá | 4.5 | full | 1 |
| `world-map` | Bản đồ thế giới | 14 | full | 5 |

### Niềm tin & chốt đơn (31)

| id | Mô tả | Giây | Khung | Chữ |
|---|---|---|---|---|
| `ai-answer-rank` | Thương hiệu lên top AI | 9 | full | 8 |
| `avatar-cloud` | Cộng đồng người dùng | 5 | full | 1 |
| `avatar-group-hover` | Nhóm avatar | 5 | full | 0 |
| `badge-pop` | Huy hiệu bật | 5 | full | 0 |
| `before-after-wipe` | Quét trước / sau | 4 | full | 0 |
| `chat-message` | Một tin nhắn đến | 12 | full | 8 |
| `chat-thread` | Khung chat | 12 | full | 7 |
| `comparison-split` | So sánh trước / sau | 4 | over | 0 |
| `confetti` | Pháo giấy ăn mừng | 5 | full | 2 |
| `cta-close` | Câu kêu gọi lớn | 3.5 | full | 0 |
| `cta-lockup` | Kết video + nút hành động | 4 | full | 0 |
| `logo-wall` | Tường logo khách hàng | 5 | full | 1 |
| `marker-checklist-card` | Thẻ checklist viết tay | 4.5 | full | 8 |
| `message-thread-reveal` | Tin nhắn khách hàng (dọc) | 25.767 | full | 8 |
| `mk-specs-list` | Danh sách thông số | 8 | over | 0 |
| `native-notification-pop` | Thông báo có đơn mới | 3 | full | 0 |
| `notes-reveal` | Ghi chú tâm sự (dọc) | 24.85 | full | 8 |
| `notification-cascade` | Thông báo dồn dập (dọc) | 14 | full | 8 |
| `notification-pileup` | Thông báo tới tấp | 8 | over | 0 |
| `notification-stack` | Chồng thông báo | 4 | full | 0 |
| `share-sheet-carousel` | Chia sẻ lên mạng (dọc) | 7.233 | full | 5 |
| `social-proof-card` | 5 sao + lượt tải | 4 | full | 7 |
| `spring-pop` | Nhãn nảy | 2 | full | 0 |
| `star-rating-fill` | Chấm sao | 4 | full | 1 |
| `store-badge-lockup` | Tải app trên 2 kho | 4 | full | 4 |
| `success-check` | Dấu tích thành công | 5 | full | 0 |
| `testimonial-card` | Khách hàng nói gì | 4 | full | 1 |
| `testimonial-proof-card` | Thẻ đánh giá + số liệu | 4.5 | full | 0 |
| `trust-strip` | Dải logo đối tác | 3.5 | full | 0 |
| `typing-indicator` | Đang soạn tin… | 4.5 | full | 7 |
| `yt-comment-card` | Bình luận hiện dần | 8 | over | 0 |

### Logo & tiêu đề động (51)

| id | Mô tả | Giây | Khung | Chữ |
|---|---|---|---|---|
| `blur-out-up` | Chữ bay lên mờ dần | 5 | full | 3 |
| `bottom-up-letters` | Chữ mọc từ dưới | 4 | full | 1 |
| `canopy-part-title` | Lá rẽ lộ tiêu đề | 12 | full | 1 |
| `char-slam-explode` | Chữ bay về đập | 3.5 | full | 0 |
| `extruded-logo` | Chữ khối 3D lật | 5 | full | 0 |
| `focus-blur-resolve` | Lấy nét chữ | 5 | full | 2 |
| `glass-shard-title` | Mảnh kính ghép chữ | 12.16 | full | 1 |
| `gloss-sweep` | Thẻ bóng loáng | 2.5 | full | 0 |
| `headline-slam` | Tiêu đề đập mạnh | 3.5 | full | 0 |
| `hw-title` | Tiêu đề viết tay | 6 | over | 0 |
| `hw-write-title` | Viết tay từng nét | 6 | over | 0 |
| `inline-highlight` | Tô nền chữ | 4 | full | 1 |
| `kinetic-center-build` | Câu dồn từ phải | 2 | over | 0 |
| `kinetic-type-swap` | Đổi một từ trong câu | 4 | full | 0 |
| `line-swap` | Đổi dòng | 3.5 | over | 0 |
| `logo-brand-close` | Logo chạy từng chữ | 4 | full | 0 |
| `logo-sting` | Logo đập vào | 2.2 | full | 0 |
| `marker-highlight` | Bút dạ quang | 3.5 | over | 0 |
| `matrix-decode` | Chữ ma trận | 5 | full | 1 |
| `mk-callout-highlight` | Câu nhấn từng từ | 8 | over | 0 |
| `morph-text` | Chữ biến hình | 15 | over | 5 |
| `particle-text-dissolve` | Chữ từ hạt bụi | 4 | full | 0 |
| `per-word-crossfade` | Từng từ hiện êm | 5 | full | 8 |
| `per-word-rise` | Từng từ nổi lên | 3.5 | full | 0 |
| `push-in` | Đẩy camera vào tiêu đề | 4 | full | 0 |
| `rgb-glitch-text` | Chữ nhiễu RGB | 5 | full | 2 |
| `scan-band` | Dải quét qua logo | 3.5 | full | 0 |
| `scramble-reveal` | Chữ giải mã | 3 | full | 0 |
| `shared-axis-y` | Đổi từ theo trục dọc | 5 | full | 4 |
| `soft-blur-in` | Mờ sang rõ | 5 | full | 3 |
| `staggered-fade-up` | Từng từ trượt lên | 5 | full | 8 |
| `stitched-text-draw` | Chữ khâu chỉ | 4 | full | 0 |
| `streaming-text` | Chữ AI trả lời | 5.5 | full | 8 |
| `strikethrough-replace` | Gạch chữ cũ, thay chữ mới | 5 | full | 2 |
| `text-match-cut` | Chữ biến thành chữ | 3 | over | 0 |
| `text-shimmer` | Ánh sáng lướt chữ | 3 | full | 0 |
| `text-stagger` | Chữ so le | 5 | full | 5 |
| `text-state-swap` | Đổi chữ mờ | 5 | full | 3 |
| `texture-mask-text` | Chữ hoạ tiết | 5 | full | 2 |
| `titlecard-calm` | Tiêu đề tối giản | 4 | full | 0 |
| `titlecard-lockup` | Thẻ tiêu đề tinh tế | 4 | full | 0 |
| `top-down-letters` | Chữ rơi bậc thang | 5 | full | 0 |
| `tracking-in` | Chữ giãn khoảng cao cấp | 4 | full | 2 |
| `typed-prompt` | Gõ câu lệnh | 4 | full | 0 |
| `typewriter` | Máy đánh chữ | 5 | full | 1 |
| `variable-font-flex` | Chữ co giãn | 3.5 | full | 0 |
| `vfx-text-cursor` | Chữ hiện + tia sáng | 8 | full | 4 |
| `weight-wave` | Sóng độ đậm chữ | 6 | full | 0 |
| `wireframe-portal-title` | Cổng không gian | 8 | full | 1 |
| `wordmark-tiles` | Logo từ nhiễu màu | 6.5 | full | 0 |
| `yt-prism-title` | Tiêu đề lăng kính | 6 | over | 0 |

### Tên & chức danh (13)

| id | Mô tả | Giây | Khung | Chữ |
|---|---|---|---|---|
| `lower-third-bild` | Thanh tin tức | 8 | over | 0 |
| `lt-accent-underline` | Tên + gạch nhấn | 4.8 | over | 2 |
| `lt-bold-block` | Khối tối mạnh | 4.8 | over | 2 |
| `lt-clean-bar` | Thẻ trắng tối giản | 4.8 | over | 2 |
| `lt-color-block` | Khối màu nảy | 4.8 | over | 2 |
| `lt-dark-card` | Thẻ than gạch chân | 4.8 | over | 2 |
| `lt-kicker-name` | Nhãn nhỏ + tên lớn | 4.8 | over | 2 |
| `lt-mask-reveal` | Quét màu lộ tên | 4.8 | over | 2 |
| `lt-neon-border` | Viền neon chạy | 4.8 | over | 2 |
| `lt-side-rule` | Vạch dọc + tên | 4.8 | over | 2 |
| `lt-soft-pill` | Viên thuốc trắng | 4.8 | over | 2 |
| `lt-stack-bars` | Hai thanh xếp chồng | 4.8 | over | 2 |
| `news-ticker` | Dải tin chạy | 7 | over | 7 |

### Chú thích & con trỏ (18)

| id | Mô tả | Giây | Khung | Chữ |
|---|---|---|---|---|
| `agent-cursor` | AI tự thao tác | 4.8 | full | 8 |
| `arc-motion-path` | Nhãn bay theo cung | 5 | full | 1 |
| `cursor-annotate` | Bút vẽ chú thích | 3.3 | full | 8 |
| `dart-cursor` | Mũi tên lao tới | 3.6 | full | 8 |
| `hw-arrow` | Mũi tên vẽ tay | 4 | full | 3 |
| `hw-box-label` | Khung chữ vẽ tay | 6 | full | 0 |
| `hw-callout-circle` | Khoanh tròn vẽ tay | 6 | full | 1 |
| `hw-frame` | Khung ảnh vẽ tay | 8 | full | 0 |
| `hw-path-text` | Chữ chạy theo đường | 6 | over | 0 |
| `hw-text-cloud` | Bong bóng thoại vẽ tay | 6 | over | 0 |
| `hw-underline` | Gạch chân nguệch ngoạc | 4 | full | 3 |
| `multiplayer-cursors` | Nhiều con trỏ cộng tác | 6 | over | 0 |
| `outline-draw` | Viền khoanh vùng | 4 | full | 0 |
| `oversized-cursor` | Con trỏ khổng lồ | 2.6 | full | 8 |
| `tracing-beam` | Tia sáng nối phần tử | 4.5 | full | 6 |
| `vox-annotate` | Chú thích kiểu Vox | 4 | over | 0 |
| `yt-circle-pointer` | Khoanh + đếm ngược | 5 | full | 2 |
| `yt-feather-highlight` | Làm tối, rọi một vùng | 5 | full | 0 |

### Chuyển cảnh phủ (18)

| id | Mô tả | Giây | Khung | Chữ |
|---|---|---|---|---|
| `chromatic-aberration-wipe` | Quét lệch màu | 5 | full | 2 |
| `curtain-reveal` | Mở rèm sân khấu | 2.4 | full | 1 |
| `directional-wipe` | Đẩy panel | 5 | full | 2 |
| `fade-through` | Mờ qua trắng | 5 | full | 5 |
| `grid-pixelate-wipe` | Vỡ ô vuông | 8 | full | 4 |
| `halftone-dissolve` | Tan chấm bi | 3.5 | full | 0 |
| `hw-scribble-transition` | Nguệch ngoạc phủ màn | 2.2 | full | 0 |
| `ink-bleed-reveal` | Mực loang | 4 | full | 0 |
| `iris-reveal` | Mở tròn | 3.5 | full | 0 |
| `match-cut` | Cắt khớp hình tròn | 4 | full | 1 |
| `mk-clone-wall-transition` | Tường chữ phủ màn | 2.4 | full | 0 |
| `page-slide` | Trượt trang | 5 | full | 2 |
| `paper-collage-reveal` | Cắt dán giấy | 2.6 | full | 1 |
| `parallax-unzoom` | Thu toàn màn về thẻ | 6 | over | 2 |
| `parallax-zoom` | Phóng thẻ ra toàn màn | 6 | over | 2 |
| `torn-paper-rip` | Xé giấy | 2.4 | full | 2 |
| `whip-pan-cut` | Lia máy nhanh | 1.2 | full | 0 |
| `zoom-through-transition` | Zoom xuyên thẻ | 5 | full | 2 |

### Nền & lớp phủ (16)

| id | Mô tả | Giây | Khung | Chữ |
|---|---|---|---|---|
| `aurora-drift` | Nền cực quang | 4 | full | 0 |
| `beat-accent` | Nháy theo nhịp | 4 | full | 0 |
| `beat-pulse-background` | Nền đập theo nhạc | 5 | full | 0 |
| `cosmic-orb` | Quả cầu vũ trụ | 10 | full | 0 |
| `dynamic-grid` | Nền lưới SaaS | 6 | full | 2 |
| `grain-field` | Nền chấm hạt | 5 | full | 0 |
| `halftone-field` | Nền chấm bi ánh sáng | 10 | full | 0 |
| `light-sweep-pass` | Đèn quét ngang | 4 | full | 0 |
| `mesh-gradient-bg` | Nền lưới gradient | 5 | full | 2 |
| `mk-background` | Nền loang mềm | 10 | full | 0 |
| `oscilloscope-trace` | Sóng dao động | 6 | full | 7 |
| `spiral-galaxy` | Thiên hà xoắn | 10 | full | 0 |
| `telemetry-hud` | Khung HUD kỹ thuật | 4.5 | full | 0 |
| `vfx-anamorphic-flare` | Đèn lóa điện ảnh | 10 | full | 0 |
| `vignette` | Tối viền điện ảnh | 5 | full | 1 |
| `yt-lcd-background` | Nền giấy màn LCD | 10 | full | 0 |

## 3. Bộ phong cách (packs) của máy dựng HTML

File `studio/engine/packs/*.js`. Mỗi mục là một loại cảnh (`type`) dùng được trong timeline.

### core.js: Slate grid (Claude edit) / Bubble hướng dẫn (3 mã lệnh) / AI Hype Cam (ngang 16:9) / Cơ bản (ảnh, chữ, emoji) (44 loại cảnh)

- `frame_grid`: Khung video lưới
- `led_text`: Chữ LED
- `neon_text`: Chữ neon
- `logo_row`: Hàng logo
- `media_card`: Thẻ media
- `diagram`: Sơ đồ
- `title_card`: Thẻ kết
- `hook_card`: Thẻ mở đầu
- `spotlight`: Spotlight
- `bubble_screen`: Bubble + màn hình
- `icon_tap`: Logo + tay bấm
- `sticker`: Sticker
- `follow_cta`: Nút Follow + từ khoá
- `text`: Chữ tự do
- `slam_bg`: Nền slam
- `hud`: HUD khoá mặt
- `kinetic`: Chữ kinetic
- `counter`: Bộ đếm số
- `stickers`: Sticker
- `waveform_strip`: Dải sóng âm
- `flash_ring`: Vòng flash
- `mega`: Chữ siêu to
- `question_marks`: Dấu hỏi bay
- `pill`: Nhãn pill
- `ui_showcase`: UI showcase
- `light_leak`: Light leak
- `ring`: Vòng sáng
- `compare_bar`: Thanh so sánh
- `iris`: Iris
- `checklist_panel`: Checklist
- `prompt_box`: Ô prompt
- `stamp`: Con dấu
- `orbit`: Chữ quay quanh đầu
- `mood`: Đổi mood
- `mosaic`: Mosaic b-roll
- `mosaic_wall`: Tường mosaic
- `step_cards`: Thẻ các bước
- `black`: Màn đen
- `end_card`: End card
- `photo`: Ảnh / clip toàn màn
- `photo`: Ảnh / clip dạng thẻ
- `text`: Chữ tự do
- `emoji_pop`: Emoji bật lên
- `media_card`: B-roll động trong thẻ

### explain.js: Giải thích trực quan (5 kiểu) (27 loại cảnh)

- `ex_os_phone`: OS · Người trong điện thoại
- `ex_os_notifs`: OS · Chồng thông báo
- `ex_os_toggle`: OS · Thẻ cài đặt bật/tắt
- `ex_os_ring`: OS · Vòng % / pin cạnh đầu
- `ex_os_select`: OS · Khung chọn đỏ + con trỏ
- `ex_os_pen`: OS · Bút ký chữ tay
- `ex_pp_hook`: Trang SP · Mở đầu thẻ + tiêu đề
- `ex_pp_page`: Trang SP · Trang trắng nét mảnh
- `ex_pp_split`: Trang SP · Chia đôi giao diện
- `ex_pp_gallery`: Trang SP · Bộ sưu tập hình vẽ
- `ex_stan_hook`: Màn hình · Mở đầu icon + tiêu đề dải
- `ex_stan_screen`: Màn hình · Dải màn hình sau đầu
- `ex_stan_screen`: Màn hình · Dải chat gõ lệnh
- `ex_stan_step`: Màn hình · Nhãn [Bước n]
- `ex_stan_diagram`: Màn hình · Sơ đồ cách hoạt động
- `ex_stan_cta`: Màn hình · CTA bình luận từ khoá
- `ex_deck_numeral`: Thẻ bước · Số nghiêng khổng lồ
- `ex_deck_card`: Thẻ bước · Thẻ chữ xanh navy
- `ex_deck_card`: Thẻ bước · Trang chữ trắng
- `ex_deck_behind`: Thẻ bước · Chữ to sau đầu
- `ex_deck_behind`: Thẻ bước · Chữ chuyển màu chốt
- `ex_deck_counter`: Thẻ bước · Bộ đếm số
- `ex_deck_title`: Thẻ bước · Tiêu đề lời hứa
- `ex_board_split`: Bảng vẽ · Chia đôi bảng + người
- `ex_board_draw`: Bảng vẽ · Hình vẽ tay + nhãn
- `ex_board_list`: Bảng vẽ · Danh sách viết tay
- `ex_board_hook`: Bảng vẽ · Viên chữ mở đầu

### kinetic.js: Kinetic b-roll / short-form (10 loại cảnh)

- `kinetic_words`: Chữ xếp tầng (nền đen cung đỏ)
- `kinetic_slam`: Số lớn đập vào
- `kinetic_diamonds`: Hai hình thoi đối lập
- `kinetic_portrait`: Thẻ chân dung / thương hiệu
- `kinetic_broll`: B-roll + từ khoá
- `kinetic_zoomcut`: Zoom-cut nhấn mạnh
- `kinetic_emoji`: Emoji bung
- `kinetic_hook`: Tiêu đề hook
- `kinetic_progress`: Thanh tiến trình
- `kinetic_cta`: CTA Follow

### news.js: Bản tin thời sự (8 loại cảnh)

- `news_intro`: Ident mở đầu (2 s)
- `news_live`: Badge TRỰC TIẾP + giờ
- `news_lowerthird`: Lower-third tên + chức danh
- `news_breaking`: Banner TIN NÓNG
- `news_headline`: Thẻ tiêu đề
- `news_map`: Bản đồ địa điểm
- `news_quote`: Trích dẫn
- `news_ticker`: Ticker chạy chữ

### review.js: Review sản phẩm (11 loại cảnh)

- `rv_product`: Sản phẩm (hero)
- `rv_score`: Điểm tổng (vòng)
- `rv_proscons`: Ưu / Nhược
- `rv_specs_vs`: So sánh A vs B
- `rv_bars`: Biểu đồ test
- `rv_verdict`: Con dấu kết luận
- `rv_price_compare`: So giá các sàn
- `rv_unbox`: Trong hộp có
- `rv_coupon`: Mã giảm giá
- `rv_rating_bar`: Điểm chi tiết
- `rv_callout`: Chú thích chỉ điểm

### share.js: Chia sẻ / kể chuyện (12 loại cảnh)

- `sh_quote`: Thẻ trích dẫn
- `sh_stat`: Con số lớn
- `sh_list`: Danh sách bài học
- `sh_timeline`: Dòng thời gian
- `sh_comment`: Trả lời bình luận
- `sh_poll`: Bình chọn A/B
- `sh_chapter`: Chương / phần
- `sh_lesson`: Thẻ bài học
- `sh_source`: Sách / nguồn
- `sh_memory`: Ảnh kỷ niệm
- `sh_cta`: Lưu lại & chia sẻ
- `sh_grade`: Màu phim ấm (cả video)

### topn.js: Top N / đếm ngược (7 loại cảnh)

- `top_title`: Thẻ mở đầu TOP N
- `top_number`: Số hạng đập vào
- `top_item`: Thẻ mục (ảnh + lý do)
- `top_progress`: Thang hạng bên cạnh
- `top_podium`: Bục vinh quang #1
- `top_recap`: Tổng kết danh sách
- `top_badge`: Huy hiệu góc

## 4. B-roll đồ họa dựng sẵn (9080 mẫu)

File `studio/assets/broll/catalog.json` (tìm theo `tags`). Kiểu: `icon_hero` (780), `emoji_burst` (532), `sunburst` (500), `rings` (392), `typewriter` (384), `quote_card` (380), `counter_big` (344), `star_rating` (332), `bar_chart` (312), `price_tag` (280), `line_chart` (260), `pie` (240), `calendar` (196), `checklist` (192), `gift_box` (188), `countdown` (180), `likes` (164), `trophy` (164), `phone_feed` (156), `timeline_steps` (152), `progress` (148), `glitch_text` (144), `starfield` (144), `browser` (144), `shopping_cart` (136), `globe` (132), `code_rain` (116), `neural` (116), `clock` (116), `wave_lines` (108), `search` (108), `particles` (104), `spotlight` (100), `food_steam` (100), `rocket` (96), `matrix` (96), `money_rain` (92), `versus` (88), `map_pins` (84), `orbit_icons` (84), `blobs` (84), `heartbeat` (80), `gauge` (76), `hex_grid` (68), `grid_tunnel` (68), `house_build` (68), `book_open` (60), `notifications` (48), `plane_route` (44), `files` (40), `chat` (24), `equalizer` (24), `kpi` (8), `ticker` (4).

Chủ đề (308): 100-phan-tram, 30-ngay, ai, ai-anh, ai-giong-noi, ai-video, am-nhac, am-nhac-song, am-thuc, an-sach, an-toan, an-uong, an-vat, app, background, ban-be, ban-giao, ban-hang-online, bang-chung, banh-mi, banh-ngot, bao-cao, bao-duong-xe, bao-hanh, bao-hiem, bao-mat, bat-ngo, ben-vung, benh-vien, bep-gia-dinh, best-seller, bi-kip, bi-mat, bi-quyet, bien, biet-on, binh-luan, black-friday, boi-loi, bong-da, buon, ca-nhan, ca-phe, cafe-sang, cam-dong, cam-on, cam-trai, can-ho, canh-bao, cau-hoi, cau-long, cham-soc-nam, chan-nuoi, chat-luong, chat-luong-cao, chatgpt, chay, chay-bo, check-in, chi-tieu, chong-nang, chot-sale, chu-shop, chung-chi, chung-khoan, chuoi-cua-hang, chuyen-doi-so, chuyen-gia, cloud, com, combo, cong-dong, cong-nghe-moi, content, crypto, cuoi-hoi, dac-san, dang-ky, dao-dao, dao-tao-noi-bo, dat-lich, dat-nen, dat-truoc, dau-bep, dau-tu, day-con, de-dang, deadline, dem-nguoc, dich-vu-tai-nha, dinh-duong, do-gia-dung, doanh-nghiep, doanh-thu, doc-sach, doi-moi, doi-tac, doi-thu, doi-tra, don-dep, don-hang, dong-goi, dong-luc, du-lich, du-lich-nuoc-ngoai, du-lich-tam-linh, du-lieu, edit-video, email, facebook, flash-sale, follower, freelancer, freeship, game, gia-ca, gia-dinh, gia-re, gia-si, giac-ngu, giai-thuong, giam-can, giao-do-an, giao-hang, giay-dep, gio-hang, gym, hai-huoc, hai-san, hang-chinh-hang, hanh-trinh, hieu-ung, hoc-bong, hoc-online, hoc-tap, hop, hop-dong, ke-hoach, ke-toan, ket-luan, ket-noi, khach-hang, khach-hang-tiem-nang, khach-quen, khach-san, khai-truong, khoa-hoc, khoi-nghiep, khuyen-mai, kich-ban, kien-nhan, kol, kpi, ky-nang, lam-dep, lam-viec, lanh-dao, lap-trinh, lap-trinh-cho-tre, lau-nuong, le-hoi, lich-trinh, link, livestream, lo-lang, loi-nhuan, lua-chon, luat, luong, luot-xem, mam-non, marketing, mat, me-bau, menu, mien-phi, moi-truong, mon-an, mua-dong, mua-he, muc-tieu, mun, nail, nang-suat, nau-an, ngoai-ngu, ngu-ngon, nguoi-gia, nha-dat, nha-hang, nha-may, nha-pho, nhan-su, nhanh-chong, nhieu, no, noi-so, noi-that, nong-nghiep, nui, nuoc, nuoc-hoa, o-to, on-tap, pet, phan-no, phat-trien, pheu-ban-hang, phim, pho, phoi-do, phong-thuy, phu-de, phu-huynh, phuc-hoi, phuot, podcast, prompt, qua-tang, quang-cao, quay-phim, quy-du-phong, quy-trinh, ra-mat, rang-mieng, review-that, robot, ruou-bia, sai-lam, san-may, san-pham, san-thuong-mai, seo, sinh-nhat, skincare, so-sanh-gia, spa, su-hai-long, su-kien, sua-chua, suc-khoe, tai-chinh, tam-ly, tap-trung, tet, thanh-cong, thanh-toan, that-bai, the-thao, thi-cu, thi-truong, thien, thoi-gian, thoi-quen, thoi-trang, thu-cung, thu-nhap-thu-dong, thue-nha, thumbnail, thuoc, thuong-hieu, tien-ich, tieng-anh, tiet-kiem-dien, tiet-kiem-thoi-gian, tiet-kiem-tien, tiktok, tim-mach, tin-tuc, tinh-yeu, toan, toc, top, tour, tra-sua, trai-cay, trang-diem, tre-em, tri-thuc, trieu-phu, trung-thu, truoc-sau, tu-dong-hoa, tu-duy, tu-hao, tu-tin, tu-van, tuong-tac, tuyen-dung, uy-tin, valentine, van-hoa-cong-ty, van-tai, vang, vay-mua-nha, ve-may-bay, view-dep, viral, visa, voucher, vui-ve, website, xay-nha, xe-dien, xuat-khau, y-tuong, yoga, youtube

## 5. Chữ, emoji, nhạc, âm thanh

- Phông (`studio/assets/fonts`, OFL): BeVietnamPro-Bold.ttf, BeVietnamPro-ExtraBold.ttf, BeVietnamPro-Medium.ttf, BeVietnamPro-Regular.ttf, BeVietnamPro-SemiBold.ttf, Oswald-VF.ttf, PlayfairDisplay-Italic.ttf
- Emoji Fluent: 1525 biểu tượng (`studio/assets/emoji/index.json`, tìm theo `kw`)
- Nhạc nền: trong `ma-hoa/am-thanh.tar.gz.enc` (mã hóa, chỉ mở trên GitHub Actions). Tên theo tâm trạng: tech, corporate_upbeat, happy, hype, inspire, lofi, mellow, suspense, epic, acoustic_warm, real_estate_luxury, news_bg, piano_minimal. Tin Chay chọn nhạc ở `phong-cach.json` (`am_thanh.nhac_theo_kieu`) hoặc `"nhac"` trong kịch bản.
- SFX: tự tổng hợp bằng `studio/scripts/gen_sfx.py`, tự chèn theo nhịp bằng `studio/scripts/auto_sfx.py`.
