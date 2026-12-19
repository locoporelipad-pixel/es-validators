"""Spanish bank accounts: the old 20-digit CCC and the IBAN built from it."""

from __future__ import annotations

import re

_CLEAN = re.compile(r"[\s.\-_/]")
_CCC_WEIGHTS = (1, 2, 4, 8, 5, 10, 9, 7, 3, 6)

# IBAN length by country, for the SEPA countries most often seen in Spain.
IBAN_LENGTHS = {
    "AD": 24, "AT": 20, "BE": 16, "CH": 21, "DE": 22, "DK": 18, "ES": 24,
    "FI": 18, "FR": 27, "GB": 22, "GI": 23, "IE": 22, "IT": 27, "LU": 20,
    "MC": 27, "NL": 18, "NO": 15, "PL": 28, "PT": 25, "SE": 24,
}


def _clean(value: str) -> str:
    return _CLEAN.sub("", value or "").upper()


def _ccc_digit(ten_digits: str) -> str:
    total = sum(int(d) * w for d, w in zip(ten_digits, _CCC_WEIGHTS))
    d = 11 - total % 11
    return {11: "0", 10: "1"}.get(d, str(d))


def ccc_check_digits(bank: str, branch: str, account: str) -> str:
    """The two control digits of a CCC (``EEEE OOOO DC NNNNNNNNNN``)."""
    if not (re.fullmatch(r"\d{4}", bank) and re.fullmatch(r"\d{4}", branch)
            and re.fullmatch(r"\d{10}", account)):
        raise ValueError("bank and branch take 4 digits, account takes 10")
    return _ccc_digit("00" + bank + branch) + _ccc_digit(account)


def is_valid_ccc(value: str) -> bool:
    v = _clean(value)
    if not re.fullmatch(r"\d{20}", v):
        return False
    return v[8:10] == ccc_check_digits(v[:4], v[4:8], v[10:])


def _mod97(numeric: str) -> int:
    # chunked so it also works on platforms without big integers
    rest = 0
    for i in range(0, len(numeric), 9):
        rest = int(str(rest) + numeric[i:i + 9]) % 97
    return rest


def _to_numeric(text: str) -> str:
    return "".join(str(int(ch, 36)) for ch in text)


def is_valid_iban(value: str) -> bool:
    """ISO 13616 check (mod 97). Spanish IBANs also get their CCC checked."""
    v = _clean(value)
    if not re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{8,30}", v):
        return False
    expected = IBAN_LENGTHS.get(v[:2])
    if expected and len(v) != expected:
        return False
    if _mod97(_to_numeric(v[4:] + v[:4])) != 1:
        return False
    return v[:2] != "ES" or is_valid_ccc(v[4:])


def iban_from_ccc(ccc: str) -> str:
    """Build the Spanish IBAN for a valid CCC.

    >>> iban_from_ccc("2100 0418 45 0200051332")
    'ES9121000418450200051332'
    """
    v = _clean(ccc)
    if not is_valid_ccc(v):
        raise ValueError("not a valid CCC")
    check = 98 - _mod97(_to_numeric(v + "ES00"))
    return f"ES{check:02d}{v}"


def format_iban(value: str) -> str:
    """Group in blocks of four, the way it is printed on paper."""
    v = _clean(value)
    return " ".join(v[i:i + 4] for i in range(0, len(v), 4))
