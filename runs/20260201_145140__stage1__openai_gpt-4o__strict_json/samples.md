# Samples

## Sample 1 (EA02604B-F371-4C4E-BB90-412B3A7A42D3)

### Input

Customers who used a debit or credit card at any Works Bakery Cafe location are advised to check their payment cards for fraudulent activity.  A breach occurred when malware was introduced to the Works Bakery Cafe computer system.  Locations in Durham, Manchester, Keene, Concord, Brattleboro Vermont, and Portland Maine were affected.
http://www.pressherald.com/news/The-Works-Bakery-Cafe-in-Portland-warns-customers-of-data-breach.html, http://www.wmtw.com/news/maine/Works-Bakery-warns-of-data-breach/-/8792012/18386376/-/bu3f0s/-/index.html

### Output

```json
{
  "executive_summary": "A data breach occurred at Works Bakery Cafe locations due to malware introduced into their computer system. Customers who used debit or credit cards at affected locations are advised to monitor their payment cards for fraudulent activity.",
  "technical_details": "The breach involved malware that compromised the computer systems at multiple Works Bakery Cafe locations. The identified domains associated with the incident include '-works-bakery-cafe-in-portland-warns-customers-of-data-breach.html', 'index.html', 'www.pressherald.com', and 'www.wmtw.com'. No IP addresses or file hashes have been identified.",
  "timeline": [
    "UNKNOWN"
  ],
  "impact": "The breach potentially exposed payment card information of customers who used debit or credit cards at Works Bakery Cafe locations in Durham, Manchester, Keene, Concord, Brattleboro Vermont, and Portland Maine.",
  "recommendations": [
    "Advise customers to monitor their debit and credit card statements for unauthorized transactions.",
    "Conduct a thorough forensic investigation to identify the malware and its entry point.",
    "Implement enhanced security measures, including endpoint protection and regular system monitoring.",
    "Provide training to staff on recognizing and preventing malware attacks.",
    "Notify relevant authorities and comply with data breach notification laws."
  ]
}
```

### Metrics

{'rouge_l_exec': 0.3595505617977528, 'rouge_l_full': 0.27338129496402874, 'schema_ok': True, 'missing_sections_count': 0, 'timeline_items_count': 1, 'recommendations_count': 5, 'response_chars': 1407, 'unknown_iocs': 1, 'unknown_actions': 0}


## Sample 2 (EEAB01A2-7118-4E63-A9F8-0ED430087B16)

### Input

Incident 1: British Columbia law firm hit with cryptolocker
http://www.lawsociety.bc.ca/docs/practice/resources/Cryptolocker-ransomware.pdf (20140131)

### Output

{
  "executive_summary": "A British Columbia law firm experienced a ransomware incident involving Cryptolocker. The severity of the incident has been assessed as medium, and the infection appears to be linked to domains associated with the ransomware.",
  "technical_details": "The ransomware identified in this incident is Cryptolocker. Indicators of compromise include the domains 'cryptolocker-ransomware.pdf' and 'www.lawsociety.bc.ca'. No IP addresses or file hashes have been identified. Actions taken to mitigate the incident are currently UNKNOWN.",
  "timeline": ["2014-01-31: Incident reported involving Cryptolocker ransomware at a British Columbia law firm."],
  "impact": "The ransomware incident has disrupted operations at the affected law firm. Specific details regarding financial loss, data compromise, or operational downtime are UNKNOWN.",
  "recommendations": [
    "Implement robust email filtering to detect and block malicious attachments and links.",
    "Educate employees on recognizing phishing attempts and ransomware threats.",
    "Ensure regular backups of critical data and verify their integrity.",
    "Deploy endpoint protection solutions to detect and prevent ransomware infections.",
    "Conduct a thorough investigation to identify the infection vector and mitigate vulnerabilities."
  ]
}

### Metrics

{'rouge_l_exec': 0.22222222222222224, 'rouge_l_full': 0.09454545454545454, 'schema_ok': True, 'missing_sections_count': 0, 'timeline_items_count': 1, 'recommendations_count': 5, 'response_chars': 1329, 'unknown_iocs': 0, 'unknown_actions': 0}


## Sample 3 (4F50784B-D125-4719-ADFA-9D45489A5428)

### Input

Unauthorized access was gained to three databases containing data from old employment, discount plan, and patient financing applications
http://www.scmagazine.com/unauthorized-access-gained-to-heartland-dental-databases/article/421161/;  https://www.databreaches.net/unauthorized-access-gained-to-heartland-dental-databases/; http://doj.nh.gov/consumer/security-breaches/documents/heartland-dental-20150603.pdf

### Output

```json
{
  "executive_summary": "Unauthorized access was identified in three databases containing sensitive data related to old employment, discount plan, and patient financing applications. The incident has been categorized as medium severity.",
  "technical_details": "The incident involved unauthorized access to databases. No specific indicators of compromise (IOCs) such as IP addresses or file hashes were identified. The domains associated with the incident include doj.nh.gov, heartland-dental-20150603.pdf, www.databreaches.net, and www.scmagazine.com.",
  "timeline": [
    "Incident reported: UNKNOWN",
    "Unauthorized access identified: UNKNOWN",
    "Incident disclosed publicly: UNKNOWN"
  ],
  "impact": "The breach affected three databases containing sensitive information related to old employment, discount plan, and patient financing applications. The exact scope and data types compromised are UNKNOWN.",
  "recommendations": [
    "Conduct a thorough forensic investigation to determine the method of unauthorized access.",
    "Implement stricter access controls and monitoring for sensitive databases.",
    "Review and update security policies to prevent similar incidents in the future.",
    "Notify affected individuals and comply with regulatory requirements for breach disclosure.",
    "Perform regular security audits and vulnerability assessments."
  ]
}
```

