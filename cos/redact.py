"""Zero-LLM secret detection and redaction before storing memories or profile values."""
import re

_PATTERNS = [
    ("private_key", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z0-9 ]*PRIVATE KEY-----|$)")),
    ("api_key", re.compile(r"\bsk-(?:ant-|proj-|live-|test-)?[A-Za-z0-9_\-]{16,}")),
    ("api_key", re.compile(r"\b(?:sk|rk|pk)_(?:live|test)_[A-Za-z0-9]{16,}")),
    ("github_token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{30,})")),
    ("aws_key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("google_key", re.compile(r"\bAIza[0-9A-Za-z_\-]{30,}")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("bearer_token", re.compile(r"(?i)(?<=\bbearer\s)[A-Za-z0-9._~+/\-]{20,}=*")),
]
_URL_CREDS = re.compile(r"(\b[a-z][a-z0-9+.\-]*://[^\s:/@]+:)([^\s@/]+)(@)", re.I)
_ASSIGN = re.compile(
    r"(?i)\b(password|passwd|pwd|passphrase|secret|api[_-]?key|access[_-]?token|auth[_-]?token|token)"
    r"(\s*[:=]\s*[\"']?)([^\s\"',;]{4,})"
)


def redact(text):
    """Mask detected credentials/tokens before persisting to SQLite."""
    if not text:
        return text
    out = text
    for kind, pat in _PATTERNS:
        out = pat.sub(f"[REDACTED:{kind}]", out)
    out = _URL_CREDS.sub(r"\1[REDACTED:url_password]\3", out)
    out = _ASSIGN.sub(lambda m: f"{m.group(1)}{m.group(2)}[REDACTED:secret]", out)
    return out
