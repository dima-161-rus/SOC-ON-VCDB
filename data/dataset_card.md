# Dataset Card: VCDB

- Name: VERIS Community Database (VCDB)
- Source: https://raw.githubusercontent.com/vz-risk/VCDB/master/data/joined/vcdb.json.zip
- Project page: https://verisframework.org/vcdb.html
- License: CC BY-SA 4.0

## Stage-1 Transformations
- ticket_text: summary/description/notes/reference fields concatenated
- category: deterministic mapping from VERIS action/asset tokens
- severity: deterministic CIA + confidence + scale heuristics
- iocs: regex extraction of IPs/domains/hashes from ticket_text
- expected_report: template built from ticket_text and structured fields
