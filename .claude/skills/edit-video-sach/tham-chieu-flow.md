# Tạo cảnh AI bằng Google Flow (thêm 30/12/2026)

Đọc file này khi video cần cảnh AI. Ảnh tạo bằng Nano Banana, video tạo bằng Veo 3.1 Lite hoặc Omni 1.2 Flash, qua các tool `flow_*` (flow-mcp). Tên tool trong phiên có thể có tiền tố `mcp__flow__`; chưa thấy thì tìm bằng ToolSearch.

## Khi nào dùng
- Lệnh có dòng `Cảnh AI: có` (hoặc người dùng nói tạo ảnh / Flow / Veo) → làm theo file này.
- Kịch bản có nhân vật và lời thoại diễn → các cảnh diễn làm bằng AI.
- Câu thiếu clip → đưa thành lựa chọn (c) trong Gói duyệt; không tự tạo.
- Không nằm trong ba trường hợp trên → cắt ghép clip có sẵn như thường.

**Cảnh KHÔNG làm bằng AI:** bìa, trang sách, công thức, chữ cần đọc được, tay lật sổ → dùng `thu-vien\<ma>` hoặc trang lấy từ file sách. Chữ trên hình thêm lúc dựng, không để AI vẽ.

## Quy tắc bắt buộc
1. **Không tiêu credit khi chưa được đồng ý.** Trước mỗi đợt tạo video: báo số clip, model, tổng credit, credit còn lại; người dùng đồng ý mới chạy. Áp dụng cả khi lệnh đã đủ phong cách + Hook + Nhạc nền. Làm lại clip lỗi cũng tốn credit → hỏi, trừ khi người dùng đã cho sẵn mức trần.
2. **Duyệt ảnh trước, làm video sau.** Ảnh 0 credit nên sửa đến khi ưng rồi mới tạo video.
3. **Nhân vật tạo từ mô tả**, không từ ảnh người thật (Flow có thể từ chối làm video, và không được đặt người thật vào cảnh họ không có).
4. Không trình bày nhân vật AI như khách hàng thật, không làm phản hồi giả, không cảnh "trước điểm kém, sau điểm 10". Tuân thủ "Không được nói".
5. Đăng nhập, mua thêm credit, đồng ý điều khoản: người dùng tự làm.

## Các bước

### 1. Kiểm tra Flow
`flow_status`. Có `hint` → báo người dùng việc cần làm. Đã đăng nhập mà chưa mở dự án: dự án của video này đã có thì nhờ người dùng mở nó; chưa có thì `flow_new_project` (title = `<ma>_<so>`). Gọi lại `flow_status` để lấy số credit. Nhân vật thuộc về từng dự án Flow; dự án mới thì phải tạo lại từ ảnh đã lưu.
Không có tool `flow_*` hoặc Flow không chạy được → **làm thủ công**: viết `prompt-canh-AI.md` (bước 2) để người dùng dán vào Flow và đặt tên file theo số clip, rồi dừng chờ.

**Lỗi `Settings trigger`:** công cụ flow-mcp cũ hơn giao diện Flow. Thử một ảnh trước; gặp lỗi này thì không thử lặp lại. Vào thư mục đã cài flow-mcp, `git fetch` xem có bản mới; người dùng đồng ý mới cập nhật (`git merge --ff-only origin/main`, `npm install`, `npm run build`), rồi nhờ người dùng thoát hẳn và mở lại ứng dụng Claude. Phiên Claude mở trước đó vẫn giữ bản cũ và điều khiển Flow, nên chỉ kết nối lại một phiên là chưa đủ.

**Số credit đọc được có thể sai** (báo 0 dù tài khoản còn): nhờ người dùng xem trực tiếp trên Flow.

### 2. Chia cảnh và viết `prompt-canh-AI.md`
Gồm Phần 1 ảnh gốc (nhân vật, bối cảnh) và Phần 2 từng clip: Đính kèm + prompt Ảnh + prompt Video. Mẫu prompt Video:
```text
Medium close-up, eye level. <full character description>, <one clear action>. Setting: <full place description>.
0.2-3.7 s: the <character>, <expression>, says: "<câu thoại tiếng Việt>"
3.7-5.0 s: nobody speaks; <small closing action>.
Static camera. One continuous shot.
Spoken language: Vietnamese, Northern accent. The line is spoken once, exactly as written; anyone else keeps their lips closed.
Sound: <quiet ambience>. No background music. Clean picture free of captions.
Realistic live-action, vertical 9:16, natural skin texture, soft warm light.
```
- Mỗi clip một hành động rõ, có đầu có cuối, một cú máy, một người nói. Dài bằng câu lời đọc + chừa 0.5–1s mỗi đầu để cắt (vẫn theo nhịp chậm ≥2.5s).
- Prompt tiếng Anh: chủ thể + hành động → cỡ cảnh, máy → bối cảnh → phong cách → ánh sáng → âm thanh. Nhắc lại đủ mô tả nhân vật và bối cảnh Việt Nam ở mọi clip.
- Thoại: giữ nguyên tiếng Việt trong ngoặc kép, đặt trong mốc giây (`0.2-3.7 s: … says: "…"`), ghi `Spoken language: Vietnamese`, giọng vùng nào, người khác ngậm miệng nghe. Khoảng 3–3.6 chữ/giây.
- Cảnh không thoại: ghi `nobody speaks`. Mọi clip: không nhạc nền, không chữ.
- Không nhắc tên vật không muốn có trong hình (kể cả "no phone"). Tránh vật rơi, ném, nhiều mảnh nhỏ, đồ chuyền tay, xoay lật sản phẩm.

