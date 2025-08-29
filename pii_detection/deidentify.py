import re

def deidentify_column(value, pii_type, idx):
    """
    Mask value based on type:
    - Aadhaar: keep first 4 and last 4 digits, rest as xxxx
    - Credit Card: keep last 4 digits, rest as xxxx
    - Email: replace username with person{idx}
    - PAN: replace completely with XXXXXXXXXX
    """
    value = str(value)
    if pii_type == 'aadhaar':
        return re.sub(r'(\d{4})\d+(\d{4})', r'\1 xxxx \2', value)
    elif pii_type == 'creditcard':
        return re.sub(r'\d{4}(?: \d{4})*(\d{4})$', r'xxxx xxxx xxxx \1', value)
    elif pii_type == 'email':
        parts = value.split('@')
        if len(parts) == 2:
            return f"person{idx}@{parts[1]}"
        return value
    elif pii_type == 'pan':
        return 'XXXXXXXXXX'
    else:
        return value
