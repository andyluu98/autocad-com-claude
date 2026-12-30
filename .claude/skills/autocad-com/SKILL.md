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

- Windows có AutoCAD đang mở: COM (`Acad`), hình hiện một lượt trong AutoCAD.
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
2. **Đọc trước khi làm:** `read.survey(doc)` cho loại, lớp, block, chữ; `read.tables(doc)` cho bảng; `read.title_blocks(doc, ("TEN-BLOCK",))` cho khung tên. Ba hàm này đọc cả bản vẽ một lượt (18.000 đối tượng: 0,4 đến 1,1 giây); không tự viết vòng lặp `ms.Item(i)` để thống kê vì mỗi đối tượng tốn vài mili giây. Khi đọc bản vẽ không ở phía trước, thư viện đưa bản vẽ đó lên rồi trả lại bản vẽ cũ. Bản vẽ lớn: lưu kết quả ra JSON.
3. **Bóc khối lượng:** `bom.check_table(rows)` cho từng bảng; gán bảng vào tờ bằng `read.frame_of(x, y, frames)`; nhân số bộ theo ghi chú dưới bảng; xuất Excel (xem `examples/04_boc-khoi-luong-bang-ke.py`).
4. **Dựng bản vẽ:** `cad.new_drawing()`, `cad.text_font("Arial")`, `cad.zoom(...)` tới vùng sẽ vẽ, `cad.layer(...)`, rồi `cad.line/pline/rect/arc/circle/text/dim/solid_hatch/table`; cuối cùng `cad.finish()` (COM: zoom hết, không lưu; DXF: lưu file). Không vẽ thẳng qua `cad.ms.Add...` vì cách đó bỏ qua phần gom nét nên chậm, và không chạy trên macOS. Dùng `cad.ox, cad.oy` để đặt nhiều hình cạnh nhau. Tường: hợp nhất hình chữ nhật bằng `shapely` rồi trừ lỗ cửa (xem `examples/02_dung-mat-bang-nha.py`).
   Mặt bằng nhà: ưu tiên `nha` (`from acadcom import nha`), mỗi lời gọi ra cả cụm nét: `nha.bat_dau(cad)`, `truc(cad, xs, ys)`, `tuong(cad, x0, y0, x1, y1, day, lo=[(tu, den)])`, `cua_di(cad, x, y, rong, dong=0, mo=90)`, `cua_so(cad, x0, y0, x1, y1)`, `thang(cad, x, y, dai, rong, bac)`, `chu(cad, [(s, x, y)], h)`, `kich_thuoc(cad, diem, tim, cach, doc=False)`. Mẫu: `benchmark/so-sanh-token/ve_com_toi_uu.py`.
5. **Kiểm tra:** in `cad.count`, thời gian chạy; đếm lại bằng `doc.ModelSpace.Count`.

## Tiết kiệm token

- Viết một script có vòng lặp cho cả bản vẽ; không gọi công cụ cho từng nét. Script chỉ in vài dòng tóm tắt, không in danh sách đối tượng.
- Người dùng muốn xem vẽ từng nét: `connect(cham=0.05)` (nghỉ 0,05 giây sau mỗi đối tượng). Hình hiện trong AutoCAD, không tốn thêm token.
- Mặc định thư viện gom mọi nét và AutoCAD vẽ một lượt khi gọi `cad.finish()`; không cần chọn chế độ. Luôn kết thúc bằng `cad.finish()`. Đọc lại bản vẽ qua `cad.ms`, `cad.doc` (tự vẽ hết lô trước khi đọc), không giữ biến `ms`, `doc` lấy từ trước khi vẽ. Cả lô là một bước Undo.
- Tô vật liệu: `cad.hatch(cad.rect(...), "ANSI31", 20)`; cột đặc: mẫu `"SOLID"`.
- Không chụp màn hình sau từng bước. Kiểm bằng số đếm; cần nhìn thì chụp một ảnh ở cuối (ảnh 1400 x 1487 px tốn 2.700 token).
- Sửa một chỗ: sửa đúng dòng trong script rồi chạy lại, không viết lại cả script.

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
