import pytest

from es_validators import (ccc_check_digits, format_iban, iban_from_ccc, is_valid_ccc,
                           is_valid_iban)
from es_validators.cli import main

# The IBAN used as an example in many Spanish banking guides.
EXAMPLE_CCC = "21000418450200051332"
EXAMPLE_IBAN = "ES9121000418450200051332"


def test_ccc():
    assert ccc_check_digits("2100", "0418", "0200051332") == "45"
    assert is_valid_ccc(EXAMPLE_CCC)
    assert is_valid_ccc("2100-0418-45-0200051332")
    assert not is_valid_ccc("21000418460200051332")
    assert not is_valid_ccc("2100041845020005133")
    with pytest.raises(ValueError):
        ccc_check_digits("21", "0418", "0200051332")


def test_iban_from_ccc_round_trip():
    assert iban_from_ccc(EXAMPLE_CCC) == EXAMPLE_IBAN
    assert is_valid_iban(iban_from_ccc("00491500051234567892"))
    with pytest.raises(ValueError):
        iban_from_ccc("21000418460200051332")


@pytest.mark.parametrize("iban, ok", [
    (EXAMPLE_IBAN, True),
    ("es91 2100 0418 4502 0005 1332", True),
    ("ES9221000418450200051332", False),     # wrong IBAN check digits
    ("ES912100041845020005133", False),      # one digit short
    ("DE89370400440532013000", True),
    ("GB29NWBK60161331926819", True),
    ("GB29NWBK60161331926818", False),
])
def test_iban(iban, ok):
    assert is_valid_iban(iban) is ok


def test_format_iban():
    assert format_iban(EXAMPLE_IBAN) == "ES91 2100 0418 4502 0005 1332"


def test_cli(capsys):
    assert main(["12345678Z", EXAMPLE_IBAN, EXAMPLE_CCC]) == 0
    out = capsys.readouterr().out
    assert "OK  DNI  12345678Z" in out
    assert "ES91 2100 0418 4502 0005 1332" in out
    assert main(["12345678A", "--json"]) == 1
    assert '"valid": false' in capsys.readouterr().out
