"""The one rounding rule for every printed figure.

A value is computed from integer counts as an exact fraction (or, for a square-root interval end, as a 40-digit
decimal that is converted to the exact fraction it represents) and rounded half up: a value exactly halfway goes
to the larger number, so 0.5 points prints as 1 and -42.5 prints as -42. No binary float is ever rounded.
"""

from __future__ import annotations

from decimal import Decimal
from fractions import Fraction
import math

Number = Fraction | Decimal | int


def exact(x: Number) -> Fraction:
    """The exact fraction a number stands for."""
    return x if isinstance(x, Fraction) else Fraction(x)


def fixed(x: Number, places: int = 1) -> str:
    """Round half up to `places` decimals and print without exponent."""
    scaled = math.floor(exact(x) * 10**places + Fraction(1, 2))
    sign = "-" if scaled < 0 else ""
    digits = str(abs(scaled)).rjust(places + 1, "0")
    return sign + (digits[:-places] + "." + digits[-places:] if places else digits)


def pct(x: Number, places: int = 1) -> str:
    """A proportion (0 to 1) as a percentage string."""
    return fixed(exact(x) * 100, places)


def signed_pts(x: Number, places: int = 1) -> str:
    """A difference in proportions as signed percentage points."""
    s = pct(x, places)
    return s if s.startswith("-") or set(s) <= {"0", "."} else "+" + s