### 3. Ảnh gốc: nhân vật và bối cảnh (0 credit)
- Nhân vật dùng lại đã có trong `nhan-vat\<ten>\` → dùng ảnh đó (`flow_character` với `image`, kèm `look` chép từ mo-ta.md).
- Nhân vật mới → `flow_character` với `describe`. Ưng thì lưu ảnh + mô tả vào `nhan-vat\<ten>\`.
- Bối cảnh → `flow_generate` `type: "image"`, `aspect_ratio: "9:16"`.
Gửi ảnh bằng SendUserFile, chờ duyệt.

### 4. Ảnh đầu cảnh (0 credit)
`flow_generate` `type: "image"`, `9:16`, `reference_images` tối đa 3 (`asset:<tên nhân vật>`, ảnh bối cảnh). Tự xem từng ảnh: mặt, tay, trang phục, chữ lạ, đồ không hợp bối cảnh Việt; lỗi thì làm lại. Ghép ảnh tổng có đánh số clip, gửi duyệt **cùng lúc** với bảng credit của bước 5.

### 5. Chọn model và báo credit
| Loại clip | Model | Credit (theo flow-mcp 30/12/2026) |
|---|---|---|
| Không thoại, cảnh minh họa | `Veo 3.1 - Lite`, 4, 6 hoặc 8s (mặc định 8s) | 8s: 5 với gói Ultra, 10 với gói Pro |
| Có thoại, hoặc cần đúng số giây (3–15s) | `Omni 1.2 Flash`, `resolution: "720p"` | 3 mỗi giây tới 10s, từ giây 11 là 6 mỗi giây |
| Bản nháp | `Omni 1.2 Flash`, `resolution: "360p"` | bằng 1/3 bản 720p |

Người dùng chỉ định model thì theo người dùng. Giá có thể đổi: xem lại trong `flow_status` và mức Flow báo ở clip đầu. `max_credits` mặc định 25 mỗi clip; clip Omni 9–10s trở lên phải nâng, và chỉ nâng khi đã được đồng ý. `variants` để 1.

### 6. Tạo video
- **Làm thử 1–2 clip trước** (clip có thoại dài nhất hoặc khó nhất), gửi người dùng nghe và xem. Đạt mới chạy phần còn lại trong một lệnh `flow_generate`.
- Mỗi clip: `first_frame` = ảnh đầu cảnh đã duyệt, `aspect_ratio: "9:16"`. Có `first_frame` thì `reference_images` bị bỏ qua, nên nhân vật phải đúng ngay từ ảnh.
- Gọi `flow_wait` lặp lại tới khi `finished`; không gọi lại `flow_generate` khi đang chờ (tốn credit hai lần). Lỗi do Flow → `flow_retry`. Tải lại clip đã có → `flow_download` (không tốn credit).
- Chép kết quả vào thư mục làm việc: ảnh ở `ảnh\`, clip ở `clips\<số clip>.mp4`. Giữ nguyên file gốc trong thư mục flow-mcp.

### 7. Kiểm tra clip
Xem khung hình 4–8 khung/giây ở đoạn chuyển động: méo mặt, tay thừa, đồ vật biến dạng, chữ lạ, đổi trang phục, nhảy cảnh. Clip có thoại: chạy `whisper_words.py`, đối chiếu từng chữ với kịch bản. Chỉ một đoạn lỗi thì cắt tránh; lỗi cả clip thì liệt kê kèm số credit làm lại và hỏi.

### 8. Đưa vào dựng
- **Cảnh AI không thoại:** `scenes[j].file = "clips\\<số>.mp4"`, `src` chọn đoạn sạch. Phần còn lại như cắt ghép thường.
- **Cảnh AI có thoại:** `dung.py` bỏ tiếng gốc của clip, nên ghép trước một file giọng chung `giong-doc-ghep.wav` (48 kHz): tiếng cắt từ clip bằng **đúng** đoạn `src`, đặt tại đúng `start` của cảnh, xen với lời đọc; dùng file đó làm `voice.file`, không ghi đè `giong-doc.mp3`. Ở các cảnh này `src` phải dài bằng `end - start` (không làm chậm, không tua) và không `cut_end` ở giữa thoại, nếu không sẽ lệch miệng. Cân âm lượng từng đoạn về gần nhau trước khi ghép.
- Giọng một nhân vật khác nhau giữa các clip → báo người dùng; phương án: thu/tạo lại lời một giọng rồi thay, ưu tiên ở cảnh không thấy rõ miệng.
- Cảnh minh họa dùng lại được (con học khuya, mẹ và con…) → chép vào `kho-canh\<ma>\` tên `<chủ đề>_<hành động>_ai_<số>.mp4` và ghi danh mục.

### 9. Báo cáo cuối
Thêm: số clip AI, model, credit đã báo và số còn lại trước/sau, clip nào phải cắt tránh lỗi. Khi đăng, nhắc người dùng bật nhãn nội dung AI của nền tảng nếu cảnh AI trông như người thật.
