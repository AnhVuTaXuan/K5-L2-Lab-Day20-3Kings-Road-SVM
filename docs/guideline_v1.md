# Guideline gán nhãn video Road/SVM (v1) — Nhóm 3Kings

- **Phiên bản:** `v1` (cập nhật từ `v0` sau Task 5 Triage trên `c01`, `c02`)
- **Ngày:** 04/12/2026
- **Dữ liệu:** 10 video đường phố VN (CC BY) × 20 frame JPG (`0–19`, `1280×720`, `5 fps`), tổng 200 frame (`c01, c02` overlap; `c03–c10` clip riêng).

## 1. Năm lớp nhãn & thuộc tính bắt buộc
| Nhãn | Hình học | Thuộc tính | Quy tắc chuẩn hóa (`v1`) |
| :--- | :--- | :--- | :--- |
| `lane` | Polyline | `style` (`solid`/`dashed`), `color` (`white`/`yellow`) | **Chỉ vẽ khi thấy vạch sơn thật.** Không vẽ `lane` giả định trên đường không vạch (`CR-3Kings-01`). |
| `drivable` | Polygon | *(không)* | Bao sát mép nhựa đường / bó vỉa / dải phân cách. **Khi xe máy che ngang, kéo thẳng biên nối qua vùng bị che** thay vì khoét lõm (`CR-3Kings-03`). |
| `traffic_light` | Box | `color` (`red`/`yellow`/`green`/`off`/`unknown`) | Ôm cả cụm đèn (không lấy cột). Chỉ đổi `color` đúng frame đèn đổi màu thật. |
| `traffic_sign` | Box | `group` (`prohibitory`/`danger`/`mandatory`/`guide`/`other`) | Gán biển báo giao thông & biển chỉ dẫn đường/ngõ nhìn rõ (`CR-3Kings-02`); **giữ nguyên `group` xuyên suốt track** (0 flicker). Bỏ biển quảng cáo/quá mờ. |
| `crosswalk` | Polygon | *(không)* | Bao trọn cụm vạch qua đường (không tách từng sọc). |

## 2. Năm quy tắc video (giữ nguyên từ v0 + siết chặt QCV-21..24)
1. **Giữ ID:** Cùng 1 phần tử giữ 1 ID suốt clip (`0–19`).
2. **Che khuất:** Thấy một phần → `occluded="1"`; mất hẳn → `outside="1"` tại frame đầu mất; thấy lại chắc cùng vật thì nối ID.
3. **Bắt đầu track:** Frame đầu nhìn rõ đủ lớp và hình học (`polyline ≥ 2`, `polygon ≥ 3`, `box > 0`).
4. **Kết thúc track:** `outside="1"` khi ra khỏi khung; còn ở frame `19` thì giữ hết `19`.
5. **Nhất quán thời gian:** Không flicker thuộc tính; mọi khoảng trống giữa các frame đều phải gán `occluded` hoặc nội suy liên tục (0 cảnh báo `QCV-24`).

## 3. Vùng không gán & Quyền riêng tư (`QCD-25..27`)
- Không gán xe, người, chữ giờ/tốc độ/GPS, nắp capo, vết bẩn kính lái, đèn trang trí.
- Mọi ảnh đưa lên slide/form/báo cáo phải làm mờ biển số, mặt người và che GPS (`QCD-26`).
