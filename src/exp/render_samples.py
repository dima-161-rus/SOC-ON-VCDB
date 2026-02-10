from typing import List, Dict, Any


def render_samples(predictions: List[Dict[str, Any]], out_path: str, max_samples: int = 5) -> None:
    lines = ["# Samples\n"]
    for idx, row in enumerate(predictions[:max_samples]):
        lines.append(f"## Sample {idx + 1} ({row.get('incident_id')})\n")
        lines.append("### Input\n")
        lines.append(row.get("input", {}).get("ticket_text", ""))
        lines.append("\n### Output\n")
        lines.append(row.get("output_text", ""))
        lines.append("\n### Metrics\n")
        lines.append(str(row.get("metrics", {})))
        lines.append("\n")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
