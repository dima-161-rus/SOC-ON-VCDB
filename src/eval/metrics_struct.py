from typing import Dict, Any


def structural_metrics(meta: Dict[str, Any], raw_text: str) -> Dict[str, Any]:
    return {
        "schema_ok": bool(meta.get("schema_ok")),
        "missing_sections_count": int(meta.get("missing_sections_count", 0)),
        "timeline_items_count": int(meta.get("timeline_items_count", 0)),
        "recommendations_count": int(meta.get("recommendations_count", 0)),
        "response_chars": len(raw_text or ""),
    }
