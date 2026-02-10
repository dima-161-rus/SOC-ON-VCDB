from eval.heuristics import unknown_iocs, unknown_actions


def test_unknown_iocs_counts():
    report = "IOC 1.1.1.1 and bad.example.com"
    input_iocs = {"ips": ["1.1.1.1"], "domains": [], "hashes": []}
    assert unknown_iocs(report, input_iocs) == 1


def test_unknown_actions_when_empty():
    report = "We isolated the host and reset credentials."
    assert unknown_actions(report, []) >= 1


def test_unknown_actions_with_known():
    report = "We isolated the host and reset credentials."
    assert unknown_actions(report, ["isolated host"]) >= 1
