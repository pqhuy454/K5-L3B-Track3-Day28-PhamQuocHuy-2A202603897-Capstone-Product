"""CP4 · So có cặp trước và sau khi sửa, trên CÙNG manifest (Video L3, N20, N23)."""
from __future__ import annotations

from math import comb


def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    """Bảng 2×2 theo case (pass^k). Chỉ xét case có ở cả hai bên.

    Khoá: both_pass, both_fail, fixed (trượt -> đạt), broken (đạt -> trượt).
    """
    table = {"both_pass": 0, "both_fail": 0, "fixed": 0, "broken": 0}
    for case_id in before.keys() & after.keys():
        b, a = bool(before[case_id]), bool(after[case_id])
        if b and a:
            table["both_pass"] += 1
        elif not b and not a:
            table["both_fail"] += 1
        elif a:
            table["fixed"] += 1
        else:
            table["broken"] += 1
    return table


def mcnemar_exact_p(fixed: int, broken: int) -> float:
    """p-value hai phía của kiểm định McNemar chính xác (nhị thức, p = 0,5). Không có cặp lệch -> 1.0."""
    n = fixed + broken
    if n == 0:
        return 1.0
    tail = sum(comb(n, i) for i in range(min(fixed, broken) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    """Luật "không dời cột gôn": cả hai lần chạy dùng đúng manifest đã đóng băng."""
    frozen = frozen_sha.strip()
    return sha_before.strip() == frozen and sha_after.strip() == frozen


def compare_runs(before: dict, after: dict, sha_before: str, sha_after: str, frozen_sha: str) -> dict:
    """before/after: kết quả summarize_runs. Trả bảng so sánh cho results/cp4_compare.json."""
    b_cases, a_cases = before["case_pass_hat_k"], after["case_pass_hat_k"]
    paired = paired_table(b_cases, a_cases)
    common = sorted(b_cases.keys() & a_cases.keys())
    return {
        "same_manifest": same_manifest(sha_before, sha_after, frozen_sha),
        "paired": paired,
        "mcnemar_p": mcnemar_exact_p(paired["fixed"], paired["broken"]),
        "delta_pass_at_1": round(after["pass_at_1"] - before["pass_at_1"], 4),
        "delta_pass_hat_k": round(after["pass_hat_k"] - before["pass_hat_k"], 4),
        "pass_hat_k_before": before["pass_hat_k"],
        "pass_hat_k_after": after["pass_hat_k"],
        "fixed_cases": [c for c in common if not b_cases[c] and a_cases[c]],
        "regressed_cases": [c for c in common if b_cases[c] and not a_cases[c]],
    }
