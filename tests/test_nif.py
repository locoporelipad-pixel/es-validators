import pytest

from es_validators import (cif_control, dni_letter, identify, is_valid_cif, is_valid_dni,
                           is_valid_nie, is_valid_nif, is_valid_special_nif, normalize)


@pytest.mark.parametrize("raw, expected", [
    ("12345678z", "12345678Z"),
    (" 12.345.678-Z ", "12345678Z"),
    ("ES12345678Z", "12345678Z"),
    ("es-b12345674", "B12345674"),
    ("x-1234567-l", "X1234567L"),
])
def test_normalize(raw, expected):
    assert normalize(raw) == expected


def test_dni():
    assert dni_letter(12345678) == "Z"
    assert dni_letter(0) == "T"
    assert is_valid_dni("12345678Z")
    assert is_valid_dni("00000000T")
    assert not is_valid_dni("12345678A")
    assert not is_valid_dni("1234567Z")


def test_nie():
    assert is_valid_nie("X1234567L")
    assert is_valid_nie("Y" + "1234567" + dni_letter("11234567"))
    assert is_valid_nie("Z" + "1234567" + dni_letter("21234567"))
    assert not is_valid_nie("X1234567T")
    assert not is_valid_nie("W1234567L")


def test_special_nif():
    assert is_valid_special_nif("K7654321J")
    assert is_valid_special_nif("L7654321J")
    assert not is_valid_special_nif("M7654321A")


def test_cif_control_pairs():
    assert cif_control("B", "1234567") == ("4", "D")
    assert cif_control("Q", "2826000") == ("8", "H")
    with pytest.raises(ValueError):
        cif_control("B", "123")


@pytest.mark.parametrize("cif, ok", [
    ("B12345674", True),   # S.L.: control must be a digit
    ("B1234567D", False),
    ("A58000019", True),   # S.A.: digit
    ("Q2826000H", True),   # public body: control must be a letter
    ("Q28260008", False),
    ("G12345674", True),   # association: digit or letter
    ("G1234567D", True),
    ("B12345675", False),
    ("I12345674", False),  # I is not an organisation letter
])
def test_cif(cif, ok):
    assert is_valid_cif(cif) is ok


def test_identify():
    assert identify("12345678Z").kind == "DNI"
    assert identify("X1234567L").kind == "NIE"
    assert identify("K7654321J").kind == "NIF"
    r = identify("B12345674")
    assert r.kind == "CIF" and r and r.detail == "Sociedad de responsabilidad limitada"
    assert not identify("")
    assert identify("??").kind is None


def test_is_valid_nif_accepts_every_kind():
    for v in ("12345678Z", "X1234567L", "K7654321J", "B12345674"):
        assert is_valid_nif(v)
    assert not is_valid_nif("12345678A")
