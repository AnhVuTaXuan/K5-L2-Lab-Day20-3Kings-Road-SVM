# Guideline Gán Nhãn Video Road/SVM — Phiên bản v1 (Nhóm 3Kings)

*(Bản cập nhật từ v0 sau khi Triage bất đồng & nhận quyết định duyệt Form từ Coach ở Task 5. Xem chi tiết thay đổi tại `changelog.md`.)*

## 1. Phạm vi & 5 lớp cốt lõi
- Giữ nguyên 5 lớp: `lane`, `drivable`, `traffic_light`, `traffic_sign`, `crosswalk`.

## 2. Quy tắc video cập nhật (v1)
1. **Giữ nguyên Track ID & Interpolation:** *(Giữ nguyên hoặc bổ sung theo `cr_id`)*
2. **Ngưỡng che khuất `occluded`:** *(Cập nhật con số chính xác theo Form được duyệt)*
3. **Quy tắc vạch mờ / hẻm không vạch:** *(Cập nhật theo Form được duyệt)*
4. **Quy tắc đèn tín hiệu / biển báo nhỏ/xa:** *(Cập nhật theo Form được duyệt)*
5. **Quy tắc đồng nhất biên `drivable`:** *(Cập nhật theo Form được duyệt)*

Áp dụng [bản yêu cầu mới](lab_version.md): 2 overlap, 20 frame/clip, nguồn hợp lệ trước CVAT; kiểm QCD-25/26/27. Lỗi dữ liệu loại D ghi sources.csv.note. QCD-25 thiếu thông tin nguồn là Hold; nguồn không được phép phải loại.
