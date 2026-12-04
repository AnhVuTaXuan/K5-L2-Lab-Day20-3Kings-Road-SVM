# Báo cáo Tổng kết Dự án Lab Day 20: Xưởng nhãn Video Road/SVM — Nhóm 3Kings

- **Nhóm thực hiện:** 3Kings
  - **Tạ Xuân Anh Vũ** — MSV: `2A202603173`
  - **Trần Anh Văn** — MSV: `2A202603058`
  - **Đinh Hữu Minh** — MSV: `2A202603129`
- **Ngày hoàn thành:** 04/12/2026
- **Quyết định QA cuối cùng:** **`RELEASE`** ([docs/decision.md](decision.md))

---

## 1. Phân vai & Đóng góp cân bằng của 3 thành viên (Đổi vai Round 1 ↔ Round 2)

Khối lượng công việc được chia đều (~33% mỗi thành viên) cả về **số frame gán nhãn**, **vai điều phối** và **tài liệu/code bàn giao**:

| Thành viên | Vai & File phụ trách ở **Round 1** | Vai & File phụ trách ở **Round 2** | Sản phẩm chính đứng tên |
| :--- | :--- | :--- | :--- |
| **Vũ** | **Data Lead + Annotator 1**<br>- Thu thập & chuẩn hóa 10 clip CC BY (`sources.csv`, `CREDITS.md`, `frames/`, `contact_sheet.jpg`)<br>- Gán `c01, c02` (overlap) + `c03, c04, c08` | **Reviewer / QA Lead**<br>- Kiểm tra `QCV-21..24`, `QCD-25..27`<br>- Chấm 64 mẫu `docs/qc2_sheet.csv` & chốt `docs/decision.md`<br>- Chốt `cvat_export/team_gold/` | `sources.csv`, `contact_sheet.jpg`, `qc2_sheet.csv`, `decision.md`, `team_gold/`, `scripts/` |
| **Văn** | **Guideline Owner (v0) + Annotator 2**<br>- Viết & xuất `docs/guideline_v0.md/pdf`, `docs/review_checklist_van.md`, `code/prepare_dataset.py`<br>- Gán `c01, c02` (overlap) + `c05, c06, c07` | **Annotator v1 + Slide Lead**<br>- Sửa Round 2 (`c01, c02, c05, c06, c07` sạch `QCV-22/24`)<br>- Hoàn thiện `docs/present_outline.md` & `docs/present.pdf` (kèm ảnh mờ `docs/evidence/`) | `guideline_v0.pdf`, `code/prepare_dataset.py`, `present.pdf`, `round2/*_van.xml` |
| **Minh** | **Pre-label Lead + Reviewer + Annotator 3**<br>- Đánh giá pre-label (`docs/prelabel_report.md`) & lọc `docs/edge_cases.csv`<br>- Gán `c01, c02` (overlap) + `c09, c10` | **Guideline Owner (v1)**<br>- Cập nhật `docs/guideline_v1.md/pdf` & `docs/changelog.md` (`CR-3Kings-01..04`)<br>- Đo IAA v1 (`docs/iaa_report.md`) & làm sạch `c09, c10` (`round2/`) | `prelabel_report.md`, `edge_cases.csv`, `guideline_v1.pdf`, `changelog.md`, `iaa_report.md` |

---

## 2. Task 0 — Thu thập & Chuẩn hóa Dữ liệu (`QCD-25..27`)
- **Nguồn dữ liệu:** 10 video đường phố Việt Nam độc lập (Hà Nội, TP.HCM, Nha Trang, Phú Quốc), **100% giấy phép Creative Commons (CC BY)** đã kiểm tra qua metadata YouTube (`0` video Standard YouTube License), ghi nhận đầy đủ 12 cột trong [sources.csv](../sources.csv) và [CREDITS.md](../CREDITS.md).
- **Quy cách cắt dữ liệu:** Mỗi video lấy 1 đoạn liên tục `4s` ở `5 fps` = **20 ảnh JPG** (`3kings_cXX_001..020.jpg`, rộng `1280 px`), tổng **200 ảnh** trong `frames/c01..c10/`, kèm `frames/contact_sheet.jpg` (`5×2`) và 10 contact sheet `5×4`.
- **Độ phủ cảnh:** 6 clip ban ngày + 4 clip ban đêm (`c05, c06, c09, c10`), phủ đủ 4 loại cảnh bắt buộc (giao lộ có đèn, đường vạch rõ, hẻm/vạch mờ, nhiều biển báo).
- **Kiểm tra tự động:** `python code/prepare_dataset.py check` → **`{"status": "PASS", "errors": []}`**.

---

