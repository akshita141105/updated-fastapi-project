# app/utils/email_validation.py
import re
import dns.resolver

# 1️⃣ Regex check
def is_valid_email_format(email: str) -> bool:
    """
    Check if the email format is valid.
    """
    regex = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(regex, email) is not None


# 2️⃣ Blacklist check
BLACKLISTED_DOMAINS = ["example.com", "test.com", "fake.com"]

def is_blacklisted_email(email: str) -> bool:
    """
    Return True if email domain is blacklisted.
    """
    domain = email.split("@")[-1].lower()
    return domain in BLACKLISTED_DOMAINS


# 3️⃣ MX record check
def is_mx_record_valid(email: str) -> bool:
    """
    Check if the email domain has valid MX records.
    Requires 'dnspython' package: pip install dnspython
    """
    domain = email.split("@")[-1]
    try:
        records = dns.resolver.resolve(domain, 'MX')
        return len(records) > 0
    except Exception:
        return False