# Guideline Gán Nhãn Video Road/SVM — Phiên bản v0 (Nhóm 3Kings)

## 1. Phạm vi & 5 lớp cốt lõi (chọn từ Road v2.0)
Nhóm chọn **5 lớp cốt lõi** xuất hiện nhiều nhất trong 10 clip dashcam và bao phủ đủ 3 loại hình học (box, polyline, polygon):
1. `lane` *(polyline)* — thuộc tính: `style` (`solid` / `dashed`), `color` (`white` / `yellow`).
2. `drivable` *(polygon)* — vùng mặt đường xe có thể di chuyển an toàn.
3. `traffic_light` *(box)* — thuộc tính: `color` (`red` / `yellow` / `green` / `off` / `unknown`).
4. `traffic_sign` *(box)* — thuộc tính: `group` (`prohibitory` / `danger` / `mandatory` / `guide` / `other`).
5. `crosswalk` *(polygon)* — vạch đi bộ qua đường.

> **Lưu ý bắt buộc:** Không gán xe máy, ô tô, xe tải, bus, người đi bộ, người đi xe đạp.

**Lý do chọn 5 lớp:** Tập trung vào 5 lớp phổ biến giúp giữ đồng thuận cao trong 35 phút Round 1, tránh phân tán vào các lớp hiếm (như `road_text`), đồng thời kiểm chứng được lỗi video đặc trưng (ID switch trên `lane`, flicker trên `traffic_light`).

## 2. Năm quy tắc cốt lõi cho chuỗi video (50 frames / clip)
1. **Giữ nguyên Track ID:** Mỗi vật thể mang 1 ID duy nhất từ lúc xuất hiện đến lúc ra khỏi khung hình; dùng chế độ Track + Interpolation của CVAT.
2. **Xử lý che khuất (`occluded`):** Khi vật thể bị xe/cây che khuất, bật `occluded="1"` và giữ nguyên track. Nếu bị che `<= 5 frames` rồi xuất hiện lại ở đúng vị trí dự kiến thì nối tiếp cùng ID; nếu mất dấu `> 5 frames` thì đóng track cũ (`outside="1"`) và mở track mới khi xuất hiện lại.
3. **Khi nào kết thúc track:** Khi vật thể đi hoàn toàn ra khỏi khung hình (đặt `outside="1"` tại frame biến mất) hoặc bị che quá ngưỡng quy định.
4. **Khi nào bắt đầu track mới:** Khi vật thể bắt đầu nhìn thấy rõ hình dạng tối thiểu (>= 15 px đối với box, >= 2 điểm rõ ràng đối với polyline).
5. **Đổi thuộc tính theo thời gian:** Chỉ thay đổi thuộc tính (ví dụ `traffic_light.color` từ `red` sang `green`) tại đúng frame xảy ra chuyển đổi thật; không đổi qua lại giữa các frame liền kề (tránh flicker).

## 3. Danh sách ca chưa rõ (Cập nhật sau 3 frame pilot)
- *(Điền ca 1...)*
- *(Điền ca 2...)*
- *(Điền ca 3...)*
