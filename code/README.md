# Code cho bản lab mới

Chạy ở gốc repo; cần Python, Pillow và ffmpeg. Kiểm và giữ dữ liệu trong thư mục Drive lớp/nhóm, không commit JPG/video.

```bash
python3 code/prepare_dataset.py selftest
python3 code/prepare_dataset.py check
python3 code/prepare_dataset.py prepare --ffmpeg /duong/dan/ffmpeg
python3 code/check_tracks.py --file cvat_export/3kings_c01_van.xml --frames 20
```

`sources.csv` phải có đủ 10 nguồn hợp lệ trước prepare. scene dùng các tag cách nhau bằng dấu chấm phẩy: giao_lo_den;vach_ro;hem_vach_mo;nhieu_bien. Kiểm >=2 mỗi nhóm cảnh, đúng 2 overlap. Kiểm trùng video YouTube bỏ qua tham số t/start. Đây là kiểm cấu trúc; người phải kiểm thực tế giấy phép, sự đồng ý, góc quay, độ phân giải gốc, tai nạn, tua nhanh, riêng tư và lựa chọn overlap.

Thư mục frames/c01 có 20 JPG 001-020; trong CVAT là frame 0-19. Tạo task từ 20 JPG hoặc ZIP của đúng chuỗi này, sắp xếp theo tên. Dùng Track và xuất CVAT for video 1.1. Không upload CSV chưa đủ nguồn vào task thật.

Các script IAA/prelabel_acceptance/check_tracks/gold_compare đã có bản tự chứa trong code/ kèm cvat_common.py, dùng XML 20 frame. Đây là code nhóm chuẩn bị, không phải lớp phát. Chưa tính số liệu mới từ nhãn AI chung.

Kiểm nguồn trong CSV QC: QCD-25 thiếu thông tin dùng status=missing_source để Hold, nguồn bị cấm dùng status=forbidden với severity=critical để Rework/loại clip. Dòng QCD không cộng vào số nhãn mẫu.
