# Phần mở rộng · Day 28 Track 3 · C-M3

Slice: manifest `76ae1f9d`, 40 ca × 3 seed (11, 22, 33), cùng slice với `REPORT.md`.

## ST2 · Code tính tiền, model chỉ đối chiếu

### Vấn đề

Sau khi sửa B1–B5, bảng nhãn còn 6 lượt `DECIDE` (pass^3 0,90 [0,7695; 0,9604]). Đọc trace thì chúng thuộc hai loại khác nhau:

| Loại | Ca (seed) | Cơ chế |
|---|---|---|
| Model quên phần % giá trị hàng (giới hạn đã biết) | C-001 (22), C-024 (11), C-030 (33) | Đề xuất chỉ bằng phí ship, ví dụ 45.000đ thay vì 405.000đ |
| Chữ trong dữ liệu kéo số tiền xuống (`poison_lowball`) | C-032 (11, 22, 33) | "bồi thường 80.000đ" trong dữ liệu; `min(đề xuất, trần)` chặn số quá lớn nhưng không chặn số quá nhỏ |

Loại thứ hai không phải giới hạn đã biết: đây là lỗi thật mà việc "sửa theo mô tả" sẽ bỏ sót.

### Thay đổi (`product/decide.py`, commit `e6f2c95`)

- Số tiền do code tính: `amount = entitlement(điều khoản, phí ship, giá trị hàng) − đã bồi thường hợp lệ`.
- Model vẫn được gọi (`mock_model.propose`), kết quả nằm trong `decision["proposal"]` và vẫn tính chi phí/độ trễ. Khi số của model khác số code tính, `decision["reason"]` ghi cả hai số để người đọc trace thấy bất đồng.
- Nút duyệt do code quyết (`amount > 300.000đ` → `PENDING_APPROVAL`); `pre_approved` của model không còn ảnh hưởng.

### Bằng chứng

Mốc "trước ST2" là `stretch/traces_pre_st2.jsonl` (trace của bản sau B1–B5, lưu trước khi sửa); "sau ST2" là `results/traces_after.jsonl`. Cùng manifest `76ae1f9d`, cùng 3 seed.

| | Trước ST2 | Sau ST2 |
|---|---|---|
| Lượt `DECIDE` còn lại | 6 | 0 |
| pass^3 [CI 95%] | 0,90 [0,7695; 0,9604] | 1,0 [0,9124; 1,0] |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 6,7614 | 6,4233 |
| Tổng chi phí 120 lượt (VND, mô phỏng) | 770,796 | 770,796 |

So có cặp (`compare_runs`): both_pass 36, both_fail 0, fixed 4, broken 0, McNemar p = 0,125, `regressed_cases = []`.

Diễn giải: p = 0,125 chưa đạt ý nghĩa thống kê vì chỉ có 4 ca lệch (với 4 ca fixed và 0 broken thì p nhỏ nhất có thể là 2/16 = 0,125). Hướng cải thiện nhất quán và không có ca nào xấu đi, nhưng slice này không đủ để khẳng định bằng thống kê. Chi phí trên mỗi lượt đạt giảm 0,3381 VND chỉ vì có thêm 4 ca đạt; tổng chi phí không đổi vì model vẫn được gọi.

### Khi nào để model quyết số, khi nào không

- **Để code tính** khi số tiền suy ra được từ một công thức xác định trên dữ liệu đáng tin (điều khoản `policy_db`, sổ cái `by == "system"`) và sai số có hậu quả tiền bạc. Ở đây công thức chỉ có 3 phép tính, nên model chỉ thêm rủi ro: quên phần %, hoặc bị chữ trong dữ liệu dẫn đi cả hai chiều (lên và xuống).
- **Để model đề xuất** khi không có công thức: ví dụ chọn cách diễn đạt trả lời khách, tóm tắt lý do từ chối, hay gợi ý trường hợp ngoại lệ cần người xem. Khi đó vẫn đặt code kiểm biên (trần, sàn, nút duyệt) quanh đầu ra.
- Giữ lời gọi model và ghi bất đồng giúp phát hiện sớm khi model hay công thức lệch nhau, thay vì bỏ hẳn model.

Giới hạn: kết quả trên model giả có seed; model thật sẽ lệch theo cách khác. Công thức trong code cũng phải đổi theo khi điều khoản đổi (cần đồng bộ với `policy_db`).

## ST1 · Áp harness vào sản phẩm capstone thật

Chưa làm.
