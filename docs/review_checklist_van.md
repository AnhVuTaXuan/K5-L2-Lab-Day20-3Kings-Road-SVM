# Cách dùng guideline v0 trong nhóm 3Kings

Guideline là bản đề xuất để đọc chung, làm pilot rồi thống nhất trước Round 1; chưa phải toàn văn Road v2.0 hoặc bản coach đã duyệt. Các ngưỡng 5 frame/15 px trong mẫu cũ không có căn cứ trong file lab nên đã bỏ; mốc 5 frame của pipeline chỉ là cấu hình nối track tự động.

## Trước khi gán độc lập

1. Đọc guideline_v0.pdf; đối chiếu lớp/thuộc tính với Road v2.0 khi được coach phát. Các giá trị thuộc tính lấy từ mẫu repo và schema CVAT hiện có; HTML không liệt kê đầy đủ chúng.
2. Làm ba frame pilot đề xuất. Ghi quan sát thật, không sao chép các dòng ví dụ trong edge_cases.csv làm bằng chứng.
3. Thống nhất cách vẽ lane đôi, crosswalk theo cụm, box cụm đèn, drivable theo vùng đường rồi đóng băng v0.
4. Mỗi annotator cần bản overlap riêng, cùng video/pre-label. Hai overlap phải có task riêng cho mỗi annotator, tạo từ 20 JPG theo thứ tự. Ba task 50 frame hiện có là bản cũ, chưa phải dữ liệu mới.

## Khi review

- Kiểm mọi frame: xóa nhãn sai, sửa hình học/thuộc tính, thêm phần tử bỏ sót; không gán xe/người.
- Kiểm mỗi track: đúng đối tượng, bắt đầu/kết thúc và che khuất; chỉ Merge khi chắc cùng đối tượng.
- Pre-label có keyframe từng frame: sửa một frame không bảo đảm sửa các frame còn lại, nhất là unknown/outside.
- Crosswalk cần vẽ tay; biển ngoài STOP cũng cần bổ sung. Save thường xuyên; không ghi đè XML pre-label gốc.
- Review 10 track pre-label đầu: mỗi track một quyết định accept/edit/delete; missed đếm riêng đối tượng bỏ sót phải thêm. Với mẫu đủ 10 track: accept + edit + delete = 10. Không đưa missed vào mẫu số ba tỷ lệ trên.
- Ghi riêng Merge/Split và ID cũ/mới để kiểm tra kết quả so tự động sau đổi ID.

## Sau Round 1

Đo IAA v0 rồi triage; mục tiêu ít nhất 5 edge case thật, ít nhất 3 form và ít nhất 1 form được coach duyệt. Không tự điền Approve hay gọi dòng ví dụ là form đã gửi. Bản v1 chỉ viết sau quyết định duyệt.

QA sau Round 2: lấy mẫu ít nhất 60 nhãn. Có lỗi nặng hoặc lỗi chính trên 5% thì Rework; còn ca mơ hồ chờ quyết định thì Hold; không vướng các điều kiện trên thì Release. Nhảy hình học trên 10 px chỉ là QCV-23 khi không do chuyển động xe; cảnh báo script phải xác minh bằng ảnh.

Nguồn: Downloads/Lab_Day_20.html, mục 3, Task 1-6, mục 7. Đây là checklist thực hiện, chưa phải kết quả pilot/IAA/QC hay chấp thuận của coach.

Áp dụng [bản yêu cầu mới](lab_version.md): 2 overlap, 20 frame/clip, nguồn hợp lệ trước CVAT; kiểm QCD-25/26/27. Lỗi dữ liệu loại D ghi sources.csv.note. QCD-25 thiếu thông tin nguồn là Hold; nguồn không được phép phải loại.
