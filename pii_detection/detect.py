# pii_detection/detect.py
import re

PII_PATTERNS = {
    'aadhaar': r'\b\d{4}\s\d{4}\s\d{4}\b',
    'pan': r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b',
    'creditcard': r'\b(?:\d{4}[- ]?){3}\d{4}\b',
    'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
}

def detect_pii(text):
    matches = []
    for pattern in PII_PATTERNS.values():
        found = re.findall(pattern, str(text))
        matches.extend(found)
    return matches
