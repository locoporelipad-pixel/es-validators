"""Validate and normalize Spanish identifiers: DNI, NIE, NIF, CIF, IBAN and CCC."""

from .bank import ccc_check_digits, format_iban, iban_from_ccc, is_valid_ccc, is_valid_iban
from .nif import (
    Result,
    cif_control,
    dni_letter,
    identify,
    is_valid_cif,
    is_valid_dni,
    is_valid_nie,
    is_valid_nif,
    is_valid_special_nif,
    normalize,
)

__version__ = "0.1.0"

__all__ = [
    "Result", "ccc_check_digits", "cif_control", "dni_letter", "format_iban", "iban_from_ccc",
    "identify", "is_valid_ccc", "is_valid_cif", "is_valid_dni", "is_valid_iban", "is_valid_nie",
    "is_valid_nif", "is_valid_special_nif", "normalize",
]