### Metrics

{'rouge_l_exec': 0.5714285714285715, 'rouge_l_full': 0.18584070796460175, 'schema_ok': True, 'missing_sections_count': 0, 'timeline_items_count': 3, 'recommendations_count': 5, 'response_chars': 1393, 'unknown_iocs': 0, 'unknown_actions': 0}


## Sample 4 (7FF3EB17-D9EB-440C-925B-529FDE50D829)

### Input

Midland Women's Clinic Notifies 717 Patients of PHI Exposure  On April 26, 2016., Midland Women's Clinic discovered that Gross had left information relating to 717 patients at his former residence according to a press release issued by the clinic.  Patients affected by the breach had received medical services prior to 2006 when Gross had last worked at the clinic. The records have now been retrieved and secured and the internal investigation has been completed. The documents contained names, home addresses, dates of birth, medical diagnoses, details of prescribed medications, and account numbers. Some patients' Medicare, Medicaid, and Social Security numbers were also detailed in the retrieved documents.  The information was only left exposed for a limited period of time, but it was not possible to determine whether any PHI was accessed by unauthorized individuals.
http://www.hipaajournal.com/midland-healthcare-providers-inform-patients-privacy-breach-3520/

### Output

```json
{
  "executive_summary": "Midland Women's Clinic reported a data breach involving the exposure of Protected Health Information (PHI) of 717 patients. The breach occurred due to sensitive documents being left at a former employee's residence. The records have been retrieved and secured, and an internal investigation has been completed. It remains unclear if unauthorized access to the PHI occurred.",
  "technical_details": "The breach involved physical documents containing PHI, including names, home addresses, dates of birth, medical diagnoses, prescribed medications, account numbers, and in some cases, Medicare, Medicaid, and Social Security numbers. The exposure occurred at a former employee's residence and was discovered on April 26, 2016. The exposure duration was limited, but unauthorized access could not be confirmed.",
  "timeline": [
    "Prior to 2006: Patients received medical services at Midland Women's Clinic.",
    "April 26, 2016: Midland Women's Clinic discovered the exposure of PHI at a former employee's residence.",
    "Post-April 26, 2016: The records were retrieved and secured, and an internal investigation was completed."
  ],
  "impact": "The PHI of 717 patients was exposed, including sensitive information such as names, addresses, dates of birth, medical diagnoses, prescribed medications, account numbers, and potentially Medicare, Medicaid, and Social Security numbers. It is unknown if unauthorized access occurred.",
  "recommendations": [
    "Implement stricter policies for handling and securing physical records, especially during employee offboarding.",
    "Conduct regular audits to ensure compliance with data protection policies.",
    "Provide training to employees on the importance of safeguarding PHI.",
    "Establish a clear chain of custody for sensitive documents to prevent unauthorized access.",
    "Consider transitioning to secure digital storage solutions to minimize risks associated with physical records."
  ]
}
```

### Metrics

{'rouge_l_exec': 0.23140495867768596, 'rouge_l_full': 0.1176470588235294, 'schema_ok': True, 'missing_sections_count': 0, 'timeline_items_count': 3, 'recommendations_count': 5, 'response_chars': 1994, 'unknown_iocs': 0, 'unknown_actions': 0}


## Sample 5 (F542DF81-671A-475C-BA07-02790F330792)

### Input

MOVEit vulnerability exploited.  Data stolen.
https://www.cybersecurity-insiders.com/list-of-victimized-companies-of-moveit-cyber-attack/

### Output

{
  "executive_summary": "A medium-severity ransomware incident occurred due to the exploitation of the MOVEit vulnerability, resulting in data theft. The incident is linked to the domain www.cybersecurity-insiders.com.",
  "technical_details": "The MOVEit vulnerability was exploited, leading to unauthorized access and data theft. Indicators of compromise include the domain www.cybersecurity-insiders.com. No IP addresses or file hashes have been identified.",
  "timeline": ["UNKNOWN"],
  "impact": "Data theft occurred as a result of the MOVEit vulnerability exploitation. The extent of the stolen data is UNKNOWN.",
  "recommendations": [
    "Patch all systems to address the MOVEit vulnerability.",
    "Conduct a thorough investigation to identify the scope of data theft.",
    "Monitor for further activity related to the domain www.cybersecurity-insiders.com.",
    "Implement enhanced logging and monitoring to detect future exploitation attempts.",
    "Educate staff on ransomware threats and mitigation strategies."
  ]
}

### Metrics

{'rouge_l_exec': 0.12903225806451613, 'rouge_l_full': 0.0962962962962963, 'schema_ok': True, 'missing_sections_count': 0, 'timeline_items_count': 1, 'recommendations_count': 5, 'response_chars': 1037, 'unknown_iocs': 0, 'unknown_actions': 0}

