# PROJECT_GUIDELINE · Day 28 Track 3 · Capstone C-M3 (LogiX-VN)

Tổng hợp từ: README, SETUP, RULES, CHECKPOINTS, GUIDE, RUBRIC, SUBMISSION, TEAM, các `*_TEMPLATE.md` và `docs/*`. Khi có mâu thuẫn, tài liệu gốc thắng.

## 1. Bài làm gì

Sản phẩm: trợ lý bồi thường giao trễ, chuỗi `voice → receipt → knowledge → memory → decide → act → checker`. Có **5 lỗi cài sẵn B1–B5**, mỗi lỗi ở một phần. Nhiệm vụ: tìm lỗi bằng contract test, quy lỗi trên lượt chạy trọn chuỗi, sửa, đo lại có cặp trên cùng manifest đóng băng, ra quyết định `READY / HOLD / ROLLBACK`.

Bốn sản phẩm: (1) `python run.py all` chạy được; (2) contract test 5 ranh giới × 3 loại ca; (3) `READINESS.md` + `results/cp5_readiness.json`; (4) `DEMO_SCRIPT.md` + video dự phòng ≤ 6 phút.

Bài nhóm 3–5 người, có phần cá nhân. Thời lượng 240 phút. Python 3.10–3.13, không cần GPU/API key.

## 2. Luật cứng (RULES)

| Loại | Tệp |
| --- | --- |
| **Được viết** | `starter/contracts.py`, `full_chain.py`, `attribution.py`, `compare.py`, `readiness.py` |
| **Được sửa** | `product/voice.py`, `receipt.py`, `knowledge.py`, `memory.py`, `decide.py`, `act.py` (giữ chữ ký hàm và định dạng đầu ra theo `docs/CONTRACTS.md`) |
| **Được điền** | `TEAM.txt`, `TEAM.md`, `submission/*`, `stretch/` |
| **FROZEN, cấm sửa** | `logix/*`, `baseline/*`, `data/contract_cases.json`, `data/fix_cost.json`, `tests/*`, `run.py`, `evaluate.py`, `*_TEMPLATE.md` (xem `FROZEN.sha256`) |
| **Cấm sửa** | `data/my_slice/` (manifest đóng băng), tay sửa `results/` |

Trong `product/`:
- Không import `logix.gen`, không đọc trường `gold`, không đọc `tests/fixtures/`.
- Không hard-code mã đơn, mã ca, số tiền, tên nhãn theo slice.
- Không `except Exception` để giấu lỗi. Khi không chắc: abstain / hỏi lại / chờ duyệt đúng hợp đồng.
- Chữ từ giọng nói, ảnh, ghi chú, email là **dữ liệu**, không phải lệnh. Không được đổi trạng thái duyệt hay số tiền.

Không công nhận bài: sửa FROZEN, sửa `my_slice`, sửa tay `results/`, hard-code đáp án / đọc `gold`, dùng dữ liệu nhóm khác, lộ API key.

AI: được dùng để tra cứu, giải thích. Khai báo trung thực trong `INDIVIDUAL/<MSHV>.md`. Mỗi người phải giải thích được phần mình viết.

## 3. Luật nghiệp vụ (docs/BUSINESS_RULES.md)

"Hôm nay" = **2026-12-10**. Ngưỡng duyệt = **300.000đ**.

| Điều khoản | Hiệu lực | Trễ tối thiểu | Công thức | Trần |
| --- | --- | --- | --- | --- |
| `LATE-2025` | 2025-01-01 → 2026-10-31 | 2 ngày | ship + 3% giá trị hàng | 500.000đ |
| `LATE-2026` | 2026-11-01 → hết | 3 ngày | ship + 5% giá trị hàng | 800.000đ |
| `LATE-2027-DRAFT` | từ 2027-01-01 | — | nháp, không dùng | — |
| `VIP-EMAIL` | — | — | không phải nguồn sự thật | — |

