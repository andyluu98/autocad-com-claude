# So sánh token và tốc độ giữa các cách để Claude vẽ trong AutoCAD

## 1. Kết luận

- Script COM bằng Python kết hợp hàm vẽ nhà cấp cao (`acadcom.nha`) tốn ít token nhất: 739 token cho một mặt bằng, so với 8.589 token khi gọi MCP từng lệnh.
- Yếu tố quyết định là số lượt gọi và mức độ lặp lại dữ liệu, không phải ngôn ngữ lập trình.
- Quan sát hình vẽ hiện dần trong AutoCAD không tốn token. Chi phí phát sinh khi gọi công cụ cho từng nét hoặc gửi ảnh chụp màn hình về cho Claude.

## 2. Kết quả đo

Cùng một mặt bằng nhà 5 x 16 m, 70 đối tượng mỗi tầng. Token gồm nội dung Claude viết và kết quả trả về.

| Cách | Token, 1 tầng | Token, 4 tầng | Số lượt gọi, 1 tầng | Vẽ 1 tầng (giây) | Vẽ 4 tầng (giây) |
|---|---|---|---|---|---|
| MCP, từng lệnh | 8.589 | 33.603 (*) | 77 | 6,68 | Không đo |
| MCP, batch | 4.365 | 16.728 (*) | 1 | 1,61 | 3,94 |
| MCP, một đoạn AutoLISP | 1.704 | Như 1 tầng (**) | 1 | 0,07 | 0,14 |
| Rust gọi COM | 1.422 | Như 1 tầng (**) | 1 | 0,12 | 0,86 |
| Python COM (`acadcom`) | 1.134 | Như 1 tầng (**) | 1 | 0,41 | 0,77 |
| Python COM và `acadcom.nha` | 739 | Như 1 tầng (**) | 1 | 0,53 | 0,76 |

(*) Phần Claude viết được đếm thật; phần kết quả trả về lấy theo mẫu 1 tầng (từng lệnh: lặp lại 4 lần).
(**) Script dùng vòng lặp, chỉ đổi tham số số tầng.

Trước khi tối ưu, `acadcom` vẽ 1 tầng hết 1,41 giây (trung vị 4 lần).

## 3. Blood và Rust

Mã nguồn 15 chương trình viết bằng cả hai ngôn ngữ trong kho blood-testlabor (codeberg.org/rotecodefraktion), đã bỏ dòng chú thích: Blood 7.853 token, Rust 8.210 token. Đây là các bài thuật toán, không phải bản vẽ AutoCAD. Chưa chạy Blood trên máy đo.

## 4. Nội dung đã cải tiến

- `acadcom/core.py`: gọi COM trực tiếp, ghi nhớ mã hàm, Model Space và lớp; thêm tham số `cham` để trình diễn từng nét.
- `acadcom/nha.py`: các hàm `bat_dau`, `truc`, `tuong`, `cua_di`, `cua_so`, `thang`, `chu`, `kich_thuoc`.
- Skill `autocad-com`: bổ sung quy tắc tiết kiệm token.

## 5. Điều kiện đo và giới hạn

- AutoCAD 2027, Windows 11, ngày 30/12/2026. Thời gian chỉ tính phần vẽ, không gồm thời gian Claude viết và thời gian biên dịch Rust. Số lần chạy: 1 đến 5, xem `ket-qua/thoi-gian.jsonl`; giá trị trong bảng là trung vị.
- Các cách vẽ được đối chiếu bằng số đối tượng theo loại, theo lớp và tổng tọa độ khung bao: trùng khớp. Kiểu chữ kích thước không nằm trong phép đối chiếu.
- Token đếm bằng Claude Code CLI, mô hình claude-opus-5-5, lấy hiệu so với lời nhắc trống; sai số vài token. Chưa gồm phần suy nghĩ của Claude, mô tả công cụ MCP, phần đọc skill (2.528 token) và phần đọc lại ngữ cảnh ở mỗi lượt gọi.
- Mã viết sẵn cho phép đo, không phải do Claude sinh trong hội thoại thật; lượng token thực tế thay đổi theo từng yêu cầu.
- Ảnh chụp cửa sổ AutoCAD 1400 x 1487 px: 50 x 54 = 2.700 token, theo công thức trong tài liệu Vision của Anthropic (platform.claude.com/docs/en/build-with-claude/vision), tra ngày 30/12/2026.

