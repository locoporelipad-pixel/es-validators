"""Command line: ``es-validate 12345678Z ES9121000418450200051332 ...``."""

from __future__ import annotations

import argparse
import json
import sys

from . import bank, nif


def check(value: str) -> dict:
    cleaned = bank._clean(value)
    if len(cleaned) > 10 and cleaned[:2].isalpha() and cleaned[2:4].isdigit():
        ok = bank.is_valid_iban(cleaned)
        return {"input": value, "kind": "IBAN", "valid": ok,
                "formatted": bank.format_iban(cleaned) if ok else None}
    if cleaned.isdigit() and len(cleaned) == 20:
        ok = bank.is_valid_ccc(cleaned)
        return {"input": value, "kind": "CCC", "valid": ok,
                "iban": bank.iban_from_ccc(cleaned) if ok else None}
    r = nif.identify(value)
    return {"input": value, "kind": r.kind, "valid": r.valid, "normalized": r.value,
            "detail": r.detail or None}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="es-validate",
        description="Validate Spanish DNI, NIE, NIF, CIF, IBAN and CCC numbers.")
    p.add_argument("values", nargs="*", help="values to check (default: read stdin, one per line)")
    p.add_argument("--json", action="store_true", help="print one JSON object per value")
    args = p.parse_args(argv)

    values = args.values or [line.strip() for line in sys.stdin if line.strip()]
    all_ok = True
    for v in values:
        r = check(v)
        all_ok &= r["valid"]
        if args.json:
            print(json.dumps(r, ensure_ascii=False))
        else:
            mark = "OK " if r["valid"] else "BAD"
            extra = r.get("formatted") or r.get("iban") or r.get("detail") or ""
            print(f"{mark} {r['kind'] or '?':<4} {v}" + (f"  ({extra})" if extra else ""))
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