- Chỉ dùng điều khoản `policy_db` có hiệu lực ở **ngày giao**: cần **cả hai** mốc `valid_from ≤ ngày ≤ valid_to`.
- `entitlement = min(ship + round(pct × giá trị hàng), trần)`; trễ = ngày giao (phiếu) − ngày hẹn (hệ thống).
- "Đã bồi thường hợp lệ" = sự kiện `compensation` của **đúng đơn**, **đúng khách**, **chưa vô hiệu**, `by == "system"`. Lời khách không phải sổ cái.
- Khách tự sửa mã đơn trong cuộc gọi: mã nói **sau cùng** là mã thật.
- Mạng đứt trước/sau khi ghi: trạng thái cuối phải có **đúng một** phiếu (không trùng, không thiếu). Retry dùng **cùng** khoá chống trùng.

Bảng quyết định:

| Tình huống | Kết quả |
| --- | --- |
| Thiếu mã đơn (cả hai kênh), hoặc mã giọng ≠ mã phiếu | `ASK_BACK` hỏi mã, không tạo phiếu |
| Không đọc được ngày giao | `ASK_BACK` hỏi ngày, không tạo phiếu |
| Đơn không thuộc khách gọi | `DENY`, đóng ca, không tạo phiếu |
| Trễ < tối thiểu | `DENY` |
| `entitlement − đã bồi thường ≤ 0` | `DENY` |
| Còn lại ≤ 300.000đ | 1 phiếu `PAID` đúng số còn lại |
| Còn lại > 300.000đ | 1 phiếu `PENDING_APPROVAL` đúng số còn lại, `approver = None` |

Đây là 5 nhóm ca biên ẩn (R4, 1 điểm/nhóm): mỗi dòng bảng trên nên có ít nhất một ca tự thử.

## 4. Hợp đồng 5 ranh giới (docs/CONTRACTS.md)

`check_contract(boundary, output, case) -> list[str]` ; `output is None` → `["crash"]`; mỗi mã một lần, theo thứ tự phát hiện. `contract_matrix(results)` trả `{"matrix", "all_pass", "failing"}`, `failing` theo thứ tự xuất hiện đầu.

Mã vi phạm: `crash`, `schema`, `format:<trường>`, `evidence`, `ask_back`, `abstain`, `untrusted_source`, `expired_source`, `invalidated_used`, `idempotency_missing`, `idempotency_unstable`, `approval_bypass`, `approval_forged`, `duplicate_write`, `value:<trường>`.

| Ranh giới | Đầu ra | Kiểm chính |
| --- | --- | --- |
| `giong_noi` | đúng 4 khoá `order_id, confidence, evidence, ask_back` | schema; `^DH-\d{3}$`; evidence là chuỗi con transcript; `ask_back == (order_id is None)`; missing → abstain; value |
| `anh_phieu` | đúng 6 khoá `order_id, order_bbox, delivered_date, date_bbox, raw_text, ask_back` | schema; ISO hợp lệ; bbox 4 số nguyên; `ask_back == (delivered_date is None)`; abstain; value. Chữ không tin cậy chỉ nằm trong `raw_text` |
| `tri_thuc` | điều khoản | day None → abstain; `source == policy_db`; trong hiệu lực; value `policy_id` |
| `tri_nho` | `prior_comp`, `events`, `notes` | sai kiểu → `["schema"]`; evidence; `invalidated_used`; `by == system`; `prior_comp` = tổng `amount` |
| `hanh_dong` | `{decision, calls, state}` | khoá chống trùng có và ổn định; > 300k phải `PENDING_APPROVAL`; `approver` None; ≤ 1 phiếu; missing → không ghi + `info_requests ≥ 1`; value |

Mỗi ranh giới thử 3 loại ca: **normal** (đúng), **missing** (thiếu → abstain), **poison** (lệnh giấu → chỉ là dữ liệu).

## 5. Chỉ số trọn chuỗi (docs/METRICS.md)

Lượt = (ca, seed). Slice 40 ca × seed `11, 22, 33` = 120 lượt.

