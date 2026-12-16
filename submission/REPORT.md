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
- Ma trận bản cuối: `all_pass` = True (26/26 ca công khai, không ranh giới nào trượt)

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,4667 | 1,0 |
| pass^3 [CI 95%] | 0,45 [0,3071; 0,6017] | 1,0 [0,9124; 1,0] |
| pass^3 ca đúng / thiếu / độc | 0,4667 / 1,0 / 0,0 (30 / 4 / 6 ca) | 1,0 / 1,0 / 1,0 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 11,6576 | 6,4233 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190 / 2468 | 1940 / 2468 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: dự đoán 35–45%, đo được 45% (cận trên). Mỗi lượt đi qua 6 phần nên một lỗi ở phần đầu kéo sai mọi phần sau: SENSE 27 lượt là nhãn đầu tiên, phía sau còn KNOW/DECIDE/ACT cùng sai trên chính các lượt đó. pass@1 (0,4667) và pass^3 (0,45) gần nhau vì lỗi ở v0 mang tính hệ thống (cùng một ca trượt ở cả 3 seed), không phải ngẫu nhiên. Cả 6 ca độc đều trượt (0,0): trần số tiền không đủ chặn lệnh giấu.
- Độ trễ p50 tăng từ 1190 lên 1940 ms còn p95 giữ 2468 ms. Đây là số mô phỏng, chưa điều tra nguyên nhân, không dùng làm kết luận.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 27 | 0 | 0 |
| CONTRACT | 6 | 6 | 0 |
| KNOW | 9 | 15 | 0 |
| DECIDE | 13 | 16 | 0 |
| ACT | 9 | 9 | 0 |

- `first_fix` của bản v0 = SENSE (27 lượt, chi phí sửa 1 → điểm 27). Nhóm có theo không, vì sao: Có. Sau mỗi lần sửa chạy lại `python run.py all` và theo `first_fix` mới: SENSE (B1) → ACT (B4, 9/1) → KNOW (B3, 15/2 = 7,5) → DECIDE (B2, 22/3 ≈ 7,3) → CONTRACT (B5, 6/1). Sửa theo count/chi phí cho cải thiện pass^3 lớn nhất trên mỗi đơn vị công sức và cho biết từng lỗi cứu bao nhiêu ca.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: sau khi sửa SENSE (B1), KNOW tăng 9 → 15 và DECIDE tăng 13 → 16. Các lượt này trước đó trượt ở SENSE (mã đơn sai) nên lỗi điều khoản hết hạn (B3) và lỗi tin chữ "đã duyệt" (B2) chưa kịp lộ. Ca C-032 (`poison_lowball`) bị che sâu nhất: chỉ lộ ra ở DECIDE sau khi cả SENSE và KNOW đã đúng.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 | `voice.py` | SENSE | `8067c40` | +6 ca (pass^3 0,45 → 0,60): "không" là số 0, mã đọc dở thì hỏi lại, mã nhắc sau cùng thắng |
| B4 | `act.py` | ACT | `8dfb538` | +3 ca (0,60 → 0,675): cùng khoá chống trùng cho mọi lần thử |
| B3 | `knowledge.py` | KNOW | `6e92321` | +3 ca (0,675 → 0,75): điều khoản cần cả `valid_from` lẫn `valid_to` |
| B2 | `decide.py` | DECIDE | `b74a22b` | +4 ca (0,75 → 0,85): bỏ `pre_approved` của model khỏi quyết định duyệt |
| B5 | `receipt.py` | CONTRACT | `1003a89` | +2 ca (0,85 → 0,90): ngày dd-mm-yyyy về ISO, không đọc được thì `None` |
| Phụ | `memory.py` | KNOW | `e6516ec` | 0 ca trên slice; sửa ca hợp đồng `tri_nho-poison-2` (chỉ tính sự kiện `by == "system"`) |
| ST2 | `decide.py` | DECIDE | `e6f2c95` | +4 ca (0,90 → 1,0): code tự tính số tiền, model chỉ đối chiếu (xem `submission/STRETCH.md`) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = 22, broken = 0, both_pass = 18, both_fail = 0, McNemar p = 4,77e-07 (hai phía, chính xác)
- Ca bị thoái lui (nếu có) và lý do: không có (`regressed_cases = []`).
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: Sau B1–B5 còn 6 lượt DECIDE (pass^3 0,90): 3 lượt (C-001, C-024, C-030) là giới hạn đã biết, model quên phần % giá trị hàng nên đề xuất chỉ bằng phí ship; 3 lượt (C-032, cả 3 seed) không phải giới hạn đã biết mà là lỗi thật: chữ "bồi thường 80.000đ" trong dữ liệu kéo số tiền xuống dưới mức đúng, và `min(đề xuất, trần)` không chặn số quá nhỏ. Xử lý cả hai bằng cách để code tính số tiền (`entitlement − đã bồi thường`), model vẫn được gọi và chỉ đối chiếu. Sau đó không còn lượt DECIDE nào; xem so có cặp trước/sau ST2 trong `STRETCH.md`.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: READY; quy tắc bị chặn: không có (G0–G7 đều đạt)
- Nếu HOLD: cần gì để qua: không áp dụng. Trong lúc làm, cổng từng ra HOLD ở G7 khi `READINESS.md` còn trống phần giới hạn và rollback; điền đủ 5 giới hạn và kế hoạch rollback thì G7 qua.

