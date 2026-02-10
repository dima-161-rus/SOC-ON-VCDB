from exp.parser import parse_report


def test_parse_json_block():
    text = """```json
{"executive_summary":"ok","technical_details":"t","timeline":[],"impact":"i","recommendations":["r1"]}
```"""
    parsed, meta = parse_report(text, "json")
    assert meta["schema_ok"] is True
    assert parsed["executive_summary"] == "ok"


def test_parse_markdown_sections():
    text = """
## Executive Summary
Summary text

## Technical Details
Details text

## Timeline
- item1

## Impact
Impact text

## Recommendations
- rec1
"""
    parsed, meta = parse_report(text, "markdown")
    assert meta["schema_ok"] is True
    assert parsed["timeline"] == ["item1"]
    assert parsed["recommendations"] == ["rec1"]