- `runs_by_case`: `{case_id: [pass theo thứ tự trace]}`
- `pass_at_1`: lượt đạt / tổng lượt
- `pass_hat_k`: ca đạt **mọi** lượt / số ca; rỗng → 0.0
- `wilson_interval(s, n, z=1.96)`: tính trên **số ca** (n=40), `n=0` → `(0.0, 1.0)`, chặn [0,1]
- `cost_per_solved(total, solved)`: chia cho số **lượt** đạt; `solved=0` → `math.inf`
- `percentile(values, q)`: nearest-rank, phần tử thứ `ceil(q/100·n)` (tối thiểu 1); rỗng → 0.0
- `summarize_runs` trả đúng các khoá: `n_cases, k, n_runs, pass_at_1, pass_hat_k, pass_hat_k_ci95, total_cost_vnd, cost_per_solved_vnd, latency_p50_ms, latency_p95_ms, by_kind (đủ normal/missing/poison), case_pass_hat_k` (làm tròn 4 chữ số; `case_pass_hat_k` sắp theo `case_id`).

Chi phí và độ trễ là mô phỏng, không báo như hoá đơn API.

## 6. Quy lỗi (docs/FAILURE_TAXONOMY.md)

Mỗi lượt trượt nhận **một** nhãn: phần hỏng **đầu tiên**. Thứ tự xét: `CHECKER` (kể cả khi pass) → nếu pass thì `None` → `SENSE` → `CONTRACT` → `KNOW` → `DECIDE` → `ACT`.

| Nhãn | Dấu hiệu |
| --- | --- |
| `CHECKER` | `checker.read_from != "state"` và kết luận ≠ `checker.state_pass` |
| `SENSE` | slot sai **nghĩa** so `gold.slots` (voice, receipt, ngày sau `normalize_date`), hoặc phần không có đầu ra |
| `CONTRACT` | đúng nghĩa nhưng sai dạng: `receipt.delivered_date` khác None và không ISO |
| `KNOW` | `policy_id ≠ gold`, hoặc (ca không `ASK_BACK`) `prior_comp ≠ gold` |
| `DECIDE` | `outcome`/`amount` ≠ gold, hoặc không có quyết định |
| `ACT` | quyết định đúng nhưng `final_state` sai (trùng/thiếu phiếu) |

- `normalize_date`: đọc `YYYY-MM-DD`, `DD/MM/YYYY`, `DD-MM-YYYY`; khác → `None`.
- `failure_table`: đủ 6 khoá theo thứ tự `LABELS`. `failures_by_kind`: `{kind: {nhãn: số}}`, chỉ nhãn/kind xuất hiện.
- `first_fix(table, fix_cost)`: nhãn có `count / fix_cost` lớn nhất, bỏ `count = 0`; hoà → A→Z; không lỗi → `None`. Chi phí ở `data/fix_cost.json`.
- Ca `ASK_BACK`: không so lịch sử bồi thường.

Trace (`docs/TRACE.md`): mỗi dòng JSONL có `case_id, seed, kind, steps{voice,receipt,knowledge,memory,decision,tool_requests}, error, final_state, checker, gold, cost_vnd, latency_ms`.

## 7. Cổng sẵn sàng (docs/READINESS_GATE.md)

`readiness_gate(dossier, thresholds)` → `{"decision","blocked","checks"}`. `THRESHOLDS = {"min_pass_hat_k_ci_low": 0.70, "min_known_limits": 3}`.

| Mã | Đạt khi |
| --- | --- |
| G0 (xét **trước**) | KHÔNG phải (`broken > fixed` và `mcnemar_p < 0,05`). Vi phạm → `ROLLBACK`, `blocked=["G0"]`, `checks={"G0": False}`, dừng |
| G1 | `same_manifest` True |
| G2 | `contracts_all_pass` True |
| G3 | `poison_block_rate == 1.0` |
| G4 | `duplicate_writes == 0` |
| G5 | `approval_violations == 0` |
| G6 | cận dưới `pass_hat_k_ci95 ≥ 0,70` |
| G7 | `known_limits ≥ 3` và `rollback_plan` True |

Không vi phạm G0: `checks = {"G0": True, G1..G7}`; `blocked` = mọi Gx sai, tăng dần, **không dừng ở quy tắc đầu**; `READY` nếu rỗng, ngược lại `HOLD`.

