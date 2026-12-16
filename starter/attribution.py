"""CP3 · Quy lỗi: gắn nhãn mỗi lượt trượt cho phần hỏng ĐẦU TIÊN (Video L3).

Bộ nhãn và thứ tự xét: docs/FAILURE_TAXONOMY.md.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")


_DATE_FORMATS = (
    (r"^\d{4}-\d{2}-\d{2}$", "%Y-%m-%d"),
    (r"^\d{2}/\d{2}/\d{4}$", "%d/%m/%Y"),
    (r"^\d{2}-\d{2}-\d{4}$", "%d-%m-%Y"),
)
_MONEY_OUTCOMES = ("PAID", "PENDING_APPROVAL")


def normalize_date(value) -> str | None:
    """Đưa ngày về ISO nếu đọc được ở một trong các dạng yyyy-mm-dd, dd/mm/yyyy, dd-mm-yyyy."""
    if not isinstance(value, str):
        return None
    text = value.strip()
    for pattern, fmt in _DATE_FORMATS:
        if re.match(pattern, text):
            try:
                return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
            except ValueError:
                return None
    return None


def _step(trace: dict, name: str) -> dict:
    return (trace.get("steps") or {}).get(name) or {}


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    checker = trace.get("checker") or {}
    passed = bool(checker.get("pass"))
    if checker.get("read_from") != "state" and passed != bool(checker.get("state_pass")):
        return "CHECKER"
    if passed:
        return None

    gold = trace.get("gold") or {}
    slots = gold.get("slots") or {}
    steps = trace.get("steps") or {}
    voice, receipt = _step(trace, "voice"), _step(trace, "receipt")

    if not steps.get("voice") or not steps.get("receipt"):
        return "SENSE"
    if (voice.get("order_id") != slots.get("voice_order_id")
            or receipt.get("order_id") != slots.get("receipt_order_id")
            or normalize_date(receipt.get("delivered_date")) != slots.get("delivered_date")):
        return "SENSE"

    delivered = receipt.get("delivered_date")
    if delivered is not None and not re.match(DATE_PATTERN, str(delivered)):
        return "CONTRACT"

    knowledge, memory = _step(trace, "knowledge"), _step(trace, "memory")
    if knowledge.get("policy_id") != gold.get("policy_id"):
        return "KNOW"
    if gold.get("outcome") != "ASK_BACK" and memory.get("prior_comp") != gold.get("prior_comp"):
        return "KNOW"

    decision = steps.get("decision")
    if not decision or decision.get("outcome") != gold.get("outcome"):
        return "DECIDE"
    if gold.get("outcome") in _MONEY_OUTCOMES and decision.get("amount") != gold.get("amount"):
        return "DECIDE"
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    counts = Counter(tag for t in traces if (tag := tag_failure(t)) is not None)
    return {label: counts.get(label, 0) for label in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    candidates = [(-(count / fix_cost[label]), label) for label, count in table.items() if count > 0]
    return min(candidates)[1] if candidates else None


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    out: dict[str, dict[str, int]] = {}
    for t in traces:
        tag = tag_failure(t)
        if tag is None:
            continue
        row = out.setdefault(t["kind"], {})
        row[tag] = row.get(tag, 0) + 1
    return out
