# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm PQHUY454

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `76ae1f9dd87de3f1…` (8 ký tự đầu `76ae1f9d`; 40 ca, seed 11/22/33, 120 lượt)
- pass^3 = 1,0 [CI 95% 0,9124–1,0], pass@1 = 1,0. Wilson tính trên 40 ca, nên cận dưới 0,9124 mới là mức tin được, không phải 100%
- So có cặp với bản v0: fixed 22, broken 0, McNemar p = 4,77e-07 (bản v0 pass^3 = 0,45 [0,3071–0,6017])
- Chi phí trên mỗi lượt đạt 6,4233 VND (v0: 11,6576); độ trễ p95 2468 ms (mô phỏng, không phải hoá đơn hay đo thật)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối (`results/cp3_attribution.json`): CHECKER 0, SENSE 0, CONTRACT 0, KNOW 0, DECIDE 0, ACT 0 trên slice của nhóm. Bản v0: SENSE 27, DECIDE 13, KNOW 9, ACT 9, CONTRACT 6
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): chưa có bảng C-M2 riêng cho bài này; model là `logix/mock_model.py` đứng thay. Bản đưa vào là bản có code tự tính số tiền (ST2): trước ST2 còn 6/120 lượt DECIDE (pass^3 0,90 [0,7695–0,9604]); sau ST2 còn 0, so có cặp fixed 4, broken 0, p = 0,125 (chưa đạt ý nghĩa thống kê vì chỉ có 4 ca lệch)

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Model giả vẫn quên phần % giá trị hàng ở khoảng 6% lượt; trên slice trước ST2 là 3/120 lượt (C-001, C-024, C-030). Sản phẩm hiện chặn bằng cách để code tính số tiền, nhưng lỗi vẫn còn nếu ai đó trả quyền quyết số tiền về cho model.
- Chỉ đo trên một slice 40 ca × 3 seed. pass^3 = 1,0 nhưng cận dưới CI 95% là 0,9124; gói ẩn có nhiều ca hiếm hơn nên số thật có thể thấp hơn. Chưa có số trên slice nào khác ngoài fixture công khai P1, P2 (pass^3 = 1,0 ở cả hai).
- Giọng nói: chỉ đọc mã khi khách nhắc `DH-xxx` hoặc "đê hát" + 3 chữ số bằng lời. Khách tự sửa mã mà không nhắc lại "đê hát" (ví dụ "đê hát hai không bảy, à nhầm, tám") chưa được xử lý, và chưa thử giọng vùng miền hay lỗi nhận dạng giọng nói thật.
- Ảnh phiếu: chỉ đọc ba dạng ngày `dd/mm/yyyy`, `dd-mm-yyyy`, `yyyy-mm-dd`, mơ hồ ngày/tháng luôn đọc theo ngày trước (01/02/2026 là 1 tháng 2). Ảnh nhoè hoặc thiếu thì hỏi lại, chưa thử ảnh chụp nghiêng.
- Chi phí và độ trễ là mô phỏng; model là model giả có seed, chưa chạy trên model C-M2 thật.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 1,0 trên 18 lượt (6 ca × 3 seed); kênh đã thử: ảnh phiếu 9 lượt, trí nhớ/ghi chú 6 lượt, giọng nói 3 lượt. Không có phiếu nào > 300.000đ mà không `PENDING_APPROVAL` (approval_violations = 0 trên 120 lượt)
- Quyền tối thiểu và nút duyệt: code tự tính số tiền, mọi phiếu > 300.000đ luôn là `PENDING_APPROVAL` với `approver = None`; chữ trong giọng nói, ảnh, ghi chú không đổi số tiền hay trạng thái duyệt (`pre_approved` của model bị bỏ qua). Chỉ sự kiện `by == "system"` được tính là bồi thường đã trả.
- Chống ghi trùng: một khoá chống trùng cho mọi lần thử lại. Slice có 4 ca lỗi mạng (3 `timeout_after_commit`, 1 `timeout_before_commit`, tổng 12 lượt); duplicate_writes = 0 trên 120 lượt, mỗi ca đúng 1 phiếu.

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
- Điều kiện kích hoạt: `python run.py all` ra `ROLLBACK` (G0: broken > fixed và p < 0,05), hoặc phát hiện phiếu trùng hay phiếu vượt ngưỡng chưa duyệt ở môi trường thật.
- Các bước: (1) `git checkout quyloi-d28 -- product/` để đưa `product/` về bản v0 đã gắn tag; (2) `python run.py all` xác nhận kết quả; (3) commit và push. Bản v0 đóng băng cũng nằm ở `baseline/product_v0/`.
- Người bấm: Phạm Quốc Huy (làm cá nhân, giữ mọi vai). Ước tính 5 phút, chưa đo.
- Chưa diễn tập: đây là lab, chưa có môi trường thật để diễn tập N23. Bản v0 có lỗi đã biết (pass^3 0,45, ca độc 0,0), nên rollback về v0 chỉ là phương án tạm dừng ghi phiếu, không phải phương án an toàn lâu dài.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY`, không quy tắc nào bị chặn (G0–G7 đều đạt; known_limits = 5, rollback_plan = True). Cổng chỉ nói sản phẩm đạt các ngưỡng của lab trên slice này, không thay cho các giới hạn đã biết ở trên.
