from data.prepare_vcdb import (
    build_records,
    derive_category,
    derive_severity,
    extract_iocs,
    expected_report,
)


def test_category_mapping_phishing():
    entry = {"action": {"social": {"variety": ["phishing"]}}}
    category = derive_category(entry, "User received a phishing email")
    assert category == "phishing"


def test_severity_high_for_full_cia():
    entry = {
        "attribute": {
            "confidentiality": {"data": ["pii"]},
            "integrity": {"variety": ["alter"]},
            "availability": {"variety": ["interrupt"]},
        }
    }
    severity = derive_severity(entry, "Some narrative text about impact")
    assert severity == "high"


def test_extract_iocs():
    text = "Indicators: 8.8.8.8 and bad.example.com hash 4a7d1ed414474e4033ac29ccb8653d9b"
    iocs = extract_iocs(text)
    assert "8.8.8.8" in iocs["ips"]
    assert "bad.example.com" in iocs["domains"]
    assert "4a7d1ed414474e4033ac29ccb8653d9b" in iocs["hashes"]


def test_expected_report_recommendations():
    entry = {"action": {"malware": {}}}
    report = expected_report(entry, "Ransomware incident", "ransomware")
    assert "recommendations" in report
    assert len(report["recommendations"]) >= 3


def test_build_records_smoke():
    data = {
        "123": {
            "summary": "Phishing email reported",
            "action": {"social": {"variety": ["phishing"]}},
            "attribute": {"confidentiality": {"data": ["pii"]}},
        }
    }
    records = build_records(data, limit=1)
    assert len(records) == 1
    assert records[0]["incident_id"] == "123"
