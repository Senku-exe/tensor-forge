from __future__ import annotations

import argparse
import json
from .core import check_compatible, convert

def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="tensor-forge", description="7D SI dimensional analysis & unit converter.")
    sub = p.add_subparsers(dest="cmd", required=True)
    ck = sub.add_parser("check", help="Verify two unit expressions are dimensionally compatible")
    ck.add_argument("lhs")
    ck.add_argument("rhs")
    cv = sub.add_parser("convert", help="Convert a numeric value between compatible units")
    cv.add_argument("value", type=float)
    cv.add_argument("from_unit")
    cv.add_argument("to_unit")
    args = p.parse_args(argv)
    if args.cmd == "check":
        res = check_compatible(args.lhs, args.rhs)
        print(json.dumps(res, indent=2))
        return 0 if res["compatible"] else 1
    out = convert(args.value, args.from_unit, args.to_unit)
    print(f"{args.value} {args.from_unit} = {out:.10g} {args.to_unit}")
    return 0
