# 3Kings - Lab Day 20 Road/SVM

**Nguồn đúng: Downloads/Lab_Day_20.html. Các hướng dẫn 50 frame/clip và 150 frame/người trước đây theo nhầm file đã hết hiệu lực.**

## Quy cách hiện tại

| Hạng mục | Yêu cầu |
| --- | --- |
| Nguồn | 10 video khác nhau; mỗi video chỉ lấy 1 đoạn |
| Mỗi đoạn | 4 giây, 5 fps, 20 JPG rộng 1280 px |
| Tổng | 200 frame; 2 overlap (40 frame) + 8 clip riêng (160 frame) |
| Annotator | 80 frame ở nhóm 5 người; 100 ở nhóm 4 người; nhóm 3Kings 3 người cần chốt cách kiêm vai |
| Bốn loại cảnh | Mỗi loại >=2: giao lộ có đèn, vạch rõ, hẻm/vạch mờ, nhiều biển |
| CVAT | Task từ 20 JPG, mỗi overlap mỗi annotator một task; frame 0-19 |
| Nộp nhãn | CVAT for video 1.1; không coi XML trợ lý AI sửa chung là gán độc lập |

## Bắt đầu ở đây

1. Đọc [yêu cầu mới và hiện trạng](docs/lab_version.md).
2. Hoàn thiện [sources.csv](sources.csv) từ 10 nguồn thật; xem [ghi công](CREDITS.md). Dòng PENDING không đủ điều kiện lên CVAT.
3. Chạy [code chuẩn bị dữ liệu](code/README.md): kiểm nguồn, xuất 20 JPG/clip, contact sheet; kiểm cấu trúc tự động không thay thế việc xác minh giấy phép thực tế.
4. Đọc [guideline v0](docs/guideline_v0.md), [PDF một trang](docs/guideline_v0.pdf) và [checklist review](docs/review_checklist_van.md); làm pilot rồi thống nhất quy tắc.
5. Gán độc lập cả 2 overlap rồi clip riêng; đo IAA, triage A-D, gửi form, cập nhật v1 sau coach duyệt, QA >=60 nhãn và QCD-25/26/27.

## Hiện trạng thực tế

Chưa xác minh đủ 10 video độc lập/nguồn/đoạn cắt. Ba task CVAT cũ là 50 frame theo file nhầm, giữ để tham khảo; chưa tính vào gói mới và chưa thay/xóa. Chưa có pilot, IAA, QC hay form duyệt thật theo bộ mới.

Các mẫu báo cáo trong docs/ đã cập nhật yêu cầu mới. Không đăng video/JPG có mặt, biển số hoặc GPS lên repo; dữ liệu lưu ở Drive lớp/nhóm. Ảnh vào slide/form/bảng chung phải che thông tin cá nhân.

## Gói nộp

sources.csv; frames/ (10x20); contact_sheet.jpg; guideline_v0.pdf và guideline_v1.pdf; changelog.md; cvat_export/; prelabel_report.md; iaa_report.md; edge_cases.csv; form ID; qc2_sheet.csv; decision.md; present.pdf; code/.

## Kiểm tra code

```bash
python3 code/prepare_dataset.py selftest
python3 code/prepare_dataset.py check
python3 scripts/check_tracks.py --file cvat_export/3kings_c01_van.xml --frames 20
```

Các script đo XML sẵn trong scripts/ do nhóm chuẩn bị, không phải code lớp phát. Đặt bản dùng để nộp dưới code/. Pipeline/nhãn cũ 50 frame được giữ để tham khảo; không dùng số liệu đó thay số liệu trên gói mới.
