# CLAUDE.md: quy tắc làm việc với AutoCAD qua COM

Repo này dùng Python và COM để điều khiển AutoCAD đang mở trên máy người dùng (Windows); trên macOS, cùng thư viện ghi và đọc file DXF bằng `ezdxf`. Đọc skill `.claude/skills/autocad-com/SKILL.md` trước khi viết script.

## Quy tắc bắt buộc

1. **Chỉ đọc là mặc định.** Với bản vẽ có sẵn, chỉ đọc. Sửa khi người dùng yêu cầu rõ; trước khi sửa, lưu bản sao (`doc.SaveAs` sang tệp mới có hậu tố ngày giờ) hoặc nhắc người dùng tự lưu.
2. **Vẽ mới trong tài liệu mới.** Dùng `cad.new_drawing()`, không vẽ vào bản vẽ người dùng đang làm.
3. **Không tự lưu, không ghi đè DWG** khi chưa được yêu cầu.
4. **Một script cho cả việc.** Viết script dùng vòng lặp và hàm dùng lại, chạy một lần; không gọi từng đối tượng qua nhiều lượt.
5. **Dùng thư viện `acadcom`.** Mọi lời gọi COM bọc trong `retry(...)` để tự thử lại khi AutoCAD bận. Tọa độ truyền bằng `vec(x, y, 0)`.
6. **Bản vẽ lớn:** đọc một lần, lưu ra JSON, xử lý tiếp từ JSON.
7. **Số liệu có nguồn.** Mọi khối lượng ghi rõ bảng (handle), dòng, tờ bản vẽ (mã trong khung tên). Số tự tính ghi công thức. Thiếu dữ liệu thì ghi "Cần xác nhận lại", không đoán.
8. **Kiểm tra sau khi chạy:** đếm lại số đối tượng đã tạo hoặc đọc lại giá trị vừa ghi; báo thời gian chạy.
9. **Dữ liệu khách hàng** không đưa vào repo. Tệp kết quả (`*.json`, `*.xlsx`) đã được `.gitignore` loại trừ.

## Lệnh hay dùng

```powershell
python examples/01_thong-ke-ban-ve.py "ten-ban-ve"
python examples/04_boc-khoi-luong-bang-ke.py "ten-ban-ve" ket-qua.xlsx "TEN-BLOCK-KHUNG-TEN"
```
