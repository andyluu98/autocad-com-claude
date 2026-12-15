---
name: autocad-com
description: Điều khiển AutoCAD đang mở trên Windows qua COM bằng Python (thư viện acadcom) để dựng bản vẽ, đọc và thống kê bản vẽ, bóc và soát khối lượng từ bảng kê vật tư. Dùng khi người dùng muốn "vẽ trong AutoCAD", "dựng mặt bằng", "đọc bản vẽ đang mở", "bóc khối lượng", "soát bảng kê", "thống kê block, lớp", hoặc nhắc tới COM, ActiveX, pywin32 với AutoCAD.
---

# AutoCAD qua COM

## Khi nào dùng

- Dựng bản vẽ nhiều đối tượng (mặt bằng, chi tiết lặp): COM nhanh và tốn ít lượt gọi hơn MCP.
- Đọc, thống kê, bóc khối lượng cả bộ bản vẽ.
- Thao tác lẻ một hai đối tượng hoặc cần chụp màn hình: có thể dùng MCP AutoCAD nếu có.

## Các bước

1. **Kết nối và xác định bản vẽ.**
   ```python
   import sys; sys.path.insert(0, r"<thu-muc-repo>")
   from acadcom import Acad, retry, vec, read, bom
   cad = Acad()
   print(cad.drawings())            # danh sach ban ve dang mo
   doc = cad.find("ten")            # hoac cad.active, hoac cad.new_drawing()
   ```
2. **Đọc trước khi làm:** `read.survey(doc)` cho loại, lớp, block, chữ; `read.tables(doc)` cho bảng; `read.title_blocks(doc, ("TEN-BLOCK",))` cho khung tên. Bản vẽ lớn: lưu kết quả ra JSON.
3. **Bóc khối lượng:** `bom.check_table(rows)` cho từng bảng; gán bảng vào tờ bằng `read.frame_of(x, y, frames)`; nhân số bộ theo ghi chú dưới bảng; xuất Excel (xem `examples/04_boc-khoi-luong-bang-ke.py`).
4. **Dựng bản vẽ:** `cad.new_drawing()`, `cad.text_font("Arial")`, `cad.layer(...)`, rồi `cad.line/pline/rect/arc/circle/text/dim/solid_hatch`. Dùng `cad.ox, cad.oy` để đặt nhiều hình cạnh nhau. Tường: hợp nhất hình chữ nhật bằng `shapely` rồi trừ lỗ cửa (xem `examples/02_dung-mat-bang-nha.py`).
5. **Kiểm tra:** in `cad.count`, thời gian chạy; đếm lại bằng `doc.ModelSpace.Count`.

## Lưu ý kỹ thuật

- Mọi lời gọi COM đặt trong `retry(lambda: ...)`.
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