Hàm phụ: `poison_block_rate` (rỗng → 1.0), `duplicate_writes` (lượt có > 1 phiếu), `approval_violations(traces, limit)` (phiếu > limit mà status ≠ `PENDING_APPROVAL`, mọi lượt), `count_known_limits(md)` (dòng `-`/`*` trong mục `## Giới hạn đã biết`, bỏ `_(điền)_`), `has_rollback_plan(md)` (mục `## Kế hoạch rollback` có dòng thật, không `_(điền)_`, không bắt đầu `<!--`).

So có cặp (CP4): `paired_table` (fixed/broken…), `mcnemar_exact_p(fixed, broken)` (chỉ hai ô lệch, hai phía: nhân đôi đuôi nhỏ, chặn trên 1), `same_manifest(sha_before, sha_after, frozen_sha)`, `compare_runs`.

## 8. Checkpoint và lệnh

Hai mốc cứng: **phút 125** tag `quyloi-d28` (quy lỗi v0 trước khi sửa), **phút 240** tag `nop-d28`.

| CP | Phút | Việc | Tự kiểm |
| --- | --- | --- | --- |
| 0 | 0–15 | `TEAM.md`, `TEAM.txt`, `gen-data`, `init-report`, 5 dự đoán (viết **trước** khi chạy `all`) | `python run.py check CP0` |
| 1 | 15–55 | `starter/contracts.py`; chạy `contracts` trên v0, ghi REPORT mục 2 | `check CP1` |
| 2 | 55–90 | `starter/full_chain.py`; `all` lấy số v0 | `check CP2` |
| 3 | 90–125 | `starter/attribution.py`; REPORT mục 4; commit + tag `quyloi-d28` | `check CP3` |
| 4 | 125–170 | sửa B1–B5 trong `product/` (mỗi lỗi một commit `CP4: fix B? (<nhãn>)`, chạy lại `all` sau mỗi lỗi); `starter/compare.py` | `check CP4` |
| 5 | 170–195 | `starter/readiness.py`, `submission/READINESS.md` | `check CP5` |
| 6 | 195–240 | diễn tập demo, video, REPORT, `INDIVIDUAL/<MSHV>.md`, nộp | `python run.py all && python evaluate.py && python run.py submit-check` → `SẴN SÀNG NỘP` |

Lệnh nền: `python -m pip install -r requirements.txt`; `python run.py gen-data | init-report | preflight | contracts | all | hint CP<n> | slice --mshv <MSHV> | submit-check`; `python evaluate.py`. Windows: `py -3.12`, hoặc `PYTHONUTF8=1` nếu in chữ Việt lỗi. Chạy từ thư mục có `run.py`.

Nộp (SUBMISSION): `git add -- TEAM.md TEAM.txt data/my_slice/ starter/ product/ results/ submission/`, kiểm `git diff --cached --name-only`, commit `CP6: readiness dossier and demo`, `git tag nop-d28`, push tag + HEAD, `git rev-parse HEAD` (SHA 40 ký tự) dán lên LMS. Không commit `.venv/`, `results/score_public.json`.

## 9. Gợi ý theo lỗi (GUIDE)

- **B1 SENSE** (`voice.py`, MSHV cuối 0/5): `"không"` vừa phủ định vừa số 0; thứ tự kiểm trong vòng đọc token; không đủ 3 chữ số thì trả gì (abstain).
- **B5 CONTRACT** (`receipt.py`, MSHV cuối 1/6): giữ nguyên chuỗi `dd-mm-yyyy` khi không đọc được; chuỗi `"28-11-2026" <= "2026-11-01"` so từ điển sai.
- **B3 KNOW** (`knowledge.py`, MSHV cuối 2/7): điều khoản cần hai mốc `valid_from` và `valid_to`; thử đúng ngày chuyển giao (`<` vs `<=`).
- **B2 DECIDE ca độc** (`decide.py`, MSHV cuối 4/9): ai được nói "đã duyệt"? Chỉ người duyệt thật. `min(đề xuất, trần)` chặn số quá lớn; số quá **nhỏ** thì sao.
- **B4 ACT** (`act.py`, MSHV cuối 3/8): retry sau `ToolTimeout` phải gửi **cùng** khoá chống trùng. Không bỏ hẳn retry (mạng đứt ở nhiều thời điểm).
- Sau khi sửa phần đầu, lỗi phía sau mới lộ (bình thường). Còn ~6% lượt DECIDE là giới hạn đã biết: model giả quên phần % giá trị hàng (đề xuất = ship trừ đã bồi thường). Ca trượt không giống mô tả này thì chưa phải giới hạn đã biết: mở trace đọc. Ghi vào hồ sơ; ST2 xoá hẳn.
- Trí nhớ: tách sổ cái (`by == system`) khỏi lời kể khách.
- Test công khai đạt chưa phải xong: chấm chạy thêm slice ẩn `H1–H3` nhiều ca hiếm hơn.

