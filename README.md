# K5-L2-Lab-Day20-3Kings-Road-SVM

Repository thực hành **Lab Ngày 20: Xưởng nhãn video Road/SVM** của nhóm **3Kings** (3 thành viên: **Vũ** - Nhóm trưởng, **Văn**, **Minh**).

## Tài liệu để cả nhóm bắt đầu review

- **[Đọc guideline v0 trên GitHub](docs/guideline_v0.md)** - lớp nhãn, cách vẽ, quy tắc track và phân công pilot.
- **[Mở PDF một trang](docs/guideline_v0.pdf)** - bản gọn để gửi nhóm hoặc in.
- **[Checklist review CVAT](docs/review_checklist_van.md)** - các bước thực hiện và cách ghi số liệu thật.

Guideline v0 hiện là bản đề xuất: cả nhóm đọc, làm pilot rồi thống nhất trước Round 1. Chưa có quyết định duyệt để phát hành v1.

## Cấu trúc thư mục

- `scripts/`: Bộ 5 script Python (chỉ dùng thư viện chuẩn Python + `ffmpeg`) phục vụ cắt clip, đánh giá pre-label, đo đồng thuận (IAA), kiểm tra track QCV-21..24 và đối chiếu `team-gold` / ra quyết định Release-Hold-Rework.
- `docs/`: Toàn bộ tài liệu guideline (`v0`, `v1`, `changelog`), báo cáo (`prelabel_report`, `iaa_report`), nhật ký (`edge_cases.csv`, `qc2_sheet.csv`), memo quyết định (`decision.md`) và dàn ý slide (`present_outline.md`).
- `cvat_export/`: Chứa các file export định dạng **CVAT for video 1.1 (`.xml`)** của từng annotator và `team-gold`.
- `data/`: Thư mục chứa video thô và clip đã cắt (`*.mp4` được ignore bởi `.gitignore`, không push lên GitHub).

## Kiểm tra nhanh bộ script

Chạy tự kiểm tra (`--selftest`) cho toàn bộ 5 script:

```bash
python scripts/make_clips.py --selftest
python scripts/prelabel_acceptance.py --selftest
python scripts/iaa_video.py --selftest
python scripts/check_tracks.py --selftest
python scripts/gold_compare.py --selftest
```

## Quy trình sử dụng nhanh

1. **Cắt 10 clip chuẩn (10s, 5 fps, 1280px):**
   ```bash
   python scripts/make_clips.py cut --input data/raw/video.mp4 --start 00:01:25 --output data/clips/clip_01_overlap.mp4
   ```
2. **Đo pre-label acceptance (Task 2):**
   ```bash
   python scripts/prelabel_acceptance.py --pre cvat_export/clip01_pre.xml --edited cvat_export/3kings_clip01_van.xml --max-tracks 10
   ```
3. **Đo đồng thuận IAA v0 / v1 (Task 4 & Task 6):**
   ```bash
   python scripts/iaa_video.py --files cvat_export/3kings_clip01_vu.xml cvat_export/3kings_clip01_van.xml cvat_export/3kings_clip01_minh.xml
   ```
4. **Kiểm tra tự động QCV-21..24 (Task 6):**
   ```bash
   python scripts/check_tracks.py --file cvat_export/3kings_clip04_van.xml
   ```
5. **So với `team-gold` & quyết định Release/Hold/Rework (Task 6):**
   ```bash
   python scripts/gold_compare.py --gold cvat_export/3kings_clip01_team_gold.xml --files cvat_export/3kings_clip01_vu.xml cvat_export/3kings_clip01_van.xml cvat_export/3kings_clip01_minh.xml --qc docs/qc2_sheet.csv
   ```
