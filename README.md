# autocad-com-claude

Bộ công cụ và hướng dẫn để Claude điều khiển AutoCAD trực tiếp qua **COM** (ActiveX Automation): dựng bản vẽ, đọc bản vẽ, bóc và soát khối lượng từ bảng kê vật tư. Tài liệu kèm phần so sánh COM với **MCP** dựa trên số đo thực tế.

Đối tượng sử dụng: kỹ sư, kiến trúc sư, học viên các khóa ứng dụng AI trong thiết kế và xây dựng đang dùng Claude (Claude Code, Claude Desktop) cùng AutoCAD trên Windows. Trên macOS, thư viện ghi và đọc file DXF bằng `ezdxf` thay cho COM (xem mục [Chạy trên macOS](#chạy-trên-macos)).

## Windows hay macOS

| | Windows (COM) | macOS (DXF) |
|---|---|---|
| Cơ chế | Python gọi thẳng vào AutoCAD đang mở | Python ghi, đọc file DXF bằng `ezdxf`, không cần mở AutoCAD |
| Dựng bản vẽ | Hình hiện một lượt trong AutoCAD; muốn xem từng nét thì dùng `connect(cham=0.05)` | Ghi ra file `.dxf`, chạy xong mở bằng AutoCAD for Mac |
| Đọc, bóc khối lượng | Bản vẽ đang mở | File `.dxf` (xuất bằng lệnh `DXFOUT`), hoặc `.dwg` nếu cài ODA File Converter |
| Bảng AcDbTable | Tạo và đọc được | Đọc được; khi dựng mới thì vẽ bảng bằng đường kẻ và chữ |
| Ví dụ 02 (462 đối tượng) | 1,9 giây (gom nét, đo ngày 30/12/2026; trước đó 8,0 đến 10,5 giây) | 0,2 giây (đo ngày 17/12/2026 trên Windows, ép `ACADCOM_BACKEND=dxf`) |

AutoCAD for Mac không có COM, ActiveX, VBA hay .NET nên không điều khiển trực tiếp bằng Python như trên Windows được. Script viết bằng `connect()` chạy được cả hai nơi mà không sửa: Windows dùng COM, macOS ghi DXF.

## COM và MCP khác nhau ở đâu

| Tiêu chí | COM (repo này) | MCP AutoCAD |
|---|---|---|
| Cơ chế | Python gọi thẳng vào AutoCAD đang mở | Claude gọi từng công cụ; máy chủ MCP chuyển lệnh sang AutoCAD qua tệp trung gian và AutoLISP |
| Tốc độ thực thi, mỗi lệnh một đối tượng | 1,3 đến 5,1 ms một đường thẳng | 54 đến 73 ms một đường thẳng |
| Tốc độ khi gộp nhiều lệnh | Thư viện tự gom: 2.448 đối tượng trong 1,36 giây (đo ngày 30/12/2026) | 4,6 đến 9,3 ms một đường thẳng (chế độ batch) |
| Số lượt Claude phải gọi | Một lượt chạy một script cho cả bản vẽ | Một lượt cho mỗi lệnh, hoặc một lượt cho mỗi lô batch |
| Token | Tốn cho mã nguồn script và vài dòng kết quả | Tốn cho tham số và kết quả của từng lượt gọi |
| Phạm vi thao tác | Gần như toàn bộ mô hình đối tượng AutoCAD: lớp, block, thuộc tính, bảng, kích thước, hatch | Giới hạn trong các thao tác máy chủ MCP cung cấp |
| Đọc bản vẽ lớn | Đọc một lượt: 18.000 đối tượng trong 1,0 đến 1,1 giây (`read.survey`, đo ngày 30/12/2026). AutoCAD cũ hơn 2021 đọc từng đối tượng: 2,6 đến 3,9 ms mỗi đối tượng, bản vẽ 17.879 đối tượng hết 69 giây (đo ngày 15/12/2026) | Tùy thao tác máy chủ hỗ trợ |
| Yêu cầu | Windows, AutoCAD bản đầy đủ đang mở, Python | Cài và cấu hình máy chủ MCP |
| Không cần lập trình | Claude tự viết script; người dùng chỉ ra lệnh bằng lời | Có |
| Hiển thị trực tiếp | Có, hiện một lượt; hoặc từng nét với `connect(cham=0.05)` | Có |

Số đo trên AutoCAD 2027, Windows 11, ngày 15/12/2026, bằng `benchmark/do-toc-do.py`. Kết quả trên máy khác sẽ khác; chạy lại script để có số của máy mình. Phân tích đầy đủ: [docs/01_so-sanh-com-mcp.md](docs/01_so-sanh-com-mcp.md).

**Khuyến nghị:** dùng COM cho việc khối lượng lớn (dựng cả mặt bằng, đọc và bóc khối lượng cả bộ bản vẽ). Dùng MCP cho thao tác lẻ, khi cần chụp màn hình kiểm tra, hoặc khi môi trường không cho chạy Python.

## Yêu cầu

- Windows 10 hoặc 11 (dùng COM), hoặc macOS, Linux (dùng DXF, xem mục dưới).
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

## Chạy trên macOS

```bash
git clone https://github.com/andyluu98/autocad-com-claude.git
cd autocad-com-claude
python3 -m pip install -r requirements.txt     # pywin32 tự bỏ qua trên macOS
python3 examples/02_dung-mat-bang-nha.py       # ghi examples/mat-bang-nha.dxf, mở bằng AutoCAD for Mac
python3 examples/04_boc-khoi-luong-bang-ke.py examples/mau/bang-ke-mau.dxf
python3 examples/01_thong-ke-ban-ve.py duong-dan/ban-ve.dxf
```

- Bản vẽ DWG: mở trong AutoCAD for Mac, xuất DXF bằng lệnh `DXFOUT`, rồi đọc file `.dxf`. Cài ODA File Converter (miễn phí, có bản macOS) thì đọc thẳng `.dwg` được.
- `examples/mau/bang-ke-mau.dxf` là bản vẽ mẫu có bảng kê thật (AcDbTable, dữ liệu giả, cài sẵn 4 lỗi) để tập bóc khối lượng trên macOS.
- Trên Windows, đặt biến môi trường `ACADCOM_BACKEND=dxf` để ghi DXF thay vì vẽ vào AutoCAD.

## Dùng cùng Claude

Mở thư mục repo bằng Claude Code. Claude đọc `CLAUDE.md` và skill `autocad-com` trong `.claude/skills/`, từ đó tự viết và chạy script COM theo yêu cầu bằng lời. Ví dụ câu lệnh:

- "Đọc bản vẽ đang mở, thống kê lớp, block và các bảng kê. Chỉ đọc, không sửa."
- "Bóc khối lượng thép từ các bảng kê trong bản vẽ, tính lại từng tấm và xuất Excel các dòng lệch."
- "Mở bản vẽ mới, dựng mặt bằng nhà 6 x 18 m, 2 tầng, tường ngoài 200, tường ngăn 110."

Mẫu câu lệnh và quy trình làm việc: [docs/03_ra-lenh-cho-claude.md](docs/03_ra-lenh-cho-claude.md).

## Cấu trúc

```
acadcom/            Thư viện: kết nối, tự thử lại khi AutoCAD bận, hàm vẽ, đọc bảng, soát bảng kê
  core.py, read.py               COM (Windows): vẽ, đọc bản vẽ đang mở
  gom.py                         Gom nét, AutoCAD vẽ một lượt
  doc_lo.py                      Đọc cả Model Space một lượt
  nha.py                         Hàm vẽ nhà: trục, tường, cửa, thang, kích thước
  dxf.py, dxfread.py             DXF (macOS, Linux): vẽ ra file, đọc file DXF/DWG
  bom.py, chung.py               Soát bảng kê, hàm dùng chung
examples/
  01_thong-ke-ban-ve.py          Thống kê đối tượng, lớp, block, chữ (chỉ đọc)
  02_dung-mat-bang-nha.py        Dựng 4 mặt bằng nhà 8 x 20 m, 3 tầng và 1 hầm để xe
  03_tao-ban-ve-mau-bang-ke.py   Tạo bản vẽ mẫu có bảng kê vật tư (cài sẵn 4 lỗi để tập soát)
  04_boc-khoi-luong-bang-ke.py   Bóc và soát mọi bảng kê, xuất Excel
  mau/bang-ke-mau.dxf            Bản vẽ mẫu có bảng kê thật để tập trên macOS
benchmark/do-toc-do.py           Đo tốc độ COM (và MCP nếu có) trên máy của bạn
benchmark/do-doc-ban-ve.py       Đo tốc độ đọc một lượt và đọc từng đối tượng
benchmark/doi-chieu-doc.py       Đối chiếu kết quả hai cách đọc trên mọi loại đối tượng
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
