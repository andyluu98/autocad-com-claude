# autocad-com-claude

Bộ công cụ và hướng dẫn để Claude điều khiển AutoCAD trực tiếp qua **COM** (ActiveX Automation): dựng bản vẽ, đọc bản vẽ, bóc và soát khối lượng từ bảng kê vật tư. Tài liệu kèm phần so sánh COM với **MCP** dựa trên số đo thực tế.

Đối tượng sử dụng: kỹ sư, kiến trúc sư, học viên các khóa ứng dụng AI trong thiết kế và xây dựng đang dùng Claude (Claude Code, Claude Desktop) cùng AutoCAD trên Windows.

## COM và MCP khác nhau ở đâu

| Tiêu chí | COM (repo này) | MCP AutoCAD |
|---|---|---|
| Cơ chế | Python gọi thẳng vào AutoCAD đang mở | Claude gọi từng công cụ; máy chủ MCP chuyển lệnh sang AutoCAD qua tệp trung gian và AutoLISP |
| Tốc độ thực thi, mỗi lệnh một đối tượng | 1,3 đến 5,1 ms một đường thẳng | 54 đến 73 ms một đường thẳng |
| Tốc độ khi gộp nhiều lệnh | Không cần gộp | 4,6 đến 9,3 ms một đường thẳng (chế độ batch) |
| Số lượt Claude phải gọi | Một lượt chạy một script cho cả bản vẽ | Một lượt cho mỗi lệnh, hoặc một lượt cho mỗi lô batch |
| Token | Tốn cho mã nguồn script và vài dòng kết quả | Tốn cho tham số và kết quả của từng lượt gọi |
| Phạm vi thao tác | Gần như toàn bộ mô hình đối tượng AutoCAD: lớp, block, thuộc tính, bảng, kích thước, hatch | Giới hạn trong các thao tác máy chủ MCP cung cấp |
| Đọc bản vẽ lớn | 2,6 đến 3,9 ms mỗi đối tượng; bản vẽ 17.879 đối tượng đọc hết 69 giây | Tùy thao tác máy chủ hỗ trợ |
| Yêu cầu | Windows, AutoCAD bản đầy đủ đang mở, Python | Cài và cấu hình máy chủ MCP |
| Không cần lập trình | Claude tự viết script; người dùng chỉ ra lệnh bằng lời | Có |
| Hiển thị trực tiếp | Có, đối tượng hiện ngay khi tạo | Có |

Số đo trên AutoCAD 2027, Windows 11, ngày 15/12/2026, bằng `benchmark/do-toc-do.py`. Kết quả trên máy khác sẽ khác; chạy lại script để có số của máy mình. Phân tích đầy đủ: [docs/01_so-sanh-com-mcp.md](docs/01_so-sanh-com-mcp.md).

**Khuyến nghị:** dùng COM cho việc khối lượng lớn (dựng cả mặt bằng, đọc và bóc khối lượng cả bộ bản vẽ). Dùng MCP cho thao tác lẻ, khi cần chụp màn hình kiểm tra, hoặc khi môi trường không cho chạy Python.

## Yêu cầu

- Windows 10 hoặc 11.
- AutoCAD bản đầy đủ (không phải AutoCAD LT). Theo tài liệu Autodesk, AutoCAD LT không hỗ trợ tự động hóa ActiveX từ chương trình bên ngoài.
- Python 3.10 trở lên.

## Cài đặt nhanh

```powershell
git clone https://github.com/andyluu98/autocad-com-claude.git
cd autocad-com-claude
pip install -r requirements.txt
```

Mở AutoCAD, rồi chạy thử:

```powershell
python examples/03_tao-ban-ve-mau-bang-ke.py
python examples/04_boc-khoi-luong-bang-ke.py
```

Hướng dẫn chi tiết: [docs/02_cai-dat.md](docs/02_cai-dat.md).

## Dùng cùng Claude

Mở thư mục repo bằng Claude Code. Claude đọc `CLAUDE.md` và skill `autocad-com` trong `.claude/skills/`, từ đó tự viết và chạy script COM theo yêu cầu bằng lời. Ví dụ câu lệnh:

- "Đọc bản vẽ đang mở, thống kê lớp, block và các bảng kê. Chỉ đọc, không sửa."
- "Bóc khối lượng thép từ các bảng kê trong bản vẽ, tính lại từng tấm và xuất Excel các dòng lệch."
- "Mở bản vẽ mới, dựng mặt bằng nhà 6 x 18 m, 2 tầng, tường ngoài 200, tường ngăn 110."

Mẫu câu lệnh và quy trình làm việc: [docs/03_ra-lenh-cho-claude.md](docs/03_ra-lenh-cho-claude.md).

## Cấu trúc

```
acadcom/            Thư viện: kết nối, tự thử lại khi AutoCAD bận, hàm vẽ, đọc bảng, soát bảng kê
examples/
  01_thong-ke-ban-ve.py          Thống kê đối tượng, lớp, block, chữ (chỉ đọc)
  02_dung-mat-bang-nha.py        Dựng 4 mặt bằng nhà 8 x 20 m, 3 tầng và 1 hầm để xe
  03_tao-ban-ve-mau-bang-ke.py   Tạo bản vẽ mẫu có bảng kê vật tư (cài sẵn 4 lỗi để tập soát)
  04_boc-khoi-luong-bang-ke.py   Bóc và soát mọi bảng kê, xuất Excel
benchmark/do-toc-do.py           Đo tốc độ COM (và MCP nếu có) trên máy của bạn
docs/                            So sánh, cài đặt, cách ra lệnh, lỗi thường gặp
CLAUDE.md                        Quy tắc làm việc cho Claude trong repo này
.claude/skills/autocad-com/      Skill hướng dẫn Claude dùng COM
```

## Nguyên tắc an toàn

1. Mặc định chỉ đọc bản vẽ có sẵn. Chỉ sửa khi người dùng yêu cầu rõ, và lưu bản sao trước khi sửa.
2. Dựng bản vẽ mới luôn trong tài liệu mới (`Documents.Add`), không vẽ chồng lên bản vẽ đang làm.
3. Không lưu, không ghi đè tệp DWG khi chưa được yêu cầu.
4. Bản vẽ của khách hàng không đưa lên kho mã công khai.

## Lỗi thường gặp

Xem [docs/04_loi-thuong-gap.md](docs/04_loi-thuong-gap.md).

## Giấy phép

MIT.
