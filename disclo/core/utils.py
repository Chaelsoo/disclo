import re

EMAIL_RE = re.compile(
    r"[a-zA-Z0-9_.+-]+"
    r"@"
    r"[a-zA-Z0-9-]+"
    r"\.[a-zA-Z]{2,10}"
    r"(?:\.[a-zA-Z]{2,6})?"
)

NOISE_DOMAINS = {
    "example.com", "test.com", "domain.com", "w3.org",
    "schema.org", "mycompany.com", "yourcompany.com", "email.com",
}

NOISE_EMAILS_EXACT = {
    "your@email.com", "test@test.com", "user@example.com",
    "name@domain.com", "email@email.com",
}

NOISE_PREFIXES = {"alex", "john", "jane", "user", "name", "email", "test"}


def valid_email(email: str) -> bool:
    if not EMAIL_RE.fullmatch(email):
        return False
    local, domain = email.rsplit("@", 1)
    domain = domain.lower()
    if domain[0].isdigit():
        return False
    if domain in NOISE_DOMAINS:
        return False
    if local.lower() in NOISE_PREFIXES and domain in {"gmail.com", "yahoo.com", "hotmail.com"}:
        return False
    if email.lower() in NOISE_EMAILS_EXACT:
        return False
    if local.lower() in {"your", "noreply", "no-reply", "donotreply"}:
        return False
    return True


def emails_from(text: str) -> list[str]:
    return [e for e in EMAIL_RE.findall(text) if valid_email(e)]
