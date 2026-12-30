# Cài đặt

## 1. Chuẩn bị

| Thành phần | Yêu cầu |
|---|---|
| Hệ điều hành | Windows 10 hoặc 11 (COM). macOS, Linux: xem mục 6 |
| AutoCAD | Bản đầy đủ (AutoCAD, AutoCAD Architecture, Mechanical...). Không dùng được với AutoCAD LT. |
| Python | 3.10 trở lên, tải tại python.org; khi cài, chọn "Add Python to PATH" |
| Git | Để tải repo; có thể tải tệp ZIP thay thế |
| Claude | Claude Code (trong Claude Desktop hoặc dòng lệnh) |

## 2. Tải repo và cài thư viện

```powershell
git clone https://github.com/andyluu98/autocad-com-claude.git
cd autocad-com-claude
pip install -r requirements.txt
```

Thư viện được cài: `pywin32` (gọi COM, chỉ Windows), `openpyxl` (ghi Excel), `shapely` (hình học tường, diện tích phòng), `ezdxf` (ghi, đọc file DXF).

## 3. Kiểm tra kết nối

1. Mở AutoCAD, mở một bản vẽ bất kỳ hoặc để bản vẽ trống.
2. Chạy:

```powershell
python examples/01_thong-ke-ban-ve.py
```

Kết quả đúng: tên và thống kê đối tượng của bản vẽ đang hiển thị.

Nếu báo "Chua mo AutoCAD": AutoCAD chưa chạy, hoặc Python và AutoCAD chạy ở hai quyền khác nhau (một bên "Run as administrator"). Mở cả hai với cùng quyền.

## 4. Chạy các ví dụ

| Lệnh | Kết quả |
|---|---|
| `python examples/02_dung-mat-bang-nha.py` | Bản vẽ mới với 4 mặt bằng nhà 8 x 20 m, khoảng 10 giây |
| `python examples/03_tao-ban-ve-mau-bang-ke.py` | Bản vẽ mới có 2 bảng kê vật tư mẫu |
| `python examples/04_boc-khoi-luong-bang-ke.py Drawing3` | Excel tổng hợp và soát bảng kê của bản vẽ tên chứa "Drawing3" |
| `python benchmark/do-toc-do.py` | Số đo tốc độ trên máy của bạn |

Các ví dụ tạo bản vẽ mới không tự lưu. Lưu bằng lệnh SAVEAS trong AutoCAD nếu muốn giữ.

Thư viện gom các nét vẽ và giao cho AutoCAD vẽ một lượt khi script gọi `cad.finish()`, nên bản vẽ hiện ra cùng lúc. Muốn trình diễn từng nét, dùng `connect(cham=0.05)` (nghỉ 0,05 giây sau mỗi đối tượng). Cơ chế gom cần AutoCAD 2021 trở lên; bản cũ hơn tự chuyển sang vẽ từng nét.

## 5. Mở bằng Claude Code

Mở thư mục `autocad-com-claude` trong Claude Code. Claude tự đọc `CLAUDE.md` và skill `autocad-com`. Khi Claude xin quyền chạy lệnh `python`, đồng ý để Claude chạy script.

## 6. macOS

AutoCAD for Mac không có COM. Trên macOS, thư viện ghi và đọc file DXF bằng `ezdxf`, không cần mở AutoCAD trong lúc chạy.

1. Cài Python 3.10 trở lên (python.org hoặc Homebrew), rồi:
   ```bash
   git clone https://github.com/andyluu98/autocad-com-claude.git
   cd autocad-com-claude
   python3 -m pip install -r requirements.txt
   ```
2. Chạy thử:

| Lệnh | Kết quả |
|---|---|
| `python3 examples/02_dung-mat-bang-nha.py` | File `examples/mat-bang-nha.dxf`, mở bằng AutoCAD for Mac |
| `python3 examples/03_tao-ban-ve-mau-bang-ke.py` | File `examples/bang-ke-mau-ve.dxf` (bảng vẽ bằng đường kẻ và chữ) |
| `python3 examples/04_boc-khoi-luong-bang-ke.py examples/mau/bang-ke-mau.dxf` | Excel soát bảng kê, bắt đủ 4 lỗi cài sẵn |
| `python3 examples/01_thong-ke-ban-ve.py ban-ve.dxf` | Thống kê đối tượng, lớp, block, chữ |

3. Bản vẽ DWG: trong AutoCAD for Mac gõ `DXFOUT` để xuất DXF rồi đọc file `.dxf`. Hoặc cài ODA File Converter (miễn phí, có bản macOS) để thư viện tự chuyển `.dwg`.

Giới hạn trên macOS: không thấy hình hiện dần (file chỉ mở ra sau khi ghi xong); `ezdxf` không tạo được bảng AcDbTable thật nên bảng mới được vẽ bằng đường kẻ và chữ (bảng có sẵn trong bản vẽ vẫn đọc được).
