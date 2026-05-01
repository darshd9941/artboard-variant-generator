"""Parse natural language layout rules into structured actions."""

import re
from typing import Any


SYNONYMS: dict[str, list[str]] = {
    "resize": ["resize", "scale", "shrink", "enlarge", "make smaller", "make bigger", "scale to"],
    "stack_columns": ["stack", "columns", "col", "grid", "multi-column", "split into columns"],
    "reduce_padding": ["reduce padding", "tighter spacing", "compact", "less padding", "smaller margins", "reduce margins", "tighten"],
    "hide_element": ["hide", "remove", "delete", "exclude", "drop", "omit", "without"],
    "show_element": ["show", "include", "add back", "restore", "unhide"],
    "font_scale": ["font size", "text size", "bigger text", "smaller text", "scale text", "font scale"],
    "reorder": ["reorder", "move to top", "move to bottom", "bring to front", "send to back", "prioritize"],
}


def parse_layout_rules(text: str) -> list[list[dict[str, Any]]]:
    text = text.strip()
    if not text:
        return []

    segments = _split_segments(text)
    action_sets: list[list[dict[str, Any]]] = []

    for segment in segments:
        actions = _parse_segment(segment)
        if actions:
            action_sets.append(actions)

    if not action_sets:
        action_sets = [_parse_segment(text)]

    return action_sets if action_sets else [[]]


def _split_segments(text: str) -> list[str]:
    delimiters = [r"\n\s*\n", r"\.\s+also\b", r"\.\s+additionally\b", r";\s*", r"\band also\b"]
    segments = [text]
    for pattern in delimiters:
        new_segments: list[str] = []
        for seg in segments:
            new_segments.extend(re.split(pattern, seg, flags=re.IGNORECASE))
        segments = new_segments

    return [s.strip() for s in segments if s.strip()]


def _parse_segment(segment: str) -> list[dict[str, Any]]:
    actions: list[dict[str, Any]] = []

    for action_type, keywords in SYNONYMS.items():
        for keyword in keywords:
            if re.search(r'\b' + re.escape(keyword) + r'\b', segment, re.IGNORECASE):
                parsed = _extract_action(action_type, segment)
                if parsed:
                    actions.append(parsed)
                break

    if not actions:
        actions = _infer_actions(segment)

    return actions


def _extract_action(action_type: str, segment: str) -> dict[str, Any] | None:
    if action_type == "resize":
        scale = _extract_number(segment, default=1.0)
        if re.search(r'\b(small|shrink|reduce|less)\b', segment, re.IGNORECASE):
            scale = min(scale, 1.0)
        elif re.search(r'\b(big|large|enlarge|expand|grow|more)\b', segment, re.IGNORECASE):
            scale = max(scale, 1.0)
        return {"type": "resize", "scale": scale}

    if action_type == "stack_columns":
        cols = _extract_int_number(segment, default=2)
        cols = max(2, min(cols, 6))
        return {"type": "stack_columns", "columns": cols, "gap": 16}

    if action_type == "reduce_padding":
        scale = _extract_number(segment, default=0.5)
        scale = max(0.1, min(scale, 0.9))
        return {"type": "reduce_padding", "scale": scale}

    if action_type == "hide_element":
        target = _extract_target(segment)
        if target:
            return {"type": "hide_element", "target": target}
        return None

    if action_type == "show_element":
        target = _extract_target(segment)
        if target:
            return {"type": "show_element", "target": target}
        return None

    if action_type == "font_scale":
        factor = _extract_number(segment, default=0.8)
        return {"type": "font_scale", "factor": factor}

    if action_type == "reorder":
        target = _extract_target(segment)
        direction = "top" if re.search(r'\b(top|front|first|above)\b', segment, re.IGNORECASE) else "bottom"
        if target:
            return {"type": "reorder", "target": target, "direction": direction}
        return None

    return None


def _infer_actions(segment: str) -> list[dict[str, Any]]:
    actions: list[dict[str, Any]] = []
    segment_lower = segment.lower()

    if re.search(r'\b(mobile|phone|small)\b', segment_lower):
        actions.append({"type": "resize", "scale": 0.4})
        actions.append({"type": "reduce_padding", "scale": 0.5})
        actions.append({"type": "stack_columns", "columns": 1, "gap": 8})

    if re.search(r'\b(tablet|ipad|medium)\b', segment_lower):
        actions.append({"type": "resize", "scale": 0.7})
        actions.append({"type": "reduce_padding", "scale": 0.7})
        actions.append({"type": "stack_columns", "columns": 2, "gap": 12})

    if re.search(r'\b(compact|tight|minimal)\b', segment_lower):
        actions.append({"type": "reduce_padding", "scale": 0.4})
        actions.append({"type": "font_scale", "factor": 0.85})

    if re.search(r'\b(hide|remove|drop).*(?:footer|sidebar|nav|header)\b', segment_lower):
        for word in ["footer", "sidebar", "nav", "header"]:
            if re.search(r'\b' + word + r'\b', segment_lower):
                actions.append({"type": "hide_element", "target": word})

    return actions


def _extract_number(text: str, default: float = 1.0) -> float:
    match = re.search(r'(\d+(?:\.\d+)?)\s*(?:x|×|percent|%|%)?', text)
    if match:
        num = float(match.group(1))
        if '%' in text or 'percent' in text.lower():
            return num / 100.0
        if num > 10:
            return num / 100.0
        return num
    return default


def _extract_int_number(text: str, default: int = 1) -> int:
    match = re.search(r'\b(\d+)\s*(?:column|col|grid|split)\b', text, re.IGNORECASE)
    if match:
        return int(match.group(1))
    match = re.search(r'\b(\d+)\b', text)
    if match:
        return int(match.group(1))
    return default


def _extract_target(text: str) -> str:
    patterns = [
        r'(?:hide|remove|show|include|drop|delete|restore|unhide)\s+(?:the\s+)?(.+?)(?:\s+and|\s*$|\.)',
        r'(?:hide|remove|show|include|drop|delete|restore|unhide)\s+(.+)',
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            target = match.group(1).strip()
            target = re.sub(r'\b(and|then|also|also hide|also remove)\b.*', '', target, flags=re.IGNORECASE).strip()
            stop_words = ["from", "in", "on", "at", "to", "for", "with"]
            words = target.split()
            filtered = []
            for w in words:
                if w.lower() in stop_words:
                    break
                filtered.append(w)
            return " ".join(filtered)
    return ""
