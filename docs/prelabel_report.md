# Báo cáo đánh giá Pre-label (Task 2 — Nhóm 3Kings)

- **Clip thử nghiệm chính:** `c03` (clip riêng ban ngày tại Hà Nội, 20 frame) và đối chiếu thêm trên `c01, c02, c04, c05` (tổng 100 frame).
- **Model sử dụng:** `nvidia/segformer-b0-finetuned-cityscapes-1024-1024` (qua `scripts/prelabel_cvat.py`) sinh XML `CVAT for video 1.1` cho `drivable`, `traffic_light`, `traffic_sign`.
- **Script đánh giá:** `python scripts/prelabel_acceptance.py --pre cvat_export/prelabel/3kings_cXX_pre.xml --edited cvat_export/3kings_cXX_vu.xml`

## 1. Bảng thống kê Accept / Edit / Delete / Missed

### Trên clip thử nghiệm `c03` (13 track pre-label)
| Hạng mục | Số lượng (track) | Tỉ lệ (%) | Ghi chú |
| :--- | :---: | :---: | :--- |
| **Accept** (giữ nguyên) | 0 | 0.0% | `drivable` đều cần lấp vết khoét do xe máy che |
| **Edit** (sửa hình học / thuộc tính) | 2 | 15.4% | Sửa `drivable` + gộp ID switch `traffic_sign` |
| **Delete** (xóa vì sai / thừa) | 11 | 84.6% | Nhiễu biển quảng cáo / detection ngắn < 4 frame |
| **Missed** (model bỏ sót, vẽ thêm) | 2+ | — | Model Cityscapes không xuất `lane` (2 vạch đứt trắng) & `crosswalk` |
| **ID switch trước khi sửa** | 4 | — | `check_tracks.py` bắt `QCV-21` trên `3kings_c03_pre.xml` (`10->14->18->41`, `29->42`) |

### Tổng hợp trên toàn bộ 5 clip của Vũ (`c01–c05`, 36 track pre-label)
| Clip | Pre-label tracks | Accept | Edit | Delete | Missed (đã bổ sung) | ID switch (`QCV-21`) trước khi sửa |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `c01` | 9 | 0 (0.0%) | 2 (22.2%) | 7 (77.8%) | 0 *(còn biển NGÕ 151)* | 4 |
| `c02` | 2 | 0 (0.0%) | 1 (50.0%) | 1 (50.0%) | 0 *(thiếu 2 `lane`)* | 0 |
| `c03` | 13 | 0 (0.0%) | 2 (15.4%) | 11 (84.6%) | 0 *(thiếu 2 `lane`)* | 4 |
| `c04` | 3 | 1 (33.3%) | 0 (0.0%) | 2 (66.7%) | 0 *(thiếu 2 `lane`)* | 0 |
| `c05` | 9 | 3 (33.3%) | 1 (11.1%) | 5 (55.6%) | 1 (`crosswalk`) | 2 |
| **Tổng (`c01–c05`)** | **36** | **4 (11.1%)** | **6 (16.7%)** | **26 (72.2%)** | **1** | **10** |

## 2. Ba chỗ model bỏ sót / sai nặng nhất (Đưa vào Edge-case)
1. **Không tách được `lane` và `crosswalk`:** SegFormer Cityscapes gộp toàn bộ mặt đường thành 1 lớp `road` (`drivable`), bỏ sót hoàn toàn vạch làn (`c02, c03, c04`) và vạch sang đường (`c05`).
2. **Nhận nhầm biển quảng cáo & đèn trang trí thành `traffic_sign`:** Ở cảnh Việt Nam, model bắt nhầm bảng hiệu cửa hàng (`c01`) và logo đèn cột điện *VietinBank* (`c05`) làm tỉ lệ `Delete` lên tới 72.2%.
3. **Khoét lõm `drivable` theo xe máy & đứt ID (`QCV-21`):** Xe máy cắt ngang làm polygon `drivable` bị thu hẹp (`c02`) hoặc khoét hình chữ V (`c01, c03, c04, c05`), đồng thời sinh ra 10 cặp ID switch trên `traffic_sign`/`traffic_light`.

## 3. Quyết định Pre-label cho Round 1
- **Lựa chọn:** Dùng pre-label SegFormer làm khung nền cho `drivable` và `traffic_sign`/`traffic_light` (đã qua bước lọc nhiễu + gộp ID bằng `scripts/refine_vu_labels.py`), còn `lane`, `crosswalk` và thuộc tính chi tiết (`group`, `color`) gán/kiểm trực tiếp trong CVAT.
- **Lý do (2 dòng):** Pre-label giúp tạo sẵn `drivable` bám mép đường với tỉ lệ `Accept + Edit = 27.8%` trên `c01–c05`, giảm công vẽ đa giác từng frame; tuy nhiên bắt buộc phải review xóa `72.2%` box nhiễu và vẽ bù `lane`/`crosswalk` bị bỏ sót.
