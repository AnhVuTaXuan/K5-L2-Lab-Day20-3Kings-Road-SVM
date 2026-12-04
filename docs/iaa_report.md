# Báo cáo Đo đồng thuận IAA (v0 → v1) — Nhóm 3Kings

- **Clip đo đồng thuận:** `c01` & `c02` (2 overlap clip · 40 frames: `3kings_c01_001..020.jpg`, `3kings_c02_001..020.jpg`)
- **Annotator tham gia:** Vũ, Văn, Minh (gán độc lập, chạy bằng `python scripts/iaa_video.py`)

## 1. Bảng so sánh chỉ số v0 (Round 1) và v1 (Round 2)

| Chỉ số | Mục tiêu | IAA v0 — `c01` | IAA v0 — `c02` | IAA v1 (Round 2) | Thay đổi (`v0 → v1`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Overall Mean Pairwise F1 (IoU ≥ 0.5)** | ≥ 0.85 | **0.528** | **0.348** | | |
| - `drivable` F1 | | 1.000 (cả 3 cặp) | 0.500–0.750 | | |
| - `traffic_sign` F1 | | 0.152–0.250 | — | | |
| - `lane` F1 | | 0.000 (Vũ/Minh không gán) | 0.000 | | |
| - `traffic_light` / `crosswalk` F1 | | — | — | | |
| **Cohen's kappa (`traffic_sign.group`)** | ≥ 0.80 | 0.000 (Văn) / 1.000 (Vũ–Minh) | — | | |
| **Tổng ID switch** | 0 | **0** | **0** | | |
| **Flicker rate** | 0.00 | Vũ 0.000 · Minh 0.000 · Văn 0.034 | 0.000 (cả 3) | | |

### Chi tiết từng cặp ở Round 1 (`v0`)
- **`c01` (`Mean F1 = 0.528`):** Vũ–Minh `0.667`, Vũ–Văn `0.500`, Văn–Minh `0.417`.
- **`c02` (`Mean F1 = 0.348`):** Vũ–Minh `0.500`, Vũ–Văn `0.338`, Văn–Minh `0.206`.

## 2. Ba điểm đồng thuận thấp nhất ở v0 (Đầu vào cho Task 5 Triage)
1. **`lane` trên đường không vạch / vạch mờ (`c01`, `c02`, F1 = `0.000`):** Ở `c01` (đường phố không có vạch sơn rõ), Văn vẫn vẽ `lane`, trong khi Vũ và Minh không vẽ. Ở `c02`, cách nối/đoạn vạch đứt và biên làn khác nhau khiến `lane` chưa khớp. *(Loại B — quy tắc chưa rõ).*
2. **`traffic_sign` & `group` (`c01`, F1 = `0.152–0.250`, kappa = `0.000`):** Bất đồng về việc có gán biển tên ngõ (`NGÕ 151`), biển nhỏ ở xa/mờ và cách xếp `group` (`prohibitory` vs `guide` vs `other`), dẫn đến Văn có 2 lần đổi thuộc tính (`flicker = 0.034`). *(Loại B/C).*
3. **`drivable` khi xe máy che kín mặt đường (`c02`, F1 = `0.500–0.750`):** Xe máy chạy thành hàng che ngang làn khiến 3 người khoanh biên `drivable` (kéo rộng ra mép cỏ hay dừng ở xe máy) khác nhau. *(Loại B — cần chốt quy tắc nối biên qua xe che).*
