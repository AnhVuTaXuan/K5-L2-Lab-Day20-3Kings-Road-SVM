> **BẢN CŨ - theo link nhầm.** Các clip 50 frame dưới đây chỉ để tham khảo; không phải gói mới. Xem [yêu cầu mới](lab_version.md).

# Ba clip Văn chuẩn bị

Đã chọn từ 4 bản quay màn hình người dùng cung cấp ngày 04/12/2026. Thời gian dưới đây tính từ đầu file MOV, không phải thời gian video YouTube.

| Clip | File quay màn hình | Đoạn chọn | Nội dung |
| --- | --- | --- | --- |
| clip_01_overlap.mp4 | Screen Recording 2026-12-04 at 10.46.15.mov | 00:40–00:50 | Crosswalk rõ ở tiền cảnh, đèn đỏ và biển báo; xe cắt ngang che khuất, phù hợp overlap khó |
| clip_04_van.mp4 | Screen Recording 2026-12-04 at 10.48.33.mov | 00:18–00:28 | Vạch trắng đứt, vùng lái dưới đường sắt trên cao; bóng râm và xe che vạch |
| clip_05_van.mp4 | Screen Recording 2026-12-04 at 10.51.29.mov | 00:02–00:12 | Vạch vàng đôi rõ, đường thoáng, vùng lái và giao lộ |

Cả ba clip chuẩn hóa 10 giây, 5 fps, 50 frame, rộng 1280 px, MP4 H.264, không âm thanh. Clip overlap được cắt bỏ vùng đen và phần giao diện ngoài khung video; giữ watermark trong nội dung. Hai clip riêng giữ nguyên khung nội dung rồi thu nhỏ. Video 10.50.20 giữ nguyên trên Desktop để dự phòng vì vạch mờ hơn.

Chưa xác nhận được thao tác chuyển làn rõ trong các đoạn đã chọn; không ghi nhãn bối cảnh là chuyển làn. Đây là 3 đoạn trích, chưa có bằng chứng là 3 video gốc độc lập.

## Nguồn và ghi công

Video YouTube được người dùng cung cấp và đã kiểm tra giấy phép trực tiếp: “Exploring HANOI - Scenic Downtown Driving Tour - Vietnam 4K”, kênh Vietnam Silent Routes, ngày đăng 05/12/2024, https://www.youtube.com/watch?v=-dmbiBVPVZg — Creative Commons Attribution (CC BY, cho phép tái sử dụng).

Tên video này xuất hiện trên giao diện trong file 10.46.15. Các bản quay còn lại có hình thức và watermark tương tự nhưng chưa có URL hoặc timestamp gốc đủ để xác minh chúng cùng nguồn. Không tự gán giấy phép CC BY cho hai file còn lại khi chưa đối chiếu được nguồn.

Bản MOV gốc của ba clip đã chọn được giữ tại data/raw/. Clip chuẩn ở data/clips/. Thông số và lệnh xử lý thực tế được lưu tại data/review/selection.json.

## Bước kế tiếp

Chạy pipeline pre-label trên clip_01_overlap trước, xuất CVAT for video 1.1 có track, kiểm tra import đúng 50 frame rồi chạy hai clip riêng. Báo cáo này chỉ bàn giao phần chọn và chuẩn hóa video; chưa có XML pre-label.
