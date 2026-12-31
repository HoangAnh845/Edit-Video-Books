# Edit Video Books – skill `/edit-video-sach` cho Claude Code

Dựng video ngắn quảng cáo sách/sản phẩm: cắt ghép clip theo giọng đọc, thêm hook, phụ đề, nhãn, chuyển cảnh, nhạc nền, rồi xuất MP4 (và dự án CapCut để sửa tiếp).

Kho này **chỉ có skill**. Clip, nhạc, hồ sơ sản phẩm và video mẫu thì mỗi người tự chuẩn bị trên máy mình.

## 1. Cần có trên máy

- Windows 10/11 (skill dùng font Bahnschrift và Segoe UI Emoji có sẵn của Windows)
- [Claude Code](https://claude.com/claude-code) đã đăng nhập
- [Git](https://git-scm.com/download/win), [Python 3.12](https://www.python.org/downloads/) (khi cài nhớ chọn *Add python.exe to PATH*)
- FFmpeg **bản full**:

```powershell
winget install Gyan.FFmpeg
```

- CapCut (không bắt buộc, chỉ cần khi muốn xuất dự án CapCut; mẫu làm theo CapCut 9.9)

## 2. Tải về và cài

```powershell
git clone https://github.com/HoangAnh845/Edit-Video-Books.git
```

```powershell
cd Edit-Video-Books
```

```powershell
python -m pip install -r requirements.txt
```

Lần đầu nghe giọng đọc, máy tự tải model nhận giọng nói `medium` (khoảng 1,5 GB).

## 3. Chuẩn bị dữ liệu

Tạo các thư mục này ngay trong `Edit-Video-Books` (chúng nằm trong `.gitignore`, không bị đẩy lên GitHub):

| Thư mục | Để gì |
|---|---|
| `san-pham\<ma>.md` | Thông tin sản phẩm: tên, đối tượng, lợi ích, câu không được nói |
| `thu-vien\<ma>\` | Clip quay sản phẩm |
| `kho-canh\<ma>\` | Clip minh họa (học sinh, lớp học…) |
| `nhac\` | Nhạc nền có quyền sử dụng |
| `thuc-thi\<ma>\<ma>_1\` | Thư mục làm việc của video, để giọng đọc `giong-doc.mp3` nếu có |

`<ma>` là mã sản phẩm tự đặt, ví dụ `TLH`. Chưa có hồ sơ sản phẩm thì cứ gửi thông tin, Claude sẽ tạo giúp.

## 4. Sử dụng

Mở thư mục `Edit-Video-Books` bằng Claude Code rồi gõ, ví dụ:

```
/edit-video-sach Dựng video trong thuc-thi\TLH\TLH_1, phong cách mặc định
```

Claude sẽ hỏi phần còn thiếu, gửi 5 kiểu hook để chọn, rồi dựng. Video xong nằm trong `xuat\`.

## 5. Cảnh AI bằng Google Flow (không bắt buộc)

Thêm dòng `Cảnh AI: có` vào lệnh để Claude tạo ảnh nhân vật, bối cảnh rồi làm video Veo/Omni từ ảnh đó:

```
/edit-video-sach Dựng video trong thuc-thi\TLH\TLH_2, phong cách mặc định, Cảnh AI: có
```

Cần có:

- Tài khoản Google dùng được [Flow](https://flow.google.com) và còn credit. Ảnh 0 credit, video tốn credit của chính bạn.
- Công cụ [flow-mcp](https://github.com/GTAI-1/flow-mcp) (bên thứ ba), cài theo hướng dẫn trong kho đó.

Claude luôn gửi ảnh để duyệt và báo tổng credit, chờ bạn đồng ý rồi mới tạo video. Chưa cài flow-mcp thì Claude viết sẵn prompt để bạn tự dán vào Flow. Bìa, trang sách và công thức nên dùng clip quay thật vì AI hay viết sai chữ.

## 6. Cập nhật bản mới

```powershell
git pull
```

## Lưu ý

- Muốn dùng skill ở thư mục dự án khác: chép thư mục `.claude\skills\edit-video-sach` sang `.claude\skills\` của dự án đó.
- Tài liệu skill có nhắc các video mẫu (`TLH_1`, `TLH_14`…), hồ sơ phong cách và kiểu hook không kèm trong kho này. Thiếu chúng skill vẫn chạy với phong cách mặc định.
- Xuất CapCut: tắt CapCut trước khi chạy. Font Oswald/Montserrat, chuyển cảnh và âm thanh CapCut lấy từ bộ nhớ đệm của CapCut trên máy; máy chưa từng tải thì có thể thiếu, MP4 không bị ảnh hưởng (chữ chuyển sang Bahnschrift).
