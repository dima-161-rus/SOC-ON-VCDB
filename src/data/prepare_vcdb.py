import argparse
import json
import os
import re
from typing import Any, Dict, Iterable, List, Tuple

from .io import download_file, extract_zip, ensure_dir
from .schema import Stage1Record
from .split import split_items
from ..utils.jsonl import write_jsonl

VCDB_URL = "https://raw.githubusercontent.com/vz-risk/VCDB/master/data/joined/vcdb.json.zip"

RE_IP = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
RE_DOMAIN = re.compile(r"(?<!@)\b(?:[a-zA-Z0-9-]{1,63}\.)+(?:[a-zA-Z]{2,})\b")
RE_MD5 = re.compile(r"\b[a-fA-F0-9]{32}\b")
RE_SHA1 = re.compile(r"\b[a-fA-F0-9]{40}\b")
RE_SHA256 = re.compile(r"\b[a-fA-F0-9]{64}\b")


RECOMMENDATIONS = {
    "phishing": [
        "Enforce multi-factor authentication for all user accounts.",
        "Run ongoing user awareness training focused on phishing detection.",
        "Harden email gateway rules and block known malicious senders.",
        "Configure DMARC, SPF, and DKIM for inbound and outbound mail.",
        "Block known malicious domains and URLs at the proxy.",
    ],
    "ransomware": [
        "Maintain offline and immutable backups with regular restore tests.",
        "Enable endpoint detection and response with isolation playbooks.",
        "Patch operating systems and high-risk software promptly.",
        "Apply least-privilege access controls for users and services.",
        "Segment networks to limit lateral movement.",
    ],
    "webapp": [
        "Deploy a web application firewall for high-risk endpoints.",
        "Patch known CVEs and keep dependencies updated.",
        "Perform secure code reviews for critical services.",
        "Scan for secrets and rotate exposed credentials.",
        "Harden authentication and session management controls.",
    ],
    "insider": [
        "Enable UEBA for anomalous user activity detection.",
        "Run periodic access reviews for privileged accounts.",
        "Enforce data loss prevention policies for sensitive data.",
        "Increase audit logging and alerting for critical systems.",
    ],
    "other": [
        "Review and harden access controls for critical systems.",
        "Improve centralized logging and monitoring coverage.",
        "Patch exposed services and rotate credentials where needed.",
    ],
}


