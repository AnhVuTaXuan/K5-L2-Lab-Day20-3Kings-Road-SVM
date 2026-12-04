# Guideline gán nhãn video Road/SVM - Nhóm 3Kings

| Thông tin | Nội dung |
| --- | --- |
| Phiên bản | **v0 - bản chốt thống nhất cho Round 1** |
| Ngày | 04/12/2026 |
| Thành viên | Vũ, Văn, Minh |
| Phạm vi hiện tại | `c01`, `c02` (2 overlap) · `c03–c10` (8 clip riêng; 10 video CC BY × 20 JPG = 200 frame) |
| Dữ liệu | 4 giây/clip · 5 fps · 20 frame (`0-19`, file `3kings_cXX_001..020.jpg`) · rộng 1280 px |

> **Đọc trước khi làm:** Cả nhóm đọc bản này, làm ba frame pilot ở mục 5 rồi thống nhất v0. Sau đó mỗi người review 2 overlap clip trên task riêng.
>
> **Nguồn và trạng thái:** Căn cứ mục 3, Task 1-3 và mục 7 của `Downloads/Lab_Day_20.html`. File lab yêu cầu chọn 4-5 lớp từ Road v2.0 nhưng không kèm toàn văn Road v2.0. Các cách vẽ chi tiết bên dưới là **quy ước v0 đề xuất của nhóm**, cần đối chiếu Road v2.0 khi có; chưa phải bản coach đã duyệt.

[Bản PDF một trang](guideline_v0.pdf) · [Checklist review CVAT](review_checklist_van.md)

## 1. Phạm vi gán nhãn

Chọn năm lớp: `lane`, `drivable`, `traffic_light`, `traffic_sign`, `crosswalk`.

- **Không gán:** xe và người; chữ giờ/tốc độ/GPS in trên hình, nắp capo, vết bẩn trên kính.
- Vùng không gán cụ thể của từng clip phải ghi trong `sources.csv.note`; phần tử bị các vùng này che không được suy đoán hoặc vẽ xuyên qua.
- **Không nhận thành phần tử đường:** bóng cây, mép bóng và watermark.
- **Lý do chọn:** Trong 10 clip đã chốt (`c01–c10`), có 6 clip ban ngày + 4 clip ban đêm (`c05, c06, c09, c10`), gồm đủ giao lộ có đèn (`c01, c03, c05, c09, c10`), đường vạch rõ (`c02, c03, c04, c07, c08`), vạch mờ/xe máy che (`c02, c06, c08, c10`) và nhiều biển báo (`c01, c04, c05, c07, c09`). Năm lớp này bao phủ đủ `polyline`, `polygon` và `box` để kiểm tra cả hình học, thuộc tính và giữ ID.
- Không khẳng định đủ năm lớp trong mọi clip.

## 2. Vẽ gì và điền thuộc tính nào?

| Nhãn | Hình học | Thuộc tính cần review |
| --- | --- | --- |
| `lane` | Polyline | `style`: `solid` / `dashed`; `color`: `white` / `yellow` |
| `drivable` | Polygon | Không có |
| `traffic_light` | Box | `color`: `red` / `yellow` / `green` / `off` / `unknown` |
| `traffic_sign` | Box | `group`: `prohibitory` / `danger` / `mandatory` / `guide` / `other` |
| `crosswalk` | Polygon | Không có |

### Làn đường - `lane`

Vẽ polyline giữa nét sơn. Một ranh giới làn dùng một track, **không tách từng đoạn sơn đứt**. Vạch đôi dùng hai polyline.

### Vùng lái - `drivable`

Vẽ polygon vùng mặt đường phía xe camera có thể đi tới về hình học, theo mép đường/dải phân cách.

- Không khoét lỗ theo xe đang chạy.
- Đèn đỏ không làm vùng đường mất đi.
- Phần bị che chỉ nối khi đủ bằng chứng.

### Đèn tín hiệu - `traffic_light`

Box ôm một cụm đèn tín hiệu nhìn thấy, không gồm cột. Một cụm dùng một track.

### Biển báo - `traffic_sign`

Box ôm mặt một biển báo, không gồm cột. Mỗi mặt biển dùng một track.

### Vạch người đi bộ - `crosswalk`

Polygon bao toàn bộ một cụm vạch sang đường, gồm khoảng trống giữa các sọc. **Không tách mỗi sọc thành track.**

## 3. Năm quy tắc video

### Quy tắc 1 - Giữ ID

Cùng phần tử giữ cùng ID trong clip dù vị trí/kích thước đổi.

- Chỉ **Merge** khi chắc cùng đối tượng.
- Không nối hai vạch hoặc hai cụm đèn khác nhau.
- Số ID giữa các annotator không cần trùng nhau.

### Quy tắc 2 - Che khuất

- Còn thấy một phần: bật `occluded`, sửa hình học theo bằng chứng.
- Mất hoàn toàn và không xác định được hình học: đặt `outside` ở frame đầu mất.
- Khi thấy lại: chỉ nối ID nếu chắc chắn; ca không chắc tạo track mới và ghi log.

**Không áp mốc 5 frame của tracker thành luật gán nhãn.**

### Quy tắc 3 - Bắt đầu track

