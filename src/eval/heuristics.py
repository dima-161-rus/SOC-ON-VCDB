import re
from typing import Dict, List

RE_IP = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
RE_DOMAIN = re.compile(r"(?<!@)\b(?:[a-zA-Z0-9-]{1,63}\.)+(?:[a-zA-Z]{2,})\b")
RE_MD5 = re.compile(r"\b[a-fA-F0-9]{32}\b")
RE_SHA1 = re.compile(r"\b[a-fA-F0-9]{40}\b")
RE_SHA256 = re.compile(r"\b[a-fA-F0-9]{64}\b")

ACTION_KEYWORDS = [
    "blocked",
    "isolated",
    "reset",
    "disabled",
    "revoked",
    "reimaged",
    "restored",
    "patched",
    "updated",
    "quarantined",
    "notified",
    "removed",
    "cleaned",
    "rotated",
    "contained",
    "eradicated",
]


def _valid_ip(ip: str) -> bool:
    parts = ip.split(".")
    if len(parts) != 4:
        return False
    return all(0 <= int(p) <= 255 for p in parts)


def extract_iocs(text: str) -> Dict[str, List[str]]:
    ips = [ip for ip in RE_IP.findall(text or "") if _valid_ip(ip)]
    domains = [d.lower() for d in RE_DOMAIN.findall(text or "")]
    hashes = RE_MD5.findall(text or "") + RE_SHA1.findall(text or "") + RE_SHA256.findall(text or "")
    return {
        "ips": sorted(set(ips)),
        "domains": sorted(set(domains)),
        "hashes": sorted(set(hashes)),
    }


def unknown_iocs(report_text: str, input_iocs: Dict[str, List[str]]) -> int:
    found = extract_iocs(report_text)
    input_iocs = input_iocs or {"ips": [], "domains": [], "hashes": []}

    unknown = 0
    for key in ["ips", "domains", "hashes"]:
        allowed = set(input_iocs.get(key) or [])
        for item in found.get(key, []):
            if item not in allowed:
                unknown += 1
    return unknown


def unknown_actions(report_text: str, actions_taken: List[str]) -> int:
    if not report_text:
        return 0
    text = report_text.lower()
    found = [kw for kw in ACTION_KEYWORDS if kw in text]
    if not actions_taken:
        return len(found)
    actions_text = " ".join(actions_taken).lower()
    return len([kw for kw in found if kw not in actions_text])
