# Báo cáo Đo đồng thuận IAA (v0 → v1) — Nhóm 3Kings

- **Clip đo đồng thuận:** 2 overlap clip, mỗi clip 20 frame; chưa chốt mã clip/nguồn
- **Annotator tham gia:** Chưa xác nhận đã gán độc lập; dùng `python scripts/iaa_video.py`)

## 1. Bảng so sánh chỉ số v0 (Round 1) và v1 (Round 2)

| Chỉ số | Mục tiêu | IAA v0 (Round 1) | IAA v1 (Round 2) | Thay đổi (`v0 → v1`) |
| :--- | :---: | :---: | :---: | :---: |
| **Overall F1 (IoU ≥ 0.5)** | ≥ 0.85 | | | |
| - `traffic_light` F1 | | | | |
| - `traffic_sign` F1 | | | | |
| - `drivable` F1 | | | | |
| - `crosswalk` F1 | | | | |
| **Độ lệch Polyline `lane` (px)** | ≤ 5.0 px | | | |
| **Cohen's kappa (`traffic_light.color`)** | ≥ 0.80 | | | |
| **Cohen's kappa (`lane.style`)** | ≥ 0.80 | | | |
| **Cohen's kappa (`traffic_sign.group`)** | ≥ 0.80 | | | |
| **Tổng ID switch** | 0 | | | |
| **Flicker rate** | 0.00 | | | |

## 2. Ba điểm đồng thuận thấp nhất ở v0 (Đầu vào cho Task 5 Triage)
1. *(Điền lớp/thuộc tính có F1 hoặc kappa thấp nhất + nguyên nhân sơ bộ)*
2. *(Điền điểm thứ 2)*
3. *(Điền điểm thứ 3)*

Báo cáo riêng từng overlap và loại cảnh, so v0/v1 trên cùng dữ liệu. Nếu tính tay: 10 frame cách đều, 5 frame mỗi overlap. Nhãn trợ lý AI sửa chung không thay thế các bản annotator độc lập.
