"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# "không" là số 0 khi đứng giữa mã đơn; không đưa vào FILLERS để không bị bỏ qua.
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN_START = re.compile(r"đê\s+hát", re.I)
_TOKEN = re.compile(r"[^\s,.!?]+")
_DIGITS_IN_ID = 3


def _spoken_candidate(transcript: str, start: int, after: int) -> tuple[str | None, str]:
    """Đọc tối đa 3 chữ số sau "đê hát". Trả (mã hoặc None nếu đọc dở, đoạn bằng chứng)."""
    digits: list[str] = []
    end = after
    for m in _TOKEN.finditer(transcript, after):
        tok = m.group(0).lower()
        if tok in WORD2DIGIT:                  # kiểm số trước, để "không" thành số 0
            digits.append(WORD2DIGIT[tok])
            end = m.end()
        elif tok not in FILLERS:
            break
        if len(digits) == _DIGITS_IN_ID:
            break
    if len(digits) != _DIGITS_IN_ID:
        return None, transcript[start:end]
    return "DH-" + "".join(digits), transcript[start:end]


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    # Mỗi lần nhắc mã là một ứng viên; khách tự sửa thì mã nhắc SAU CÙNG là mã thật.
    mentions: list[tuple[int, str | None, str, float]] = []
    for m in _WRITTEN.finditer(transcript):
        mentions.append((m.start(), f"DH-{m.group(2)}", m.group(0), 0.95))
    for m in _SPOKEN_START.finditer(transcript):
        order_id, span = _spoken_candidate(transcript, m.start(), m.end())
        mentions.append((m.start(), order_id, span, 0.8))
    if not mentions:
        return out
    _, order_id, evidence, confidence = max(mentions, key=lambda x: x[0])
    if order_id is None:                       # mã đọc dở: không đoán, hỏi lại
        return out
    out.update(order_id=order_id, confidence=confidence, evidence=evidence, ask_back=False)
    return out
