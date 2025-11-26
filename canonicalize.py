import hashlib
import re

def normalize_whitespace(s: str) -> str:
    return ' '.join(s.split()) if s else ''

def canonicalize(record: dict) -> dict:
    out = {}
    out['name'] = normalize_whitespace((record.get('name') or '').strip().lower())
    out['address'] = normalize_whitespace((record.get('address') or '').strip().lower())
    phone = record.get('phone') or ''
    out['phone'] = re.sub(r'\D', '', phone)
    out['email'] = (record.get('email') or '').strip().lower()
    out['timestamp'] = record.get('timestamp')
    return out

def fingerprint(canonical: dict) -> str:
    parts = [canonical.get('name',''), canonical.get('address',''), canonical.get('phone',''), canonical.get('email','')]
    s = '|'.join(parts)
    return hashlib.sha256(s.encode('utf-8')).hexdigest()
