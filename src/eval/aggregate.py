from typing import Dict, Any, List


def aggregate_metrics(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not rows:
        return {"count": 0}
    numeric_keys = {}
    for row in rows:
        for k, v in row.items():
            if isinstance(v, bool):
                v = int(v)
            if isinstance(v, (int, float)):
                numeric_keys.setdefault(k, []).append(float(v))
    agg = {"count": len(rows)}
    for k, values in numeric_keys.items():
        if values:
            agg[k] = sum(values) / len(values)
    return agg
