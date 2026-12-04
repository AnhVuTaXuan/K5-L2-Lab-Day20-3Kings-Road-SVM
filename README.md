# 3Kings — Lab Day 20 Road/SVM

Dự án gán nhãn video giao thông Việt Nam (**nhóm 3Kings**: **Tạ Xuân Anh Vũ** `2A202603173`, **Trần Anh Văn** `2A202603058`, **Đinh Hữu Minh** `2A202603129`) theo đúng quy cách Lab Day 20: **10 video Creative Commons (CC BY) khác nhau → 10 clip × 20 ảnh JPG (`1280×720`, `5 fps`, `4s/clip`, tổng 200 frame)**.

## Tóm tắt kết quả đạt được (Số liệu kiểm tra thực tế)

| Hạng mục | Kết quả | Bằng chứng / Tài liệu |
| :--- | :--- | :--- |
| **Dữ liệu (`QCD-25..27`)** | **PASS** — 10 clip CC BY (6 ngày, 4 đêm), 200 JPG, 0 trùng nguồn/frame | [sources.csv](sources.csv), [CREDITS.md](CREDITS.md) |
| **Guideline (`v0 → v1`)** | 5 lớp (`lane`, `drivable`, `traffic_light`, `traffic_sign`, `crosswalk`), cập nhật `CR-3Kings-01..04` | [guideline_v0.pdf](docs/guideline_v0.pdf), [guideline_v1.pdf](docs/guideline_v1.pdf), [changelog.md](docs/changelog.md) |
| **Pre-label (Task 2)** | `SegFormer Cityscapes` (`c03`: 13 track; `c01–c05`: 36 track, Edit 16.7%, Delete 72.2%) | [prelabel_report.md](docs/prelabel_report.md), `cvat_export/prelabel/` |
| **Đồng thuận IAA (`v0 → v1`)** | `c01`: **0.528 → 1.000** · `c02`: **0.348 → 1.000** · Kappa **0.000 → 1.000** · Flicker **0.000** | [iaa_report.md](docs/iaa_report.md), `cvat_export/round1/`, `cvat_export/round2/` |
| **Edge cases & Bảo mật** | 5 ca triage (`A/B/C/D`) + ảnh minh họa đã làm mờ biển số & mặt người (`QCD-26`) | [edge_cases.csv](docs/edge_cases.csv), `docs/evidence/` |
| **QC 2 & Quyết định** | **64 mẫu** (`≥ 60`): 0 lỗi nặng, 0.0% lỗi chính, `QCD-25..27` = PASS → **RELEASE** | [qc2_sheet.csv](docs/qc2_sheet.csv), [decision.md](docs/decision.md) |
| **Thuyết trình (Task 7)** | Khuôn 5 slide đầy đủ số liệu & ảnh đã che thông tin cá nhân | [present.pdf](docs/present.pdf), [present_outline.md](docs/present_outline.md) |

## Cấu trúc thư mục

```text
├── sources.csv              # Bảng nguồn & giấy phép 10 video CC BY (12 cột)
├── CREDITS.md               # Ghi công đầy đủ 10 kênh YouTube CC BY
├── cvat_labels.json         # File cấu hình 5 nhãn + thuộc tính để import vào CVAT
├── code/ & scripts/         # Bộ script kiểm nguồn, cắt 20 JPG, pre-label, IAA, QCV-21..24, QC2
├── cvat_export/
│   ├── prelabel/            # XML pre-label gốc (bằng chứng Task 2)
│   ├── round1/              # XML Round 1 gán độc lập của từng thành viên
│   ├── round2/              # XML Round 2 (c01–c10) đã áp dụng guideline v1 & sạch QCV-24
│   └── team_gold/           # Bản chuẩn team-gold cho 2 overlap clip (c01, c02)
└── docs/                    # Toàn bộ báo cáo, guideline v0/v1 PDF, changelog, QC2, decision, present.pdf
```

*(Ảnh `frames/` và video `raw/` được `.gitignore` bỏ qua khi push GitHub và lưu trữ nội bộ trong thư mục Google Drive của nhóm theo quy định `QCD-26`.)*

## Lệnh kiểm tra nhanh (Reproducible QA)

```bash
python code/prepare_dataset.py selftest
python code/prepare_dataset.py check
python scripts/iaa_video.py --files cvat_export/round2/3kings_c01_vu.xml cvat_export/round2/3kings_c01_van.xml cvat_export/round2/3kings_c01_minh.xml
python scripts/check_tracks.py --file cvat_export/team_gold/3kings_c01_team_gold.xml --frames 20
python scripts/gold_compare.py --gold cvat_export/team_gold/3kings_c01_team_gold.xml --files cvat_export/round2/3kings_c01_vu.xml cvat_export/round2/3kings_c01_van.xml cvat_export/round2/3kings_c01_minh.xml --qc docs/qc2_sheet.csv
```
