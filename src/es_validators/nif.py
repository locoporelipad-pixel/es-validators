"""Spanish tax identifiers: DNI, NIE, special NIF (K/L/M) and CIF.

All functions accept loosely formatted input (lowercase, spaces, dots, dashes
and an optional ``ES`` VAT prefix) and work on the normalized form.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

DNI_LETTERS = "TRWAGMYFPDXBNJZSQVHLCKE"
NIE_PREFIX = {"X": "0", "Y": "1", "Z": "2"}
CIF_ORG_LETTERS = "ABCDEFGHJNPQRSUVW"
CIF_CONTROL_LETTERS = "JABCDEFGHI"
# Organisation types whose control character must be a letter / a digit.
CIF_LETTER_CONTROL = set("NPQRSW")
CIF_DIGIT_CONTROL = set("ABEH")

CIF_ORG_TYPES = {
    "A": "Sociedad anónima",
    "B": "Sociedad de responsabilidad limitada",
    "C": "Sociedad colectiva",
    "D": "Sociedad comanditaria",
    "E": "Comunidad de bienes y herencia yacente",
    "F": "Sociedad cooperativa",
    "G": "Asociación",
    "H": "Comunidad de propietarios",
    "J": "Sociedad civil",
    "N": "Entidad extranjera",
    "P": "Corporación local",
    "Q": "Organismo público",
    "R": "Congregación o institución religiosa",
    "S": "Órgano de la Administración del Estado",
    "U": "Unión temporal de empresas",
    "V": "Otros tipos no definidos",
    "W": "Establecimiento permanente de entidad no residente",
}

_CLEAN = re.compile(r"[\s.\-_/]")


@dataclass(frozen=True)
class Result:
    """Outcome of :func:`identify`."""

    value: str
    kind: str | None
    valid: bool
    detail: str = ""

    def __bool__(self) -> bool:
        return self.valid


def normalize(value: str) -> str:
    """Uppercase, strip separators and the ``ES`` VAT prefix.

    >>> normalize(" es-12.345.678-z ")
    '12345678Z'
    """
    v = _CLEAN.sub("", value or "").upper()
    if v.startswith("ES") and len(v) == 11:
        v = v[2:]
    return v


def dni_letter(number: int | str) -> str:
    """Control letter for a DNI number (up to 8 digits)."""
    return DNI_LETTERS[int(number) % 23]


def is_valid_dni(value: str) -> bool:
    v = normalize(value)
    return bool(re.fullmatch(r"\d{8}[A-Z]", v)) and v[-1] == dni_letter(v[:8])


def is_valid_nie(value: str) -> bool:
    v = normalize(value)
    if not re.fullmatch(r"[XYZ]\d{7}[A-Z]", v):
        return False
    return v[-1] == dni_letter(NIE_PREFIX[v[0]] + v[1:8])


def is_valid_special_nif(value: str) -> bool:
    """K (minors under 14), L (non-residents) and M (foreigners without NIE)."""
    v = normalize(value)
    return bool(re.fullmatch(r"[KLM]\d{7}[A-Z]", v)) and v[-1] == dni_letter(v[1:8])


def cif_control(org_letter: str, digits: str) -> tuple[str, str]:
    """Return the ``(digit, letter)`` control pair for a CIF body.

    ``digits`` are the seven digits after the organisation letter.
    """
    if not re.fullmatch(r"\d{7}", digits):
        raise ValueError("a CIF body has exactly seven digits")
    total = 0
    for i, ch in enumerate(digits):
        n = int(ch)
        if i % 2 == 0:  # 1st, 3rd, 5th and 7th positions are doubled
            n *= 2
            n = n // 10 + n % 10
        total += n
    d = (10 - total % 10) % 10
    return str(d), CIF_CONTROL_LETTERS[d]


def is_valid_cif(value: str) -> bool:
    v = normalize(value)
    if not re.fullmatch(rf"[{CIF_ORG_LETTERS}]\d{{7}}[0-9A-J]", v):
        return False
    digit, letter = cif_control(v[0], v[1:8])
    control = v[-1]
    if v[0] in CIF_LETTER_CONTROL:
        return control == letter
    if v[0] in CIF_DIGIT_CONTROL:
        return control == digit
    return control in (digit, letter)


def identify(value: str) -> Result:
    """Detect which kind of identifier ``value`` is and validate it.

    >>> identify("X1234567L").kind
    'NIE'
    """
    v = normalize(value)
    if not v:
        return Result(v, None, False, "empty")
    first = v[0]
    if first.isdigit():
        ok = is_valid_dni(v)
        return Result(v, "DNI", ok, "" if ok else "wrong control letter or format")
    if first in NIE_PREFIX:
        ok = is_valid_nie(v)
        return Result(v, "NIE", ok, "" if ok else "wrong control letter or format")
    if first in "KLM":
        ok = is_valid_special_nif(v)
        return Result(v, "NIF", ok, "" if ok else "wrong control letter or format")
    if first in CIF_ORG_LETTERS:
        ok = is_valid_cif(v)
        return Result(v, "CIF", ok, CIF_ORG_TYPES[first] if ok else "wrong control character or format")
    return Result(v, None, False, "unknown format")


def is_valid_nif(value: str) -> bool:
    """True for any valid DNI, NIE, special NIF or CIF."""
    return identify(value).valid
