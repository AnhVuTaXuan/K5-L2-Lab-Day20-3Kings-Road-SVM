# Yêu cầu lab đang áp dụng

Nguồn đúng: `/Users/trananhvan/Downloads/Lab_Day_20.html`.

- 10 video gốc khác nhau; mỗi video chỉ lấy một đoạn 4 giây, 5 fps.
- Mỗi đoạn xuất 20 JPG rộng 1280 px: `frames/c01/3kings_c01_001.jpg` đến `_020.jpg`. Tổng 200 frame.
- 2 overlap clip (40 frame), mỗi annotator một task riêng cho từng overlap; 8 clip riêng (160 frame).
- Nhóm 5 người: annotator 2 clip riêng + 2 overlap = 80 frame. Nhóm 4 người: annotator 3 clip riêng + 2 overlap = 100 frame. Reviewer và guideline owner còn có clip riêng theo bảng chia của lab. Nhóm 3Kings có 3 người nên cách kiêm vai cần chốt riêng; file không quy định trường hợp 3 người.
- Ít nhất 2 giao lộ có đèn, 2 đường có vạch rõ, 2 hẻm/vạch mờ/không vạch, 2 đoạn nhiều biển. Nên có đêm/mưa. Một clip có thể có nhiều đặc điểm; không suy ra đã đủ các loại khi chưa kiểm dữ liệu.
- Có sources.csv hợp lệ trước khi đưa vào CVAT. Hai overlap phải gồm giao lộ có đèn và vạch mờ/xe máy che nhiều.
- Gán mọi frame, dùng track; xuất CVAT for video 1.1 dù task được tạo từ chuỗi ảnh.
- Dữ liệu gốc/ảnh chỉ lưu ở Drive lớp/nhóm, không đăng công khai. Ảnh vào slide/form/bảng chung phải che mặt, biển số, GPS.
- Task 5 có thêm loại D: lỗi dữ liệu; ghi note vào sources.csv và vùng không gán.
- Task 6 kiểm ≥60 nhãn từ clip riêng và QCD-25/26/27 trên toàn gói.
- Mẫu dưới 60: kiểm thêm; lỗi nặng: Rework, riêng QCD-25 thiếu thông tin nguồn: Hold; lỗi chính >5%: Rework; còn ca chờ duyệt: Hold; còn lại Release.

## Những gì đang có là bản cũ

Ba task CVAT 2812086, 2812087, 2812088 vẫn là video 10 giây, 50 frame theo file nhầm. Giữ để tham khảo, không tính là gói 200 frame mới. Chưa xóa hoặc ghi đè chúng. Bộ nhãn AI đã sửa không phải nhãn độc lập của các annotator và không được dùng làm kết quả IAA giả.

Hiện mới xác minh được một URL Creative Commons; chưa xác minh đủ 10 video độc lập hoặc timestamp video gốc của các bản quay. Không tự điền nguồn, giấy phép, kết quả pilot, QC hoặc quyết định coach.

Bản chuẩn bị mới sẽ đi qua `code/prepare_dataset.py`. Công cụ chặn nguồn thiếu/trùng, xuất đúng 20 JPG và tạo contact sheet. Không đổi các XML 50 frame thành 20 frame bằng cách bỏ ngẫu nhiên ảnh hoặc đổi số frame.

Nguồn HTML SHA-256: 589cc6624608807ffe4ce757f6605079953a76a8af74d28c8bcb14bef8cc1472
