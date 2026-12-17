---
name: autocad-com
description: Điều khiển AutoCAD đang mở trên Windows qua COM bằng Python (thư viện acadcom), hoặc ghi và đọc file DXF bằng ezdxf trên macOS, để dựng bản vẽ, đọc và thống kê bản vẽ, bóc và soát khối lượng từ bảng kê vật tư. Dùng khi người dùng muốn "vẽ trong AutoCAD", "dựng mặt bằng", "đọc bản vẽ đang mở", "bóc khối lượng", "soát bảng kê", "thống kê block, lớp", hoặc nhắc tới COM, ActiveX, pywin32 với AutoCAD.
---

# AutoCAD qua COM

## Khi nào dùng

- Dựng bản vẽ nhiều đối tượng (mặt bằng, chi tiết lặp): COM nhanh và tốn ít lượt gọi hơn MCP.
- Đọc, thống kê, bóc khối lượng cả bộ bản vẽ.
- Thao tác lẻ một hai đối tượng hoặc cần chụp màn hình: có thể dùng MCP AutoCAD nếu có.

## Windows hay macOS

- Windows có AutoCAD đang mở: COM (`Acad`), hình hiện dần trong AutoCAD.
- macOS, Linux (không có COM): `connect()` tự trả về `DxfCad`, ghi file `.dxf`; đọc bản vẽ từ file `.dxf` (người dùng xuất bằng `DXFOUT`) hoặc `.dwg` nếu có ODA File Converter.
- Script dựng bản vẽ viết bằng `connect()` và kết thúc bằng `cad.finish(path)` chạy được cả hai nơi. Script đọc dùng `open_for_read(...)`.

## Các bước

1. **Kết nối và xác định bản vẽ.**
   ```python
   import sys; sys.path.insert(0, r"<thu-muc-repo>")
   from acadcom import connect, open_for_read, bom, frame_of
   cad = connect(path="ket-qua.dxf")      # dung ban ve: COM neu co, khong thi DXF
   doc, read, ten = open_for_read("ten")  # doc: ten ban ve dang mo (COM) hoac duong dan .dxf/.dwg
   ```
   Chỉ dùng trên Windows: `from acadcom import Acad, retry, vec`; `cad.drawings()`, `cad.find("ten")`, `cad.active`.
2. **Đọc trước khi làm:** `read.survey(doc)` cho loại, lớp, block, chữ; `read.tables(doc)` cho bảng; `read.title_blocks(doc, ("TEN-BLOCK",))` cho khung tên. Bản vẽ lớn: lưu kết quả ra JSON.
3. **Bóc khối lượng:** `bom.check_table(rows)` cho từng bảng; gán bảng vào tờ bằng `read.frame_of(x, y, frames)`; nhân số bộ theo ghi chú dưới bảng; xuất Excel (xem `examples/04_boc-khoi-luong-bang-ke.py`).
4. **Dựng bản vẽ:** `cad.new_drawing()`, `cad.text_font("Arial")`, `cad.zoom(...)` tới vùng sẽ vẽ, `cad.layer(...)`, rồi `cad.line/pline/rect/arc/circle/text/dim/solid_hatch/table`; cuối cùng `cad.finish()` (COM: zoom hết, không lưu; DXF: lưu file). Thư viện tự zoom theo phần đã vẽ nên hình hiện dần; không vẽ thẳng qua `cad.ms.Add...` vì cách đó bỏ qua phần tự zoom và không chạy trên macOS. Dùng `cad.ox, cad.oy` để đặt nhiều hình cạnh nhau. Tường: hợp nhất hình chữ nhật bằng `shapely` rồi trừ lỗ cửa (xem `examples/02_dung-mat-bang-nha.py`).
5. **Kiểm tra:** in `cad.count`, thời gian chạy; đếm lại bằng `doc.ModelSpace.Count`.

## Lưu ý kỹ thuật

- Mọi lời gọi COM đặt trong `retry(lambda: ...)`, kể cả đọc thuộc tính như `doc.Name` (dùng `cad.name`).
- Tọa độ, vectơ: `vec(x, y, 0)`. Mảng đối tượng cho hatch: `objs([...])`.
- Góc trong `arc`, `Rotation` tính bằng radian.
- Căn giữa chữ: `Alignment = 10` rồi đặt `TextAlignmentPoint`.
- Kích thước theo tỷ lệ 1/100: `DIMSCALE = 100`, `DIMBLK = "ARCHTICK"`.
- `AcDbTable`: `GetText(hang, cot)` đọc, `SetText` ghi; nội dung MText cần `read.clean_mtext`.
- Khung tên thường là block có thuộc tính: `GetAttributes()` trả về tag và giá trị.

## Không làm

- Không sửa, không lưu, không ghi đè bản vẽ có sẵn khi chưa được yêu cầu.
- Không vẽ vào bản vẽ người dùng đang làm; luôn tạo tài liệu mới.
- Không đưa bản vẽ hay số liệu khách hàng vào repo.
