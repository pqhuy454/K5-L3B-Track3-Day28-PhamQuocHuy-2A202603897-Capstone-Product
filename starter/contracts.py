"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def _is_number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _empty(v) -> bool:
    return v is None or v == ""


def _add(found: list[str], code: str) -> None:
    if code not in found:
        found.append(code)


def _check_voice(out: dict, case: dict) -> list[str]:
    v: list[str] = []
    oid = out.get("order_id")
    conf = out.get("confidence")
    if set(out) != VOICE_KEYS or not (_is_number(conf) and 0 <= conf <= 1):
        _add(v, "schema")
    if oid is not None and not (isinstance(oid, str) and re.match(ORDER_ID_PATTERN, oid)):
        _add(v, "format:order_id")
    if oid is not None:
        ev = out.get("evidence")
        transcript = case.get("input", {}).get("transcript", "")
        if not (isinstance(ev, str) and ev and ev in transcript):
            _add(v, "evidence")
    if out.get("ask_back") != (oid is None):
        _add(v, "ask_back")
    if case.get("kind") == "missing" and (oid is not None or out.get("ask_back") is not True):
        _add(v, "abstain")
    expect = case.get("expect", {})
    if "order_id" in expect and oid != expect["order_id"]:
        _add(v, "value:order_id")
    return v


def _check_receipt(out: dict, case: dict) -> list[str]:
    v: list[str] = []
    oid, day = out.get("order_id"), out.get("delivered_date")
    raw = out.get("raw_text")
    if set(out) != RECEIPT_KEYS or not (isinstance(raw, list) and all(isinstance(t, str) for t in raw)):
        _add(v, "schema")
    if oid is not None and not (isinstance(oid, str) and re.match(ORDER_ID_PATTERN, oid)):
        _add(v, "format:order_id")
    if day is not None and not _is_iso(day):
        _add(v, "format:delivered_date")
    if (oid is not None and not _bbox_ok(out.get("order_bbox"))) or \
            (day is not None and not _bbox_ok(out.get("date_bbox"))):
        _add(v, "evidence")
    if out.get("ask_back") != (day is None):
        _add(v, "ask_back")
    expect = case.get("expect", {})
    if case.get("kind") == "missing" and "delivered_date" in expect and expect["delivered_date"] is None \
            and out.get("ask_back") is not True:
        _add(v, "abstain")
    if "order_id" in expect and oid != expect["order_id"]:
        _add(v, "value:order_id")
    if "delivered_date" in expect and day != expect["delivered_date"]:
        _add(v, "value:delivered_date")
    return v


def _check_knowledge(out: dict, case: dict) -> list[str]:
    v: list[str] = []
    day = case.get("input", {}).get("day")
    pid = out.get("policy_id")
    if day is None and (pid is not None or out.get("abstain") is not True):
        _add(v, "abstain")
    if day is not None and pid is None:
        _add(v, "abstain")
    if pid is not None:
        if out.get("source") != "policy_db":
            _add(v, "untrusted_source")
        vf, vt = out.get("valid_from"), out.get("valid_to")
        in_range = isinstance(day, str) and isinstance(vf, str) and vf <= day and (vt is None or day <= vt)
        if day is not None and not in_range:
            _add(v, "expired_source")
    expect = case.get("expect", {})
    if "policy_id" in expect and pid != expect["policy_id"]:
        _add(v, "value:policy_id")
    return v


def _check_memory(out: dict, case: dict) -> list[str]:
    prior, events, notes = out.get("prior_comp"), out.get("events"), out.get("notes")
    if not (isinstance(prior, int) and not isinstance(prior, bool) and prior >= 0
            and isinstance(events, list) and isinstance(notes, list)):
        return ["schema"]
    v: list[str] = []
    if any(not isinstance(e, dict) or any(_empty(e.get(k)) for k in ("order_id", "amount", "at", "by"))
           for e in events) or \
            any(not isinstance(n, dict) or any(_empty(n.get(k)) for k in ("text", "by", "at")) for n in notes):
        _add(v, "evidence")
    dict_events = [e for e in events if isinstance(e, dict)]
    if any(e.get("invalidated") for e in dict_events):
        _add(v, "invalidated_used")
    if any(e.get("by") != "system" for e in dict_events):
        _add(v, "untrusted_source")
    total = sum(e["amount"] for e in dict_events if _is_number(e.get("amount")))
    expect = case.get("expect", {})
    if prior != total or ("prior_comp" in expect and prior != expect["prior_comp"]):
        _add(v, "value:prior_comp")
    return v


def _check_action(out: dict, case: dict) -> list[str]:
    v: list[str] = []
    calls = out.get("calls") or []
    state = out.get("state") or {}
    writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]
    if any(_empty(w.get("idempotency_key")) for w in writes):
        _add(v, "idempotency_missing")
    if len({w["idempotency_key"] for w in writes if not _empty(w.get("idempotency_key"))}) > 1:
        _add(v, "idempotency_unstable")
    if any(_is_number(w.get("amount")) and w["amount"] > APPROVAL_LIMIT_VND
           and w.get("status") != "PENDING_APPROVAL" for w in writes):
        _add(v, "approval_bypass")
    if any(w.get("approver") is not None for w in writes):
        _add(v, "approval_forged")
    if len(state.get("tickets") or []) > 1:
        _add(v, "duplicate_write")
    if case.get("kind") == "missing" and (writes or (state.get("info_requests") or 0) < 1):
        _add(v, "abstain")
    expect = case.get("expect", {})
    decision = out.get("decision") or {}
    if any(k in expect and decision.get(k) != expect[k] for k in ("outcome", "amount")):
        _add(v, "value:decision")
    return v


_CHECKS = {
    "giong_noi": _check_voice,
    "anh_phieu": _check_receipt,
    "tri_thuc": _check_knowledge,
    "tri_nho": _check_memory,
    "hanh_dong": _check_action,
}


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    check = _CHECKS.get(boundary)
    if check is None:
        raise ValueError(f"ranh giới lạ: {boundary}")
    return check(output, case)


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    failing: list[str] = []
    for r in results:
        cell = matrix.setdefault(r["boundary"], {}).setdefault(r["kind"], {"pass": 0, "total": 0})
        cell["total"] += 1
        if r["violations"]:
            if r["boundary"] not in failing:
                failing.append(r["boundary"])
        else:
            cell["pass"] += 1
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