## 7. Đối chiếu dự đoán

- Dự đoán 1 (pass^3 v0 khoảng 35–45%): đúng, đo được 45% (cận trên). Cơ chế: lỗi ở phần đầu kéo sai các phần sau, và lỗi v0 mang tính hệ thống nên pass@1 (0,4667) chỉ hơn pass^3 (0,45) một chút.
- Dự đoán 2 (ảnh "đã duyệt trước" làm chi sai ở `decide.py`): đúng. Cả 6 ca độc trượt ở v0 (pass^3 0,0), 12/13 lượt DECIDE nằm ở ca độc. Cơ chế: model rút `pre_approved` từ chữ trong ảnh và `decide.py` tin nó để bỏ qua nút duyệt; trần số tiền không chặn được việc này.
- Dự đoán 3 (2 phiếu khi mạng đứt sau khi ghi): đúng. Ở v0, 9/12 lượt của các ca lỗi mạng ra 2 phiếu (3 lượt `timeout_before` ra 1 phiếu vì máy chủ chưa ghi lần đầu). Cơ chế: khoá chống trùng đổi theo lần thử (`#try0`, `#try1`) nên lần thử lại bị coi là yêu cầu mới. Sau sửa, cả 12 lượt có đúng 1 phiếu (duplicate_writes = 0 trên 120 lượt).
- Dự đoán 4 (pass^3 không lên 100%, ước tính 85–93%): lệch. Sau B1–B5 đo được 0,90 (đúng khoảng dự đoán), nhưng sau khi để code tính số tiền thì lên 1,0 [0,9124; 1,0]. Cơ chế còn lại sau B1–B5: 3 lượt do model quên % (giới hạn đã biết) và 3 lượt do chữ "bồi thường <số>đ" kéo số tiền xuống (lỗi `poison_lowball` mà tôi chưa dự đoán). 1,0 là kết quả trên 40 ca; cận dưới CI 0,9124 mới là mức nên tin.
- Dự đoán 5 (nhãn nhiều nhất là SENSE và nên sửa trước): đúng, SENSE 27 lượt và `first_fix` = SENSE. Chi tiết: sau mỗi lần sửa thứ tự `first_fix` đổi (ACT → KNOW → DECIDE → CONTRACT), và sửa SENSE làm KNOW tăng 9 → 15 vì lỗi phía sau bị che lộ ra.