def load_vcdb_json(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def iter_incidents(data: Any) -> Iterable[Tuple[str, Dict[str, Any]]]:
    if isinstance(data, dict):
        if "incidents" in data:
            return iter_incidents(data["incidents"])
        if "data" in data:
            return iter_incidents(data["data"])
        items = []
        for k, v in data.items():
            if isinstance(v, dict):
                incident_id = str(v.get("incident_id") or v.get("id") or k)
                items.append((incident_id, v))
        return items
    if isinstance(data, list):
        items = []
        for idx, v in enumerate(data):
            if isinstance(v, dict):
                incident_id = str(v.get("incident_id") or v.get("id") or idx)
                items.append((incident_id, v))
        return items
    return []


def collect_tokens(obj: Any, out: List[str]) -> None:
    if obj is None:
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.append(str(k).lower())
            collect_tokens(v, out)
    elif isinstance(obj, list):
        for v in obj:
            collect_tokens(v, out)
    elif isinstance(obj, str):
        out.append(obj.lower())


def get_ticket_text(entry: Dict[str, Any], incident_id: str) -> str:
    keys = [
        "summary",
        "incident_summary",
        "description",
        "incident_description",
        "notes",
        "analysis",
        "story",
        "reference",
        "reference_url",
        "source",
    ]
    texts: List[str] = []
    for key in keys:
        val = entry.get(key)
        if isinstance(val, str) and val.strip():
            texts.append(val.strip())
        elif isinstance(val, list):
            for item in val:
                if isinstance(item, str) and item.strip():
                    texts.append(item.strip())
    ref = entry.get("reference")
    if isinstance(ref, list):
        texts.extend([r.strip() for r in ref if isinstance(r, str) and r.strip()])
    if not texts:
        return f"No narrative provided for incident {incident_id}."
    return "\n".join(texts)


def get_action_tokens(entry: Dict[str, Any]) -> List[str]:
    tokens: List[str] = []
    collect_tokens(entry.get("action"), tokens)
    return tokens


def get_asset_tokens(entry: Dict[str, Any]) -> List[str]:
    tokens: List[str] = []
    collect_tokens(entry.get("asset"), tokens)
    return tokens


def derive_category(entry: Dict[str, Any], ticket_text: str) -> str:
    tokens: List[str] = []
    collect_tokens(entry.get("action"), tokens)
    collect_tokens(entry.get("asset"), tokens)
    tokens.extend(ticket_text.lower().split())
    token_set = set(tokens)

    if "ransomware" in token_set or "malware" in token_set or "ransom" in token_set:
        return "ransomware"
    if "social" in token_set or "phishing" in token_set:
        return "phishing"
    if "hacking" in token_set and ("webapp" in token_set or "web" in token_set or "webapp" in token_set):
        return "webapp"
    if "misuse" in token_set or "insider" in token_set:
        return "insider"
    return "other"


def has_attribute(attr_val: Any) -> bool:
    if attr_val is None:
        return False
    if isinstance(attr_val, dict):
        for v in attr_val.values():
            if isinstance(v, list) and v:
                return True
            if isinstance(v, str) and v.strip():
                return True
            if isinstance(v, dict) and v:
                return True
            if isinstance(v, (int, float)) and v:
                return True
        return bool(attr_val)
    if isinstance(attr_val, list):
        return len(attr_val) > 0
    if isinstance(attr_val, str):
        return bool(attr_val.strip())
    return bool(attr_val)


def confidence_low(entry: Dict[str, Any]) -> bool:
    conf = entry.get("confidence")
    if conf is None:
        return False
    if isinstance(conf, dict):
        score = conf.get("score") or conf.get("value")
        if isinstance(score, (int, float)):
            if score > 1:
                score = score / 100.0
            return score < 0.3
        label = conf.get("label")
        if isinstance(label, str) and label.lower() in {"low", "low confidence"}:
            return True
    if isinstance(conf, str):
        return conf.lower() in {"low", "low confidence"}
    return False


def extract_numeric_fields(obj: Any, keys: List[str], out: List[Tuple[str, float]]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str) and any(key in k.lower() for key in keys):
                if isinstance(v, (int, float)):
                    out.append((k, float(v)))
                elif isinstance(v, str) and v.isdigit():
                    out.append((k, float(v)))
            extract_numeric_fields(v, keys, out)
    elif isinstance(obj, list):
        for v in obj:
            extract_numeric_fields(v, keys, out)


def large_breach(entry: Dict[str, Any]) -> bool:
    numeric: List[Tuple[str, float]] = []
    extract_numeric_fields(entry, ["record", "records", "rows", "count", "affected"], numeric)
    for _, val in numeric:
        if val >= 100000:
            return True
    return False


def derive_severity(entry: Dict[str, Any], ticket_text: str) -> str:
    attr = entry.get("attribute", {}) or {}
    conf = has_attribute(attr.get("confidentiality"))
    integ = has_attribute(attr.get("integrity"))
    avail = has_attribute(attr.get("availability"))
    cia_count = sum([conf, integ, avail])

    if large_breach(entry):
        return "critical"
    if cia_count == 3:
        return "high"
    if cia_count == 1:
        return "medium"

    if confidence_low(entry) or len(ticket_text.strip()) < 60:
        return "low"
    if cia_count == 0:
        return "medium"
    return "medium"


def extract_iocs(text: str) -> Dict[str, List[str]]:
    ips = RE_IP.findall(text)
    domains = RE_DOMAIN.findall(text)
    hashes = RE_MD5.findall(text) + RE_SHA1.findall(text) + RE_SHA256.findall(text)

    def valid_ip(ip: str) -> bool:
        parts = ip.split(".")
        if len(parts) != 4:
            return False
        return all(0 <= int(p) <= 255 for p in parts)

    ips = [ip for ip in ips if valid_ip(ip)]
    domains = [d.lower() for d in domains]

    return {
        "ips": sorted(set(ips)),
        "domains": sorted(set(domains)),
        "hashes": sorted(set(hashes)),
    }


def compact_structured(entry: Dict[str, Any], key: str) -> str:
    tokens: List[str] = []
    collect_tokens(entry.get(key), tokens)
    tokens = [t for t in tokens if t and t not in {"none", "unknown"}]
    if not tokens:
        return "unknown"
    return ", ".join(sorted(set(tokens))[:20])


def expected_report(entry: Dict[str, Any], ticket_text: str, category: str) -> Dict[str, Any]:
    exec_summary = ticket_text.replace("\n", " ").strip()
    if len(exec_summary) > 400:
        exec_summary = exec_summary[:397].rstrip() + "..."

    technical = (
        f"actor={compact_structured(entry, 'actor')}; "
        f"action={compact_structured(entry, 'action')}; "
        f"asset={compact_structured(entry, 'asset')}; "
        f"attribute={compact_structured(entry, 'attribute')}"
    )

    attr = entry.get("attribute", {}) or {}
    impacts = []
    if has_attribute(attr.get("confidentiality")):
        impacts.append("confidentiality")
    if has_attribute(attr.get("integrity")):
        impacts.append("integrity")
    if has_attribute(attr.get("availability")):
        impacts.append("availability")
    if impacts:
        impact = "Impact to " + ", ".join(impacts) + "."
    else:
        impact = "Impact unclear based on available data."

    recs = RECOMMENDATIONS.get(category, RECOMMENDATIONS["other"])

    return {
        "executive_summary": exec_summary,
        "technical_details": technical,
        "timeline": [],
        "impact": impact,
        "recommendations": recs,
    }


def build_records(data: Any, limit: int) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    for incident_id, entry in iter_incidents(data):
        ticket_text = get_ticket_text(entry, incident_id)
        category = derive_category(entry, ticket_text)
        severity = derive_severity(entry, ticket_text)
        iocs = extract_iocs(ticket_text)
        record = Stage1Record(
            incident_id=str(incident_id),
            severity=severity,
            category=category,
            ticket_text=ticket_text,
            raw_events=[],
            iocs=iocs,
            actions_taken=[],
            expected_report=expected_report(entry, ticket_text, category),
        )
        record.validate()
        records.append(record.to_dict())
        if limit and len(records) >= limit:
            break
    return records


def write_dataset_card(out_dir: str, zip_url: str) -> None:
    path = os.path.join(out_dir, "dataset_card.md")
    text = (
        "# Dataset Card: VCDB\n\n"
        "- Name: VERIS Community Database (VCDB)\n"
        f"- Source: {zip_url}\n"
        "- Project page: https://verisframework.org/vcdb.html\n"
        "- License: CC BY-SA 4.0\n\n"
        "## Stage-1 Transformations\n"
        "- ticket_text: summary/description/notes/reference fields concatenated\n"
        "- category: deterministic mapping from VERIS action/asset tokens\n"
        "- severity: deterministic CIA + confidence + scale heuristics\n"
        "- iocs: regex extraction of IPs/domains/hashes from ticket_text\n"
        "- expected_report: template built from ticket_text and structured fields\n"
    )
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def resolve_zip_member(zip_path: str) -> str:
    import zipfile

    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
        for name in names:
            if name.endswith("vcdb.json"):
                return name
        for name in names:
            if name.endswith(".json"):
                return name
    raise FileNotFoundError("JSON file not found inside zip")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--split", nargs=3, type=float, default=[0.8, 0.1, 0.1])
    args = parser.parse_args()

    out_dir = args.out
    ensure_dir(out_dir)

    zip_path = os.path.join(out_dir, "vcdb.json.zip")
    if not os.path.exists(zip_path):
        download_file(VCDB_URL, zip_path)

    json_path = os.path.join(out_dir, "vcdb.json")
    if not os.path.exists(json_path):
        member = resolve_zip_member(zip_path)
        extracted = extract_zip(zip_path, out_dir, member=member)
        if extracted != json_path and os.path.exists(extracted):
            os.replace(extracted, json_path)

    data = load_vcdb_json(json_path)
    records = build_records(data, args.limit)

    train, dev, test = split_items(records, tuple(args.split), args.seed)

    write_jsonl(os.path.join(out_dir, "stage1_vcdb_train.jsonl"), train)
    write_jsonl(os.path.join(out_dir, "stage1_vcdb_dev.jsonl"), dev)
    write_jsonl(os.path.join(out_dir, "stage1_vcdb_test.jsonl"), test)

    write_dataset_card(out_dir, VCDB_URL)


if __name__ == "__main__":
    main()