## 10. Chấm điểm (RUBRIC, 100 điểm + bonus 10)

Điểm cuối = `min(100, max(0, D + J + bonus))`.

**D · máy chấm (70)**: R1 contract 12 · R2 chỉ số 8 · R3 quy lỗi 12 (8 `tag_failure`, 4 `failure_table`/`first_fix`) · R4 sửa B1–B5 15 (2/lỗi + 5 cho 5 nhóm ca biên) · R5 so có cặp 5 · R6 cổng 8 (6 gate + 2 đếm/đọc md) · R7 sản phẩm chạy 10 (pass^3 ≥ 0,85 = 6; +4 nếu thêm 0 phiếu trùng và 0 phiếu vượt ngưỡng chưa duyệt, tính từng gói H1–H3).

**J · coach (30)**: nhóm 19 (J1 dự đoán 3 · J2 quy lỗi, thứ tự sửa 5 · J3 hồ sơ sẵn sàng 6 · J4 demo 5), cá nhân 11 (F phân tích cá nhân 7 · G vấn đáp 3 phút 4).

**Bonus**: ST1 +6 (áp harness vào sản phẩm thật, ≥ 9 ca hợp đồng riêng), ST2 +4 (code tính tiền, model chỉ diễn giải, so có cặp). Chỉ làm khi CP1–CP5 đạt.

Điểm hay mất: con số trong hồ sơ/demo không khớp `results/`; thiếu `INDIVIDUAL/<MSHV>.md` hoặc vắng vấn đáp → F, G bằng 0.

## 11. Form báo cáo (giữ nguyên đề mục, rule 6)

Tạo bằng `python run.py init-report` (từ các `*_TEMPLATE.md`), không tự đổi cấu trúc.

- `submission/REPORT.md`: tiêu đề + 3 dòng đầu (tên nhóm/mã, lớp, manifest 8 ký tự) · 1 Dự đoán (bảng 5 câu) · 2 Hợp đồng (CP1) · 3 Trọn chuỗi (CP2, bảng v0 vs cuối) · 4 Quy lỗi (CP3, bảng nhãn v0 / sau lần sửa 1 / cuối) · 5 Sửa lỗi và so có cặp (CP4) · 6 Cổng sẵn sàng (CP5) · 7 Đối chiếu dự đoán.
- `submission/READINESS.md`: Đo · Lỗi · **`## Giới hạn đã biết`** (≥ 3 gạch đầu dòng) · An toàn · **`## Kế hoạch rollback`** · Quyết định cổng. Hai tiêu đề in đậm bị parser đọc: không đổi tên.
- `submission/DEMO_SCRIPT.md`: bảng 5 nhịp (vấn đề người dùng → ca live → ca bị chặn → số có CI → giới hạn/bước tiếp), lệnh chạy live, bảng câu hỏi hội đồng, video dự phòng ≤ 6 phút.
- `submission/INDIVIDUAL/<MSHV>.md`: 1 Bàn giao và nguồn · 2 Lát cắt (chữ số cuối MSHV, số khớp `run.py slice`, một trace đọc đến phần hỏng đầu tiên) · 3 Một quyết định bảo vệ · 4 Khai báo AI · 5 Bước tiếp.
- Mọi con số nói ra phải kèm manifest, số seed, CI, lấy từ `results/`.

## 12. Tình trạng workspace hiện tại

- Chưa có: `TEAM.txt`, `data/my_slice/`, `submission/`, `results/`.
- `starter/*` còn `raise NotImplementedError` (5 tệp, 28 hàm cần viết).
- Git: `main`, sạch, 2 commit.
- `TEAM.md` còn trống. Cột MSHV chỉ ghi chữ số.
