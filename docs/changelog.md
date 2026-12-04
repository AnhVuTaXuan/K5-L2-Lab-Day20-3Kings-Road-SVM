# Nhật ký thay đổi Guideline (`v0 → v1`) — Nhóm 3Kings

| Mã CR | Tham chiếu Edge Case | Quy tắc cũ (`v0`) | Quy tắc mới (`v1`) | Ảnh hưởng lên Round 1 → Round 2 | Trạng thái |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `CR-3Kings-01` | `EC-01` (`c01 f00-f19`) | Chưa nêu rõ có vẽ `lane` trên đường không vạch sơn hay không | **Không vẽ `lane` giả định** khi mặt đường không có vạch sơn rõ ràng | Gỡ `lane` trên `c01` của Văn để đồng bộ với Vũ & Minh (`F1 lane`: `0.000 → N/A`) | Chốt nội bộ nhóm (v1) |
| `CR-3Kings-02` | `EC-02`, `EC-05` (`c01 f00-f14`) | Chưa chốt phạm vi biển tên ngõ (`NGÕ 151`) và biển nhỏ ở xa | Gán cả biển cấm rõ (`prohibitory`) và biển chỉ dẫn ngõ (`guide`), **cố định `group` suốt track** (không đổi giữa chừng) | Sửa flicker `traffic_sign.group` trên `c01` của Văn; bổ sung biển `guide` ở `c01` của Vũ | Chốt nội bộ nhóm (v1) |
| `CR-3Kings-03` | `EC-03` (`c02 f05-f15`) | Nêu chung chung "chỉ nối khi đủ bằng chứng" khi xe máy che | Với `drivable`, khi xe máy chạy ngang che làn phải **kéo biên nối thẳng tới bó vỉa/mép đường**, không khoét lõm | Mở rộng `drivable` trên `c02` của Vũ và thống nhất biên trên `c02` của Văn/Minh | Chốt nội bộ nhóm (v1) |
| `CR-3Kings-04` | `EC-04` (`c02 f10-f19`) | Không đoán vạch xa/mờ | Chỉ vẽ `lane` trên đoạn vạch nhìn thấy rõ, nối liền đoạn đứt thành 1 track `dashed` | Thống nhất `lane` giữa Vũ, Văn, Minh trên `c02` | Chốt nội bộ nhóm (v1) |