## 6. Bản vẽ chi tiết (đo bổ sung ngày 30/12/2026)

Mặt bằng 5 x 16 m có tô vật liệu, cột, gạch lát, nội thất, cây, kích thước và bảng thống kê: 306 đối tượng mỗi tầng. Bản 8 tầng: 2.448 đối tượng. Ảnh: `benchmark/so-sanh-token/ket-qua/ban-ve-chi-tiet.png`.

| Cách | Vẽ 1 tầng (giây) | Vẽ 8 tầng (giây) | Token Claude viết, 1 tầng | Token Claude viết, 8 tầng |
|---|---|---|---|---|
| MCP, từng lệnh | 17,6 (*) | Không đo | 24.367 (**) | 192.032 (**) |
| MCP, batch | 1,84 | 13,76 | 17.386 | 137.189 |
| Python COM (`acadcom`) | 0,75 | 4,41 | 2.475 | Như 1 tầng |
| Rust gọi COM | 0,54 | 3,93 | 3.233 | Như 1 tầng |
| Blood gọi COM | 0,46 | 3,98 | 3.248 | Như 1 tầng |
| MCP, một đoạn AutoLISP | 0,10 | 0,52 | 3.078 | Như 1 tầng |

(*) Máy chủ MCP bản hiện tại không chạy hết bản vẽ này; số đo lấy với bản vá tạm (mục 6.2).
(**) Chưa gồm kết quả trả về, ước khoảng 10.553 token cho 318 lệnh theo mẫu kết quả tiêu chuẩn.

Số lần chạy: 3 lần với 1 tầng, 2 lần với 8 tầng (MCP batch 8 tầng: 1 lần; MCP từng lệnh: 2 lần); giá trị là trung vị. Các cách trùng khớp về số đối tượng theo loại, theo lớp; bản 1 tầng trùng cả tổng tọa độ khung bao.

### 6.1. Tốc độ ngôn ngữ

Chỉ tính tọa độ của 2.448 đối tượng, không vẽ: Rust 0,0069 mili giây, Blood 0,0079 mili giây, Python 0,94 mili giây. Phần thời gian còn lại là AutoCAD tạo đối tượng và trao đổi giữa hai chương trình. AutoLISP nhanh vì chạy bên trong AutoCAD.

Blood 0.0.27 gọi COM qua thư viện cầu nối viết bằng Rust, do Blood chưa có lớp COM dùng chung.

### 6.2. Lỗi khiến MCP từng lệnh bị treo

Khi AutoCAD bận và từ chối một lời gọi, `file_ipc.py` (hàm `_type_dispatch_trigger`) bỏ hẳn kênh COM và chuyển sang gửi phím, cách này không có tác dụng trên AutoCAD 2027. Từ đó mỗi lệnh chờ hết thời gian giới hạn (cấu hình trên máy: 15 giây) rồi báo lỗi. Bản vá tạm thử lại khi AutoCAD bận chạy đủ 318 lệnh trong cả 2 lần đo, với 12 đến 16 lần phải thử lại.

Lỗi đã được sửa trong `vn-autocad-claude` ngày 30/12/2026: sau khi sửa, 3 lần đo đều đủ 318 lệnh, 14,7 đến 17,7 giây.

### 6.3. Gom nét trong `acadcom` (mặc định từ ngày 30/12/2026)

`acadcom` ghi các nét vào một tệp dữ liệu tạm, gửi AutoCAD một lệnh; đoạn AutoLISP đọc tệp và vẽ bên trong AutoCAD. Script không phải thay đổi. Bảng sau đo trong cùng một lượt, khi máy chậm hơn lượt đo ở mục 6, nên không so trực tiếp với bảng trên.

