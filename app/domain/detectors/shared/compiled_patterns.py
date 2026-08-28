EMAIL_PATTERN = (
    r"(?!\.)[A-Za-z0-9._%+-]{1,64}"
    r"(?<!\.)@(?:[A-Za-z0-9-]{1,63}\.)+"
    r"[A-Za-z]{2,63}"
)

CURP_PATTERN = r"\b[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]\d\b"

RFC_PATTERN = r"\b[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}\b"

PHONE_PATTERN = r"\b(?:\+52\s?)?\d{10}\b"

CLABE_PATTERN = r"\b\d{18}\b"

NSS_PATTERN = r"\b\d{11}\b"
