# Khuôn 5 Slide Present — Nhóm 3Kings

> Ảnh minh họa sử dụng trong slide đã được làm mờ biển số xe và khuôn mặt (`QCD-26` — `docs/evidence/`). File PDF xuất tại [docs/present.pdf](present.pdf).

## Slide 1: Nguồn dữ liệu, Clip & Pre-label
- **Gói dữ liệu:** 10 video đường phố VN khác nhau (`Creative Commons CC BY`, 0 Standard YouTube License, `code/prepare_dataset.py check` = `PASS`) → 10 clip × 20 JPG (4s @ 5fps, `1280×720`, tổng 200 frame; 2 overlap `c01, c02` + 8 riêng `c03–c10`).
- **Pre-label (`SegFormer Cityscapes`):** Trên `c03`: 13 track → Accept `0%`, Edit `15.4%`, Delete `84.6%`, 4 ID switch trước khi sửa; tổng `c01–c05` (36 track): Accept `11.1%`, Edit `16.7%`, Delete `72.2%`.
- **3 điểm model bỏ sót/sai chính:** (1) Không tách `lane` & `crosswalk`; (2) Nhận nhầm bảng hiệu/logo *VietinBank* thành `traffic_sign`; (3) Khoét lõm `drivable` theo xe máy & đứt ID (`10` cặp `QCV-21`).

## Slide 2: Quy trình & Phân vai (Đổi vai Round 1 ↔ Round 2)
- **Round 1:** Tạ Xuân Anh Vũ (`2A202603173`, Data Lead + Annotator `c01, c02, c03–c05, c08`) | Trần Anh Văn (`2A202603058`, Guideline Owner + Annotator `c01, c02, c05–c07`) | Đinh Hữu Minh (`2A202603129`, Pre-label/Reviewer + Annotator `c01, c02, c09–c10`).
- **Round 2:** Tạ Xuân Anh Vũ (Reviewer / QA Lead: QC2, `QCD-25..27`, `decision.md`) | Trần Anh Văn (Annotator v1 + Slide Lead) | Đinh Hữu Minh (Guideline Owner: `guideline_v1`, `changelog`, IAA v1).

## Slide 3: Đồng thuận `v0 → v1` (2 overlap clip `c01`, `c02` = 40 frame)
- **Mean Pairwise F1:** `c01`: `0.528 → 1.000` (`+0.472`) | `c02`: `0.348 → 1.000` (`+0.652`).
- **Kappa (`traffic_sign.group`, `lane.style/color`):** `0.000 → 1.000` | **ID switch:** `0 → 0` | **Flicker:** Văn `0.034 → 0.000`.
- **Bài học:** Chỉ số `drivable` ở `c01` đạt `1.000` ngay từ v0, nhưng `lane` (`0.000`) và `traffic_sign` (`0.152–0.250`) kéo tụt mạnh nếu không chốt rõ phạm vi đường không vạch & biển ngõ.

## Slide 4: 2 Edge Case tiêu biểu & Cập nhật Guideline (`v0 → v1`)
- **Edge case 1 (`EC-01`, `c01 f00–f19` — Loại B):** Đường phố không vạch sơn rõ (Văn vẽ `lane`, Vũ/Minh không) → `CR-3Kings-01`: chỉ vẽ `lane` khi thấy vạch sơn thật.
- **Edge case 2 (`EC-03`, `c02 f05–f15` — Loại B):** Xe máy chạy ngang che làn phải → `CR-3Kings-03`: kéo biên `drivable` nối thẳng tới mép đường, không khoét lõm theo xe.

## Slide 5: Quyết định QA & Bài học
- **Kiểm tra mẫu QC 2 (`64` nhãn ≥ 60) + `QCD-25..27`:** Lỗi nặng `0`, Lỗi chính `0.0% (0 ≤ 5%)`, Lỗi nhẹ `0`, Lỗi dữ liệu QCD `0 (PASS)`.
- **Quyết định:** **RELEASE** — đủ điều kiện bàn giao theo quy tắc Lab Day 20.
- **Bài học:** Pre-label giúp tạo khung `drivable` nhanh nhưng phải hậu kiểm chặt (`72.2%` box nhiễu) và đo IAA sớm để phát hiện lệch quy ước trước khi gán hàng loạt.
