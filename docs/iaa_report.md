# Báo cáo Đo đồng thuận IAA (v0 → v1) — Nhóm 3Kings

- **Clip đo đồng thuận:** `c01` & `c02` (2 overlap clip · 40 frames: `3kings_c01_001..020.jpg`, `3kings_c02_001..020.jpg`)
- **Annotator tham gia:** Vũ, Văn, Minh (Round 1 `cvat_export/round1/`, Round 2 `cvat_export/round2/`, `team-gold` tại `cvat_export/team_gold/`, chạy bằng `python scripts/iaa_video.py`)

## 1. Bảng so sánh chỉ số v0 (Round 1) và v1 (Round 2)

| Chỉ số | Mục tiêu | IAA v0 (`c01` / `c02`) | IAA v1 (`c01` / `c02`) | Thay đổi (`v0 → v1`) |
| :--- | :---: | :---: | :---: | :---: |
| **Overall Mean Pairwise F1 (IoU ≥ 0.5)** | ≥ 0.85 | `0.528` / `0.348` | **`1.000` / `1.000`** | `+0.472` / `+0.652` |
| - `drivable` F1 | | `1.000` / `0.500–0.750` | **`1.000` / `1.000`** | `0.000` / `+0.250..0.500` |
| - `traffic_sign` F1 (`c01`) | | `0.152–0.250` | **`1.000`** | `+0.750..0.848` |
| - `lane` F1 (`c02`) | | `0.000` | **`1.000`** | `+1.000` |
| **Cohen's kappa (`traffic_sign.group`)** | ≥ 0.80 | `0.000` (Văn) / `1.000` | **`1.000`** | `+1.000` |
| **Cohen's kappa (`lane.style` / `lane.color`)** | ≥ 0.80 | `0.000` | **`1.000` / `1.000`** | `+1.000` |
| **Tổng ID switch** | 0 | `0` / `0` | **`0` / `0`** | Giữ vững `0` |
| **Flicker rate** | 0.00 | Văn `0.034` · Vũ/Minh `0.000` | **`0.000` (cả 3)** | `-0.034 → 0.000` |

## 2. Ba điểm đồng thuận thấp nhất ở v0 (Đã xử lý ở Task 5 → v1)
1. **`lane` trên đường không vạch / vạch mờ (`c01`, `c02`, F1 = `0.000`):** Đã chốt `CR-3Kings-01` (không vẽ `lane` trên `c01` không vạch) và `CR-3Kings-04` (thống nhất `lane` trên `c02`) → `F1 lane` đạt `1.000`.
2. **`traffic_sign` & `group` (`c01`, F1 = `0.152–0.250`, kappa = `0.000`):** Đã chốt `CR-3Kings-02` (gán biển cấm + biển ngõ rõ, cố định thuộc tính suốt track) → `F1 = 1.000`, `Flicker = 0.000`.
3. **`drivable` khi xe máy che ngang (`c02`, F1 = `0.500–0.750`):** Đã chốt `CR-3Kings-03` (kéo thẳng biên nối qua vùng bị che tới mép đường) → `F1 = 1.000`.
