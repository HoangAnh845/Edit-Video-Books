# Tham chiếu khóa ke-hoach.json theo phong cách / kiểu hook

Đọc file này khi dùng một phong cách hoặc kiểu hook có khóa riêng. Khóa chung (scenes, captions, chips, music, hook mặc định) ở mục 9 của SKILL.md. Mỗi phong cách có hồ sơ cùng tên trong `GOC\phong-cach\`.

## Khóa chung bổ sung (dùng được cho mọi phong cách)
- `stickers`: `[st, en, emoji, cx, cy, size?, angle?, "pulse"|"bob"|"pop"?]` sticker emoji viền trắng cắt dán ở câu trọng tâm (góc trên phải ~(880,330) để tránh mặt người); `chips[].rows` đổi vị trí hàng pop list (ví dụ `[1540, 1640]` dưới phụ đề khi cảnh trang sổ chiếm nửa trên); `music.fade_out`: số giây nhạc nhỏ dần cuối video (mặc định 2). `caption_style.weight`: `Bold` (mặc định) | `SemiBold` | `Regular` cho kiểu `pop`. `music.duck_threshold`/`duck_ratio` (mặc định 0.03/3): mức tự hạ nhạc khi có giọng — người dùng thấy nhạc bé thì dùng lufs -21 + 0.08/1.5 (nhạc ≈12 dB dưới giọng khi nói, không lấn giọng).
- `images`: `[st, en, file, cx, cy, w, h, anim?, sfx?, viền?]` ảnh rời viền vàng (bìa sổ…; viền `null` = ảnh PNG không viền, ví dụ dải băng cảnh báo – hook `GOC\hook\bang-canh-bao.md`); `texts`: `[st, en, text, cx, cy, size, [r,g,b], anim?]` chữ trơn viền đen; anim `drop` (rơi từ trên xuống, nảy nhẹ, 0.45s) dùng được cho `stickers`/`images`; `stickers` thêm phần tử thứ 9 = tiếng (null = im). Mẫu hook heo đất: `thuc-thi\TLH\TLH_12\_tmp\plan13.py`, hồ sơ `GOC\hook\heo-dat-dau-tu.md`.

## Khung khác 9:16 / không hook – khung-3-4-mo-bang-uu-dai (mẫu `thuc-thi\TLH\TLH_2\ke-hoach.json`)
- `"size": [1080, 1440]` – khung xuất (mặc định 1080x1920). Clip 9:16 tự phóng và cắt; `scenes[j].crop_y` (0 = giữ phần trên, 0.5 giữa, 1 = phần dưới) để giấu băng rôn/cờ hoặc giữ chữ quan trọng trong khung.
- `"caption_style": {"style": "light", "size": 46, "cy": 1130, "cy_cta": 1300}` – `light` = chữ đen in hoa trên hộp trắng mờ; `dark` (mặc định) = hộp xám chữ trắng. `box` = hộp xám đậm mờ bo góc lớn, chữ trắng to SemiBold SemiCondensed, tự xuống 2 dòng khi quá rộng (huong-dan-cach-dung-sticker-emoji từ 19/12/2026: size 72, cy 1095). Mọi kiểu nhận thêm thẻ `[gach:…]` = chữ đỏ gạch ngang (cách cũ).
- `"labels": [[start, end, "TEXT [e:🍜]", "vang"|"do", cy, size]]` – nhãn trên đầu cảnh: `vang` hộp vàng chữ đen (ưu đãi), `do` chữ đỏ viền trắng (lợi ích/nỗi đau). Hiện đúng lúc giọng đọc tới ý đó.
- `"x_marks": [[start, end, cx, cy, r]]` – dấu X đỏ lớn trên cảnh "cách cũ".
- `"music": {"drop": 0}` – không có hook thì nhạc vào thẳng phần chính.

## hook-phat-sang-canh-dai (mẫu `thuc-thi\TLH\TLH_3\ke-hoach.json`)
- Khóa cho phong cách "chữ khóa + hook phát sáng" (hook-phat-sang-canh-dai): `captions` có thể bỏ trống;
  `glow_texts`: `[st, en, [dòng…], cy, size?]` chữ trắng quầng sáng neon + vệt sáng lướt (thẻ `[xanh:…]` tô xanh ngọc);
  `keywords`: `[st, en, text, cy, size?]` chữ khóa vàng không hộp; `rings`: `[st, en, cx, cy, rx, ry]` vòng sáng cam (chỉ cảnh máy tĩnh);
  `end_card`: `{"start","end","lines","cy","size","arrow":[cx,cy,size]}` hộp ưu đãi trắng mờ chữ đỏ + mũi tên đỏ nhún.

## quay-tay-lien-mach-uu-dai-3d
- Phong cách quay-tay-lien-mach-uu-dai-3d (mẫu `thuc-thi\TLH\TLH_4\ke-hoach.json`): `caption_style.style: "pop"` = cụm phụ đề ngắn 1 dòng chữ trắng đậm viền tối, `[vang:…]` xanh viền vàng, `[do:…]` đỏ; `offer_texts`: `[st, en, text, cx, cy, size, "blue3d"|"white"]` chữ ưu đãi 3D lớn ("40%" xanh viền vàng, "freeship" trắng viền xanh).

## vlog-goc-hoc-tap-tuyet-chieu
- Phong cách vlog-goc-hoc-tap-tuyet-chieu (mẫu mới nhất `thuc-thi\TLH\TLH_26\ke-hoach.json`, bản chuẩn người dùng `xuat\TLH_26_v2.mp4`; cũ `thuc-thi\TLH\TLH_5`): phụ đề `caption_style.style: "oswald"` (Oswald-Bold viền đen mảnh, hộp đen 50% bo góc, size 62); `music.skip` (giây bỏ đầu bài nhạc); khóa chỉ dùng cho CapCut: `scenes[j].cc_trans` (tên chuyển cảnh CapCut vào cảnh j, ví dụ "Vuốt ngón tay", "Đũa phép") và `cc_sfx`: `[[giây, "vuot_gio"|"magic_reveal", âm lượng]]` (âm thanh thư viện CapCut, tiếng tự tạo quanh đó tự tắt trong bản CapCut); `tags`: `[st, en, text, cx, cy, size?, "white"|"red"|"orange"|"glow", anim?]` — `white` nhãn trắng chữ xám (dùng `[e:✅]`/`[e:❌]` đầu nhãn cho danh sách), `red` hộp đỏ đậm chữ trắng, `orange` băng vàng cam có ô chuông 🔔 + 🔥 (tiêu đề "1. …", "2. …"), `glow` chữ cam phát sáng ("Tuyệt chiêu"); `doodles`: `[st, en, x1, y1, x2, y2]` mũi tên trắng vẽ tay viền tối.

## podcast-loi-khuyen-nen-toi
- Phong cách podcast-loi-khuyen-nen-toi – khung podcast (mẫu `thuc-thi\TLH\TLH_6\ke-hoach.json`, sinh bởi `thuc-thi\TLH\TLH_6\_tmp\plan7.py`, vẽ bằng `SK\pod.py`): khóa `podcast` = `{"panel": [x0, y0, w, h]` (khung video bo góc, mặc định 9:16 738x1312 ở (171,195)), `"dim"` (làm tối cảnh, 0.45; `scenes[j].dim` riêng – cảnh sản phẩm ~0.8), `"header": ["GÓC ÔN THI ", "CÙNG CON"]` (vế 2 xanh lá), `"footer": [dòng 1, dòng 2]`, `"fonts": {"title","bold","text","italic","light"}` (đường dẫn .ttf, người dùng có thể đưa font riêng), `"mascot": {"file","h"}` (nhân vật góc dưới phải khung), `"cap_cy"`, `"cap_size"`, `"gfx": [[st, en, kind, {params}, anim?]]`, `"karaoke": [{"start","end","lines":[[từ…],[từ…]],"times":[giây từng từ]}]}`. `gfx` kind: `title` (text, cy, size, color xanh/vang/do/trang), `chip` (ô viền màu), `italic` (chữ nghiêng vàng), `qbox` (ô bo tròn viền xanh, `lines`), `card` (thẻ title + sub, `num` 1-2-3), `strike` (chữ gạch ngang), `bubble` (bong bóng thoại trắng), `arrow` (mũi tên xuống), `note` (2 dòng chữ nhỏ trái), `check` (ô ✅). Phụ đề chạy chữ: chữ đã đọc trắng, chưa đọc xám; 2 dòng cân, ngắt sau dấu phẩy. Font Roboto thiếu ký tự "→" – không dùng.

## neon-do-hoa-chia-phan
- Phong cách neon-do-hoa-chia-phan – neon chia phần (mẫu `thuc-thi\TLH\TLH_8\ke-hoach.json`, sinh bởi `thuc-thi\TLH\TLH_8\_tmp\plan10.py`, vẽ bằng `SK\neo.py`): khóa `neon` = `{"corner", "fonts": {"title","bold","text"}, "gfx": [[st, en, kind, {params}, anim?, sfx?]]}`; `scenes[j].box` = [x0,y0,x1,y1] khung bo góc chứa cảnh trên nền neon, cảnh `"file": null` = chỉ nền. `gfx` kind: `glow` (chữ phát sáng, color vang/xanh/hong/la/trang), `strike`, `emoji` (n bản), `arrow`, `frame` (viền neon theo box), `header` (chip môn + số lớn + tiêu đề + `sub` + `bar`), `bar`, `pill`, `edge` (cạnh tam giác i=0..2), `cap` (phụ đề 1 dòng trắng), `progress` (tam giác tiến độ k/n), `image` (nhân vật).

## do-hoa-giai-thich-nen-xanh-tim (mã cũ cat-ghep-010)
- Phong cách do-hoa-giai-thich-nen-xanh-tim – đồ họa giải thích nền xanh tím (mẫu `thuc-thi\TLH\TLH_14\ke-hoach.json` sinh bởi `_tmp\plan15.py`, vẽ bằng `SK\kk.py`): khóa `explainer` = `{"fonts": {"black","bold"}, "box": [x0,y0,x1,y1], "gfx": [[st, en, kind, {params}, anim?, sfx?]], "bubbles": [[giây, "chữ *cụm cam*"]]}`; cảnh nằm trong khung bo góc trên nền xanh tím, `"file": null` = chỉ nền. gfx kind: `corner`, `series`, `title`, `sub`, `frame`, `chip`, `steps` (thanh bước 1–2–3, `on`/`done`), `summary` (thẻ "Chụp màn hình nhé"), `row_check`, `pink`, `podium`, `qmark`, `confetti`, `image`. Phụ đề = bong bóng thoại cạnh nhân vật (`bubbles`, tự xuống dòng). Chi tiết: `GOC\phong-cach\do-hoa-giai-thich-nen-xanh-tim.md`. anim `up` (trồi từ dưới lên) dùng được cho mọi phần tử. `scenes[j].dim` > 1 làm sáng cảnh quá tối.

## bang-xanh-anh-dan-phu-de-nhay-chu (bản chuẩn người dùng `xuat\TLH_28_v2.mp4`; mẫu `thuc-thi\TLH\TLH_28\ke-hoach.json`, sinh bởi `_tmp\plan.py`)
- `caption_style.style: "nhay"`: phụ đề in hoa nghiêng Montserrat, không hộp; mỗi từ đang đọc = 1 khối `captions` với `[vang:TỪ]` trong cụm 1–3 chữ. Trên CapCut cũng là từng khối, sửa 1 cụm phải sửa mọi khối của cụm.
- `mtexts`: `[st, en, text, cx, cy, size, "trang"|"vang"|"dai-vang"|"dai-do"|"dai-cam", anim?, sfx?]` chữ Montserrat viền xanh (dai-* = có dải màu); xuất CapCut thành chữ sửa được.
- CapCut: `scenes[j].cc_dur` = độ dài chuyển cảnh riêng; `cc_sfx` thêm khóa `glitch_logo`. Cỡ Montserrat: 51.2px ≈ scale 1 (đo từ TLH_28_v2).
- `music.off: true`: chưa có nhạc nền (MP4 chỉ giọng + hiệu ứng, CapCut không có track nhạc).
- `images` anim `static` (lớp nền, kim đồng hồ từng khung) xuất CapCut không gắn rõ dần. Muốn làm tối/sáng cảnh mà CapCut giữ được: lớp đen 50% trong `images`, hoặc clip làm sẵn (`dim` không mang sang).

## ba-y-nen-ke-o-hop-vang (3:4; mẫu `thuc-thi\TLH\TLH_29\ke-hoach.json`, sinh bởi `_tmp\plan.py`)
- `captions`: `[giây, [dòng…], kiểu?, cy?, cỡ?]` – kiểu/vị trí riêng từng câu (null = theo `caption_style`); dòng rỗng `[]` = tạm ẩn phụ đề. Kiểu mới `hopvang` = hộp vàng bo góc chữ đen Oswald.
- `mtexts` thêm loại Oswald: `o-vang`, `o-trang`, `o-do` (viền đen), `o-hop-vang`, `o-hop-do` (hộp bo góc). Xuất CapCut thành chữ sửa được.
- Thẻ dạng bài chuyển động = ảnh `static` nối tiếp từng khung (`lop\the*.png`, `lop\hang*.png`).

## bai-giang-tieng-anh-icon-net-nen-xanh-dem (mẫu `thuc-thi\TA-THCS\TA-THCS_2\_tmp\plan.py`)
- Không có khóa riêng trong ke-hoach.json: `plan.py` khai báo từng cảnh (tiêu đề theo giây, `els`, `clip`, `chip`, `prog`) và gọi `bt.render_all` vẽ thành `_tmp\canh\cNN.mp4`; `scenes` trỏ tới các file đó, `trans` null. dung.py lo giọng, nhạc, hiệu ứng, phụ đề `caption_style.style: "mont"`.
- `els` kind: `text`, `pill` (có `move`, `pulse`), `icon` (tên trong `bt.ICONS`), `road`, `rect`, `arrow`, `line`, `ring`; `hold: true` = không mờ ở cuối cảnh. Thêm từ TLH_32 (mẫu `thuc-thi\TLH\TLH_32\_tmp\plan.py`): kind `card`, `pause`, `clock`; `text`/`pill` có `dim_at` [t1, t2, độ mờ còn lại], `rot` [t1, t2, độ]; cảnh có `freeze` (giây đứng hình: mất màu, viền đỏ); icon `nguoi`, `co-dich`, `kinh-lup`, `roi`. `clip`: `file, src, crop [x,y,w], box, lead`.
- Bản CapCut: đồ họa nằm liền trong clip cảnh; phụ đề, nhạc, giọng sửa được.

## Kiểu hook có khóa riêng
- `bar_chart` (hook so sánh điểm, mẫu `thuc-thi\TLH\TLH_11\ke-hoach.json` sinh bởi `_tmp\plan12.py`): `{"start","end","base","axis":[x1,x2],"unit","bar_w","bars":[[tên, giá trị, [r,g,b], giây mọc, giây hiện số, x]],"titles":[[giây, chữ, cy, cỡ, [r,g,b]]],"emoji":[giây, ký tự, cx, cy, cỡ]}` – trục trắng, cột bo góc mọc lên (tiếng whoosh), số nảy trên đỉnh; cảnh nền nên `dim` 0.5. Chỉ dùng con số có trong lời đọc. Hồ sơ kiểu hook: `GOC\hook\bieu-do-cot-tut.md`.
- `journey` (hook hành trình, mẫu `thuc-thi\TLH\TLH_10\ke-hoach.json` sinh bởi `_tmp\plan11.py`): `{"start","end","y","x1","x2","stops":[[giây, nhãn, [r,g,b], x]],"titles":[[giây, chữ, cy, cỡ, [r,g,b]]],"image":{"file","w","h","dy"}}` – đường kẻ trắng, chấm mốc nảy theo lời, ảnh (bìa sổ) trượt từ mốc này sang mốc kế. Hồ sơ: `GOC\hook\hanh-trinh-3-nam.md`.

## ban-tin-de-thi-bay-sai (mẫu `thuc-thi\TLH\TLH_34\ke-hoach.json`, sinh bởi `_tmp\plan.py`; đồ họa `_tmp\ve-canh.py`)
- Kiểu phụ đề mới cho `captions[i][2]`: `tin` (thanh xanh đậm vạch vàng), `hoptrang` (hộp trắng chữ đen), `vangdo` (Oswald vàng viền đỏ + trắng). `capcut.py` có nhánh riêng, chữ sửa được (không có vạch vàng và viền trắng ngoài); chưa chạy thử trên CapCut.
