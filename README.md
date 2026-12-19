# es-validators

[![tests](https://github.com/locoporelipad-pixel/es-validators/actions/workflows/tests.yml/badge.svg)](https://github.com/locoporelipad-pixel/es-validators/actions/workflows/tests.yml)
![python](https://img.shields.io/badge/python-3.11%2B-blue)
![dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)
![license](https://img.shields.io/badge/license-MIT-lightgrey)

Validate and normalize **Spanish identifiers** in plain Python, with no dependencies:

| Identifier | What it is | Check |
|---|---|---|
| **DNI** | National ID of Spanish citizens (`12345678Z`) | mod 23 control letter |
| **NIE** | Foreigner ID (`X1234567L`, `Y…`, `Z…`) | X/Y/Z → 0/1/2, then mod 23 |
| **NIF K/L/M** | Minors, non-residents, foreigners without NIE | mod 23 control letter |
| **CIF** | Tax ID of companies and other entities (`B12345674`) | Luhn-like sum; digit or letter depending on the entity type |
| **IBAN** | Any SEPA IBAN, with length per country | ISO 13616 mod 97 |
| **CCC** | The old 20-digit Spanish bank account (`EEEE OOOO DC NNNNNNNNNN`) | two mod 11 control digits |

Input is forgiving: lowercase, spaces, dots, dashes and the `ES` VAT prefix are all accepted
(`es-12.345.678-z` is the same as `12345678Z`).

## Install

```bash
pip install git+https://github.com/locoporelipad-pixel/es-validators
```

## Use it from Python

```python
from es_validators import identify, is_valid_nif, is_valid_iban, iban_from_ccc

identify("B12345674")
# Result(value='B12345674', kind='CIF', valid=True, detail='Sociedad de responsabilidad limitada')

is_valid_nif("X1234567L")          # True  (DNI, NIE, K/L/M NIF or CIF)
is_valid_iban("ES91 2100 0418 4502 0005 1332")   # True, and its CCC digits are checked too
iban_from_ccc("2100 0418 45 0200051332")         # 'ES9121000418450200051332'
```

Lower-level helpers are exported too: `dni_letter`, `cif_control`, `ccc_check_digits`,
`normalize`, `format_iban`.

### Spanish IBANs get a double check

An IBAN can pass the international mod 97 test while carrying a wrong Spanish account inside:
if the IBAN was computed from an account number that was already mistyped, its check digits
are perfectly consistent with the mistake. For `ES` IBANs the embedded CCC control digits
(`DC`) are validated as well, which catches exactly that case.

## Use it from the terminal

```console
$ es-validate 12345678Z X1234567L "2100 0418 45 0200051332" B12345675
OK  DNI  12345678Z
OK  NIE  X1234567L
OK  CCC  2100 0418 45 0200051332  (ES9121000418450200051332)
BAD CIF  B12345675  (wrong control character or format)
```

It also reads one value per line from stdin, prints JSON with `--json`, and exits with `1` if
anything is invalid, so it fits in shell pipelines and CI checks:

```bash
cut -d';' -f3 suppliers.csv | es-validate --json > report.jsonl
```

## How the checks work

- **DNI / NIE / NIF:** the number modulo 23 indexes `TRWAGMYFPDXBNJZSQVHLCKE`. For an NIE the
  leading X, Y or Z is replaced by 0, 1 or 2 first.
- **CIF:** the seven digits are summed, doubling (and adding the digits of) those in odd
  positions. The control is `(10 - sum % 10) % 10`, written as that digit or as the letter at
  that position in `JABCDEFGHI`. Entities `N P Q R S W` must use the letter, `A B E H` the digit,
  and the rest may use either.
- **CCC:** each control digit is `11 - (weighted sum % 11)` with weights
  `1 2 4 8 5 10 9 7 3 6`, mapping 11 → 0 and 10 → 1. The first one covers bank and branch, the
  second one the account number.
- **IBAN:** the first four characters move to the end, letters become numbers (A = 10 … Z = 35)
  and the result modulo 97 must be 1.

A valid control character only means the number is well formed, not that it has been issued.

## Development

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[test]"
pytest
```

All the identifiers in the tests are synthetic or the standard examples published in banking
guides.

## License

MIT
