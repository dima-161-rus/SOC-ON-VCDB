import json
import re
from typing import Any, Dict, Tuple

RE_CODE_JSON = re.compile(r"```json\s*(\{.*?\})\s*```", re.DOTALL | re.IGNORECASE)
RE_HEADING = re.compile(
    r"(?im)^#+\s*(Executive Summary|Technical Details|Timeline|Impact|Recommendations)\s*$"
)

REQUIRED_KEYS = [
    "executive_summary",
    "technical_details",
    "timeline",
    "impact",
    "recommendations",
]


def parse_report(text: str, format_hint: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    if format_hint == "json":
        return parse_json_report(text)
    return parse_markdown_report(text)


def parse_json_report(text: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    candidate = None
    match = RE_CODE_JSON.search(text or "")
    if match:
        candidate = match.group(1)
    else:
        if text and "{" in text and "}" in text:
            candidate = text[text.find("{") : text.rfind("}") + 1]
    parsed: Dict[str, Any] = {}
    schema_ok = False
    missing = len(REQUIRED_KEYS)

    if candidate:
        try:
            parsed = json.loads(candidate)
        except Exception:
            parsed = {}

    if isinstance(parsed, dict):
        missing = 0
        for key in REQUIRED_KEYS:
            if key not in parsed:
                missing += 1
        schema_ok = missing == 0
        parsed = _normalize_fields(parsed)
    else:
        parsed = _empty_report()

    meta = {
        "schema_ok": schema_ok,
        "missing_sections_count": missing,
        "timeline_items_count": len(parsed.get("timeline", [])),
        "recommendations_count": len(parsed.get("recommendations", [])),
    }
    return parsed, meta


def parse_markdown_report(text: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    sections = {k: "" for k in REQUIRED_KEYS}
    matches = list(RE_HEADING.finditer(text or ""))
    if not matches:
        parsed = _empty_report()
        meta = {
            "schema_ok": False,
            "missing_sections_count": len(REQUIRED_KEYS),
            "timeline_items_count": 0,
            "recommendations_count": 0,
        }
        return parsed, meta

    for idx, match in enumerate(matches):
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        heading = match.group(1).strip().lower().replace(" ", "_")
        content = text[start:end].strip()
        sections[heading] = content

    timeline_list = _extract_list(sections.get("timeline", ""))
    recs_list = _extract_list(sections.get("recommendations", ""))

    parsed = {
        "executive_summary": sections.get("executive_summary", "").strip(),
        "technical_details": sections.get("technical_details", "").strip(),
        "timeline": timeline_list,
        "impact": sections.get("impact", "").strip(),
        "recommendations": recs_list,
    }

    missing = 0
    for key in REQUIRED_KEYS:
        val = parsed.get(key)
        if isinstance(val, list):
            if not val:
                missing += 1
        else:
            if not str(val).strip():
                missing += 1

    meta = {
        "schema_ok": missing == 0,
        "missing_sections_count": missing,
        "timeline_items_count": len(parsed.get("timeline", [])),
        "recommendations_count": len(parsed.get("recommendations", [])),
    }
    return parsed, meta


def _extract_list(section_text: str) -> list:
    items = []
    for line in (section_text or "").splitlines():
        line = line.strip()
        if line.startswith("- ") or line.startswith("*"):
            items.append(line.lstrip("-* ").strip())
    if not items and section_text.strip():
        items = [section_text.strip()]
    return items


def _normalize_fields(parsed: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(parsed)
    timeline = out.get("timeline")
    if isinstance(timeline, str):
        out["timeline"] = [timeline] if timeline.strip() else []
    elif timeline is None:
        out["timeline"] = []

    recs = out.get("recommendations")
    if isinstance(recs, str):
        out["recommendations"] = [recs] if recs.strip() else []
    elif recs is None:
        out["recommendations"] = []

    for key in ["executive_summary", "technical_details", "impact"]:
        val = out.get(key)
        if val is None:
            out[key] = ""
    return out


def _empty_report() -> Dict[str, Any]:
    return {
        "executive_summary": "",
        "technical_details": "",
        "timeline": [],
        "impact": "",
        "recommendations": [],
    }