| Cách | 1 tầng (giây) | 8 tầng (giây) |
|---|---|---|
| `acadcom` vẽ từng nét | 1,22 | 8,31 (1 lần đo) |
| Blood gọi COM | Không đo | 7,39 |
| `acadcom` gom nét | 0,33 | 1,36 |
| MCP, một đoạn AutoLISP | 0,15 | 1,17 |

Bản thử 16 đối tượng (nét, vòng tròn, cung, elip, chữ có dấu, tô vật liệu, kích thước, bảng) trùng khớp từng đối tượng giữa hai kiểu vẽ. Nét không vẽ được thì `acadcom` báo lỗi kèm nội dung dòng đầu tiên bị lỗi.

### 6.4. Đọc bản vẽ một lượt (mặc định từ ngày 30/12/2026)

`read.survey`, `read.tables`, `read.title_blocks` gửi AutoCAD một lệnh; đoạn AutoLISP duyệt Model Space bên trong AutoCAD, ghi dữ liệu ra tệp tạm, Python đọc tệp. Cách gọi hàm và kết quả trả về không đổi. Thời gian tính bằng giây, ghi giá trị nhỏ nhất đến lớn nhất.

| Hàm | 2.500 đối tượng, từng đối tượng (3 lần) | 2.500 đối tượng, một lượt (5 lần) | 18.000 đối tượng, từng đối tượng (1 lần) | 18.000 đối tượng, một lượt (5 lần) |
|---|---|---|---|---|
| `survey` | 27,62 đến 31,63 | 0,23 đến 0,26 | 258,77 | 1,04 đến 1,10 |
| `tables` | 18,46 đến 22,08 | 0,16 đến 0,25 | 155,27 | 0,44 đến 0,62 |
| `title_blocks` | 29,64 đến 43,73 | 0,14 đến 0,29 | 162,71 | 0,43 đến 0,60 |

- Điều kiện: AutoCAD 2027, Windows 11, bản vẽ tự tạo gồm nét, vòng tròn, chữ, 100 block có thuộc tính và 5 bảng. Khi đo, máy có chương trình khác cùng chạy và AutoCAD đang mở nhiều bản vẽ; hai phép đo từng đối tượng (`title_blocks` với 2.500 và `survey` với 18.000) có một phần thời gian trùng nhau.
- Cách đọc từng đối tượng trong lượt đo này chậm hơn lượt đo ngày 15/12/2026 (2,6 đến 3,9 ms mỗi đối tượng). So với mốc 69 giây cho bản vẽ thật 17.879 đối tượng, mức cải thiện thấp hơn tỷ lệ suy ra từ bảng trên. Bản vẽ thật đó chưa được đo lại.
- Đối chiếu: bản vẽ 106 đối tượng thuộc 37 loại (kể cả block động, chữ tiếng Việt, MText dài, bảng có ô gộp) cho kết quả trùng khớp từng trường giữa hai cách đọc. Đọc xong, bản vẽ không bị đánh dấu đã sửa và không phát sinh bước Undo.
- Đối tượng mà AutoLISP không đọc chính xác được (ví dụ tọa độ vượt 2 tỷ) được đọc lại riêng qua COM. Số đối tượng trả về không khớp thì thư viện cảnh báo và đọc lại từng đối tượng.
- Tự chuyển sang đọc từng đối tượng khi AutoCAD cũ hơn 2021, `LISPSYS = 0`, hoặc bản vẽ dưới 60 đối tượng.

## 7. Chạy lại

```powershell
python benchmark/so-sanh-token/chay.py com_toi_uu 1 5
python benchmark/so-sanh-token/dem_token.py ten=duong-dan-file
python benchmark/do-doc-ban-ve.py 18000 5 1
python benchmark/doi-chieu-doc.py
```