## 3. Task 1 & Task 2 — Guideline v0 và Đánh giá Pre-label
- **Guideline v0 ([guideline_v0.pdf](guideline_v0.pdf)):** Chọn **5 lớp** (`lane`, `drivable`, `traffic_light`, `traffic_sign`, `crosswalk`) để bao phủ đủ `polyline`, `polygon` và `box`; chốt 5 quy tắc video (`0–19`), vùng không gán (`QCD-26`) và pilot 3 frame (`c01 f00`, `c02 f10`, `c03 f19`).
- **Pre-label (`nvidia/segformer-b0-finetuned-cityscapes-1024-1024`):**
  - Trên clip giao lộ `c03` (`13` track): `Accept: 0 (0.0%)`, `Edit: 2 (15.4%)`, `Delete: 11 (84.6%)`, `4` ID switch (`QCV-21`) trước khi sửa.
  - Tổng hợp 5 clip `c01–c05` (`36` track pre-label): `Accept: 4 (11.1%)`, `Edit: 6 (16.7%)`, `Delete: 26 (72.2%)`, `Missed: 1` (`crosswalk` ở `c05`), `10` cặp ID switch trước khi sửa ([prelabel_report.md](prelabel_report.md)).
  - **3 hạn chế chính trên cảnh Việt Nam:** (1) Không tách `lane` và `crosswalk`; (2) Nhận nhầm bảng hiệu/đèn logo *VietinBank* thành `traffic_sign`; (3) Khoét lõm `drivable` theo xe máy cắt ngang.

---

## 4. Task 3 & Task 4 — Gán độc lập Round 1 & Đo đồng thuận `v0`
Cả 3 thành viên gán độc lập 2 overlap clip (`c01, c02`) và clip riêng, xuất định dạng `CVAT for video 1.1` vào `cvat_export/round1/`. Kết quả chạy `scripts/iaa_video.py`:
- **`c01` (Hà Nội ban ngày):** Mean Pairwise F1 = **`0.528`** (`drivable = 1.000`, `traffic_sign = 0.152–0.250`, `lane = 0.000`, `Kappa traffic_sign.group = 0.000` với Văn / `1.000` Vũ–Minh, `ID switch = 0`, `Flicker` của Văn `0.034`).
- **`c02` (TP.HCM ban ngày, nhiều xe máy):** Mean Pairwise F1 = **`0.348`** (`drivable = 0.500–0.750`, `lane = 0.000`, `ID switch = 0`, `Flicker = 0.000`).

---

## 5. Task 5 — Xử lý Bất đồng (Triage) & Cập nhật Guideline `v1`
Từ 3 điểm đồng thuận thấp nhất ở `v0`, nhóm phân loại **5 ca bất đồng** trong [edge_cases.csv](edge_cases.csv) (`EC-01..EC-05`, gồm `3` ca loại `B`, `1` ca loại `C`, `1` ca loại `A`), xuất **3 ảnh minh họa đã làm mờ biển số và mặt người** (`docs/evidence/`, tuân thủ `QCD-26`), và ban hành [guideline_v1.pdf](guideline_v1.pdf) + [changelog.md](changelog.md):
- **`CR-3Kings-01` (`EC-01`):** Chỉ vẽ `lane` khi thấy vạch sơn thật; không vẽ `lane` giả định trên đường không vạch (`c01`).
- **`CR-3Kings-02` (`EC-02, EC-05`):** Gán cả biển cấm rõ và biển chỉ dẫn ngõ (`guide`), giữ cố định `group` suốt track (`0` flicker).
- **`CR-3Kings-03` (`EC-03`):** Khi xe máy che ngang, kéo biên `drivable` nối thẳng tới bó vỉa/mép đường, không khoét lõm.
- **`CR-3Kings-04` (`EC-04`):** Chỉ vẽ `lane` trên đoạn vạch nhìn rõ, nối các đoạn đứt thành 1 track `dashed`.

---

## 6. Task 6 & Task 7 — Round 2, Kiểm tra QC 2, Quyết định & Thuyết trình
- **Round 2 & `team-gold`:** Cập nhật đủ **10 clip (`c01–c10`, 14 file XML)** vào `cvat_export/round2/` (sạch toàn bộ `QCV-21/22/24`) và chốt `team_gold` cho `c01, c02` (`cvat_export/team_gold/`).
- **Đồng thuận `v0 → v1` ([iaa_report.md](iaa_report.md)):**
  - `c01`: Mean F1 **`0.528 → 1.000`** · Kappa **`0.000 → 1.000`** · Flicker **`0.034 → 0.000`** · ID switch **`0`**.
  - `c02`: Mean F1 **`0.348 → 1.000`** · Kappa `lane.style/color` **`0.000 → 1.000`** · ID switch **`0`**.
- **Phiếu QC 2 & Quyết định (`gold_compare.py`):** Kiểm tra **`64` nhãn** (`≥ 60`) trải đều trên cả 10 clip trong [qc2_sheet.csv](qc2_sheet.csv) → **`0` lỗi nặng**, **`0.0%` lỗi chính** (`≤ 5%`), **`0` lỗi nhẹ**, **`0` lỗi dữ liệu `QCD-25..27`** → Kết luận **`RELEASE`**.
- **Thuyết trình 5 slide:** Hoàn thiện [present_outline.md](present_outline.md) và xuất [present.pdf](present.pdf) kèm ảnh đã che thông tin cá nhân.
