# Báo cáo đánh giá Pre-label (Task 2 — Nhóm 3Kings)

- **Clip thử nghiệm:** Chưa chọn: 1 clip hợp lệ 20 frame, ưu tiên clip riêng có giao lộ
- **Model sử dụng:** Chưa chạy theo gói mới. YOLOP + YOLO11 đã chạy trên bộ 50 frame cũ, không tính là kết quả mới.
- **Số track đánh giá:** 10 track đầu tiên (chạy bằng `python scripts/prelabel_acceptance.py --pre ... --edited ... --max-tracks 10`)

## 1. Bảng thống kê Accept / Edit / Delete / Missed

| Hạng mục | Số lượng (track) | Tỉ lệ (%) | Ghi chú |
| :--- | :---: | :---: | :--- |
| **Accept** (giữ nguyên) | | | |
| **Edit** (sửa hình học / thuộc tính) | | | |
| **Delete** (xóa vì sai / thừa) | | | |
| **Missed** (model bỏ sót, vẽ thêm) | | — | |
| **ID switch trước khi sửa** | | — | |

## 2. Ba chỗ model bỏ sót / sai nặng nhất (Đưa vào Edge-case)
1. *(Ví dụ: Model không nhận diện được màu đèn `traffic_light.color` -> phải gán tay).*
2. *(Ví dụ: Model bỏ sót `lane` bị mờ hoặc mất một phần khi xe máy cắt ngang).*
3. *(Ví dụ: Model gán nhầm biển quảng cáo hoặc không phân biệt được `traffic_sign.group`).*

## 3. Quyết định Pre-label cho Round 1
- **Lựa chọn:** *(Dùng pre-label nào cho lớp nào, lớp nào vẽ tay từ đầu)*
- **Lý do (2 dòng):** *(Điền lý do có số liệu)*
