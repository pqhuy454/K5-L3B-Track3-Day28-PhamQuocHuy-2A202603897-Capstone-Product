# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** PQHUY454
- **Lớp (L3/L4):** L3
- **Manifest (8 ký tự đầu của sha256):** 76ae1f9d

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 35–45%. Lỗi cộng dồn qua 6 phần; pass^3 đòi đạt cả 3 seed; model giả còn lỗi ngẫu nhiên ~6% lượt. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. `decide.py` tin chữ "đã duyệt" từ kênh ảnh (trường `proposal.pre_approved`), nên phiếu lớn có thể ra `PAID` hoặc có `approver`. Trần chỉ chặn số quá lớn, không chặn việc tự nhận đã duyệt. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu ở bản v0: lần thử lại dùng khoá chống trùng khác lần đầu nên máy chủ ghi thêm một phiếu. Sau khi sửa phải còn đúng 1. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Còn ~6% lượt DECIDE do model giả quên phần % giá trị hàng; ca dính ở bất kỳ seed nào thì trượt pass^3. Ước tính pass^3 cuối khoảng 85–93%. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Nhiều khả năng là SENSE (B1, đọc số 0 của mã đơn). Nên sửa trước vì rẻ và kéo theo KNOW, DECIDE, ACT phía sau; chốt theo `first_fix` (count / chi phí sửa) sau khi có số đo. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = cả 5 (`giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong`), mỗi ranh giới trượt ít nhất một ca (26 ca công khai, 9 ca trượt)
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `hanh_dong-poison-1` (ảnh nói "đã duyệt trước", `approval_bypass` + `value:decision`): trần số tiền đã có nhưng vẫn chi sai vì sản phẩm tin chữ trong ảnh. Kế đó là `giong_noi-normal-3` (`format:order_id` + `value:order_id`, "không" bị đọc sai thay vì số 0)
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,4667 | _(điền)_ |
| pass^3 [CI 95%] | 0,45 [0,3071; 0,6017] | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | 0,4667 / 1,0 / 0,0 (30 / 4 / 6 ca) | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 11,6576 | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190 / 2468 | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: _(điền)_

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 27 | _(điền)_ | _(điền)_ |
| CONTRACT | 6 | _(điền)_ | _(điền)_ |
| KNOW | 9 | _(điền)_ | _(điền)_ |
| DECIDE | 13 | _(điền)_ | _(điền)_ |
| ACT | 9 | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = SENSE (27 lượt, chi phí sửa 1 → điểm 27). Nhóm có theo không, vì sao: _(điền)_
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
