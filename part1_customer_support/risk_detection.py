import re


RISK_PATTERNS = {
    "data_loss": (
        r"\bdata loss\b",
        r"\b(files|projects|documents|data)\b.{0,80}"
        r"\b(disappeared|missing|deleted|lost|gone)\b",
        r"\b(lost|missing|deleted)\b.{0,80}"
        r"\b(files|projects|documents|data)\b"
    ),
    "service_outage": (
        r"\bservice outage\b",
        r"\bsystem outage\b",
        r"\b(service|server|website|system) is down\b"
    ),
    "security_breach": (
        r"\bsecurity breach\b",
        r"\bdata breach\b",
        r"\bhacked\b",
        r"\bunauthori[sz]ed access\b"
    )
}


def detect_critical_risks(email_text):

    text = " ".join(email_text.casefold().split())

    return {
        field: any(
            re.search(pattern, text)
            for pattern in patterns
        )
        for field, patterns in RISK_PATTERNS.items()
    }
    