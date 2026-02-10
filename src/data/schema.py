from dataclasses import dataclass
from typing import Dict, List, Any


@dataclass
class Stage1Record:
    incident_id: str
    severity: str
    category: str
    ticket_text: str
    raw_events: List[str]
    iocs: Dict[str, List[str]]
    actions_taken: List[str]
    expected_report: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "incident_id": self.incident_id,
            "severity": self.severity,
            "category": self.category,
            "ticket_text": self.ticket_text,
            "raw_events": self.raw_events,
            "iocs": self.iocs,
            "actions_taken": self.actions_taken,
            "expected_report": self.expected_report,
        }

    def validate(self) -> None:
        required = [
            self.incident_id,
            self.severity,
            self.category,
            self.ticket_text,
            self.expected_report,
        ]
        if any(x is None for x in required):
            raise ValueError("missing required fields")
