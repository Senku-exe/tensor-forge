from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, Tuple

# Order: (M, L, T, I, Theta, N, J)
BASE_NAMES = ("kg", "m", "s", "A", "K", "mol", "cd")
DimVec = Tuple[int, int, int, int, int, int, int]

def _v(m=0, l=0, t=0, i=0, th=0, n=0, j=0) -> DimVec:
    return (m, l, t, i, th, n, j)

# unit -> (scale_to_SI, dimension_vector)
UNITS: Dict[str, Tuple[float, DimVec]] = {
    "1": (1.0, _v()),
    "kg": (1.0, _v(m=1)), "g": (1e-3, _v(m=1)), "mg": (1e-6, _v(m=1)),
    "m": (1.0, _v(l=1)), "cm": (1e-2, _v(l=1)), "mm": (1e-3, _v(l=1)), "um": (1e-6, _v(l=1)), "nm": (1e-9, _v(l=1)), "km": (1e3, _v(l=1)),
    "s": (1.0, _v(t=1)), "ms": (1e-3, _v(t=1)), "us": (1e-6, _v(t=1)), "ns": (1e-9, _v(t=1)), "min": (60.0, _v(t=1)), "h": (3600.0, _v(t=1)),
    "A": (1.0, _v(i=1)), "mA": (1e-3, _v(i=1)),
    "K": (1.0, _v(th=1)),
    "mol": (1.0, _v(n=1)),
    "cd": (1.0, _v(j=1)),
    # Derived SI
    "Hz": (1.0, _v(t=-1)), "kHz": (1e3, _v(t=-1)), "MHz": (1e6, _v(t=-1)), "GHz": (1e9, _v(t=-1)),
    "N": (1.0, _v(m=1, l=1, t=-2)), "kN": (1e3, _v(m=1, l=1, t=-2)),
    "Pa": (1.0, _v(m=1, l=-1, t=-2)), "kPa": (1e3, _v(m=1, l=-1, t=-2)), "bar": (1e5, _v(m=1, l=-1, t=-2)),
    "J": (1.0, _v(m=1, l=2, t=-2)), "kJ": (1e3, _v(m=1, l=2, t=-2)), "eV": (1.602176634e-19, _v(m=1, l=2, t=-2)),
    "meV": (1.602176634e-22, _v(m=1, l=2, t=-2)), "keV": (1.602176634e-16, _v(m=1, l=2, t=-2)),
    "kWh": (3.6e6, _v(m=1, l=2, t=-2)),
    "W": (1.0, _v(m=1, l=2, t=-3)), "mW": (1e-3, _v(m=1, l=2, t=-3)), "kW": (1e3, _v(m=1, l=2, t=-3)),
    "C": (1.0, _v(i=1, t=1)),
    "V": (1.0, _v(m=1, l=2, t=-3, i=-1)), "mV": (1e-3, _v(m=1, l=2, t=-3, i=-1)),
    "ohm": (1.0, _v(m=1, l=2, t=-3, i=-2)),
    "F": (1.0, _v(m=-1, l=-2, t=4, i=2)), "uF": (1e-6, _v(m=-1, l=-2, t=4, i=2)), "pF": (1e-12, _v(m=-1, l=-2, t=4, i=2)),
    "T": (1.0, _v(m=1, t=-2, i=-1)), "mT": (1e-3, _v(m=1, t=-2, i=-1)),
    "H": (1.0, _v(m=1, l=2, t=-2, i=-2)),
}

@dataclass
class UnitValue:
    scale: float
    dim: DimVec

    def mul(self, other: "UnitValue") -> "UnitValue":
        return UnitValue(self.scale * other.scale, tuple(a + b for a, b in zip(self.dim, other.dim)))  # type: ignore

    def div(self, other: "UnitValue") -> "UnitValue":
        return UnitValue(self.scale / other.scale, tuple(a - b for a, b in zip(self.dim, other.dim)))  # type: ignore

    def pow(self, exp: int) -> "UnitValue":
        return UnitValue(self.scale ** exp, tuple(a * exp for a in self.dim))  # type: ignore

    def canonical(self) -> str:
        num = [f"{n}^{e}" if e != 1 else n for n, e in zip(BASE_NAMES, self.dim) if e > 0]
        den = [f"{n}^{-e}" if -e != 1 else n for n, e in zip(BASE_NAMES, self.dim) if e < 0]
        if not num and not den:
            return "1"
        lhs = "*".join(num) if num else "1"
        return lhs if not den else f"{lhs}/({'*'.join(den)})"

TOKEN_RE = re.compile(r"\s*([A-Za-z]+|[0-9]+|[*/^()-])\s*")

def parse_unit(expr: str) -> UnitValue:
    tokens = [m.group(1) for m in TOKEN_RE.finditer(expr)]
    if "".join(tokens) != re.sub(r"\s+", "", expr):
        raise ValueError(f"Invalid characters in unit expression: {expr!r}")
    pos = 0

    def parse_expr() -> UnitValue:
        nonlocal pos
        val = parse_pow()
        while pos < len(tokens) and tokens[pos] in ("*", "/"):
            op = tokens[pos]; pos += 1
            rhs = parse_pow()
            val = val.mul(rhs) if op == "*" else val.div(rhs)
        return val

    def parse_pow() -> UnitValue:
        nonlocal pos
        val = parse_atom()
        if pos < len(tokens) and tokens[pos] == "^":
            pos += 1
            sign = 1
            if pos < len(tokens) and tokens[pos] == "-":
                sign = -1; pos += 1
            exp = sign * int(tokens[pos]); pos += 1
            val = val.pow(exp)
        return val

    def parse_atom() -> UnitValue:
        nonlocal pos
        tok = tokens[pos]
        if tok == "(":
            pos += 1
            val = parse_expr()
            if tokens[pos] != ")":
                raise ValueError("Unclosed parenthesis")
            pos += 1
            return val
        pos += 1
        if tok not in UNITS:
            raise ValueError(f"Unknown unit: {tok!r}")
        sc, dm = UNITS[tok]
        return UnitValue(sc, dm)

    res = parse_expr()
    if pos != len(tokens):
        raise ValueError(f"Unexpected trailing token: {tokens[pos]!r}")
    return res

def check_compatible(expr_a: str, expr_b: str) -> dict:
    ua, ub = parse_unit(expr_a), parse_unit(expr_b)
    ok = ua.dim == ub.dim
    return {
        "compatible": ok,
        "lhs_canonical": ua.canonical(),
        "rhs_canonical": ub.canonical(),
        "factor_lhs_to_rhs": (ua.scale / ub.scale) if ok else None,
    }

def convert(value: float, from_unit: str, to_unit: str) -> float:
    chk = check_compatible(from_unit, to_unit)
    if not chk["compatible"]:
        raise ValueError(f"Incompatible dimensions: {from_unit} [{chk['lhs_canonical']}] vs {to_unit} [{chk['rhs_canonical']}]")
    return value * chk["factor_lhs_to_rhs"]