Bắt đầu ở frame đầu nhận diện đủ lớp và hình học. Không đoán vật thể xa/mờ, không tự đặt ngưỡng 15 px.

| Hình học | Điều kiện tối thiểu |
| --- | --- |
| Polyline | Ít nhất 2 điểm |
| Polygon | Ít nhất 3 điểm |
| Box | Diện tích dương |

### Quy tắc 4 - Kết thúc track

Đặt `outside` tại frame đầu phần tử không còn hiện diện. Kiểm tra frame sau để nhãn không tự xuất hiện lại từ pre-label.

Nếu còn thấy ở frame `19`, giữ tới hết clip; không tạo frame `20`.

### Quy tắc 5 - Nhất quán theo thời gian

- Chỉ đổi thuộc tính khi bằng chứng đổi thật.
- Đèn đổi màu vẫn giữ ID, không flicker.
- `off` chỉ khi thấy đèn tắt; không rõ màu dùng `unknown`.
- Giữ thứ tự đỉnh nhất quán, kiểm tra mọi frame sau nội suy.

## 4. Review pre-label

**Giữ nguyên XML pre-label gốc.** Lưu bản đã sửa bằng tên khác.

| Giới hạn đã biết | Việc cần làm |
| --- | --- |
| YOLOP có thể nhầm curb/bóng và chia lane | Xóa nhãn sai, sửa hình học, kiểm tra ID |
| YOLO COCO chỉ hỗ trợ đèn và STOP | Bổ sung các biển bị bỏ sót |
| Chưa có pre-label crosswalk | Vẽ bổ sung polygon |
| `lane.style` / `lane.color` còn `unknown` | Điền giá trị khi đủ bằng chứng; ca mơ hồ ghi log |
| Biển quá mờ để phân nhóm | Ghi log; không dùng `other` để thay việc chưa phân loại được |
| Có keyframe ở mỗi frame | Sửa một frame phải kiểm lại các frame sau |

## 5. Pilot 3 frame trước khi gán Round 1

Mỗi thành viên gán thử 1 frame trong CVAT theo v0, ghi **clip/frame, lựa chọn, lý do** vào `docs/edge_cases.csv` (ít nhất 3 dòng):

| Người | Clip và frame | Điểm cần kiểm tra |
| --- | --- | --- |
| Vũ | `c01`, `f00` (`3kings_c01_001.jpg`) | Biển báo, vạch làn & biên vùng bị xe che |
| Văn | `c02`, `f10` (`3kings_c02_011.jpg`) | Vạch mờ, dải phân cách & xe máy che |
| Minh | `c03`, `f19` (`3kings_c03_020.jpg`) | Thuộc tính làn, đèn/biển & vùng không gán |

### Danh sách ca còn chưa rõ (cần thống nhất sau pilot / triage)

1. **Biên `drivable` khi không có bó vỉa** (ví dụ `c02, c08` có xe đỗ sát lề hoặc vỉa hè bằng mặt đường): lấy sát mép nhựa đường hay sát mép xe đỗ?
2. **Đèn tín hiệu ban đêm bị lóa hoặc có đồng hồ đếm giây** (`c05, c09, c10`): gộp cả hộp đếm giây vào box `traffic_light` hay tách riêng?
3. **Biển báo phụ dưới biển chính** (`c01, c04, c07`): gộp chung 1 box hay tách riêng, và biển quá mờ thì dùng `unknown` hay bỏ qua?
4. **Vạch làn bị xe máy che kín nhiều frame liên tiếp** (`c02, c10`): ngưỡng mất hẳn để chuyển từ `occluded` sang kết thúc track và mở track mới.

## 6. Đóng băng v0, cập nhật v1 và lưu file

1. Thống nhất và đóng băng v0 sau pilot.
2. Mỗi người làm **cả 2 overlap clip** trên task riêng; không xem/trao đổi bài nhau trước triage.
3. Sau v0, mọi thay đổi quy tắc đi qua form có bằng chứng, quy tắc cũ/mới và ảnh hưởng.
4. Chỉ cập nhật v1 sau coach **Approve**; changelog phải trỏ `cr_id`.
5. Chưa có form duyệt thì chưa có v1.

Mẫu tên bản sửa: `3kings_c01_van.xml`, `3kings_c02_van.xml` (hai overlap); clip riêng theo mã đã phân công. Frame XML là 0-19 tương ứng JPG 001-020.

## 7. Kiểm dữ liệu và phiên bản nguồn

Theo [yêu cầu mới](lab_version.md), cần 10 video khác nhau và sources.csv hợp lệ trước CVAT. Ba task 50 frame cũ chỉ là bản tham khảo, không phải gói mới. Năm lớp và các quy ước hình học ở đây vẫn là đề xuất; chọn lớp/lý do cuối cùng sau khi xem contact sheet của đủ bộ clip.

Triage phân loại A (người sai), B (quy tắc mơ hồ), C (ảnh khó), D (lỗi dữ liệu). Loại D ghi sources.csv.note và vùng không gán; không thay clip sau mốc 10:05 của buổi lab. Ảnh minh họa phải che mặt, biển số và GPS trước khi đưa vào slide/form/bảng chung.
