"""Interval arithmetic on integer counts. Standard library only.

Wilson score interval for one proportion, Newcombe's hybrid score interval for a difference of two proportions
(method 10 in Newcombe 1998), and a pooled two-proportion z statistic. All three treat each command (or session)
as an independent trial. Commands inside one session are not independent, so the intervals are narrower than the
data deserve; the placebo comparison in `analysis.py` does not rely on that assumption.
"""

from __future__ import annotations

from decimal import Decimal, localcontext
from fractions import Fraction

Z95 = Decimal("1.959963984540054")  # standard normal 97.5th percentile
PRECISION = 40


def proportion(k: int, n: int) -> Fraction:
    if n <= 0 or not 0 <= k <= n:
        raise ValueError(f"need 0 <= k <= n and n > 0, got k={k}, n={n}")
    return Fraction(k, n)


def wilson(k: int, n: int) -> tuple[Decimal, Decimal]:
    """Wilson score interval for k successes in n trials, as proportions."""
    proportion(k, n)
    with localcontext() as ctx:
        ctx.prec = PRECISION
        nn, p, z2 = Decimal(n), Decimal(k) / Decimal(n), Z95 * Z95
        denom = 1 + z2 / nn
        centre = (p + z2 / (2 * nn)) / denom
        half = Z95 * (p * (1 - p) / nn + z2 / (4 * nn * nn)).sqrt() / denom
        return max(Decimal(0), centre - half), min(Decimal(1), centre + half)


def newcombe_diff(k1: int, n1: int, k2: int, n2: int) -> tuple[Fraction, Decimal, Decimal]:
    """Difference p1 - p2 with Newcombe's hybrid score 95% interval. Returns (difference, low, high)."""
    p1, p2 = proportion(k1, n1), proportion(k2, n2)
    l1, u1 = wilson(k1, n1)
    l2, u2 = wilson(k2, n2)
    with localcontext() as ctx:
        ctx.prec = PRECISION
        d1, d2 = Decimal(p1.numerator) / Decimal(p1.denominator), Decimal(p2.numerator) / Decimal(p2.denominator)
        diff = d1 - d2
        low = diff - ((d1 - l1) ** 2 + (u2 - d2) ** 2).sqrt()
        high = diff + ((u1 - d1) ** 2 + (d2 - l2) ** 2).sqrt()
        return p1 - p2, low, high


def pooled_z(k1: int, n1: int, k2: int, n2: int) -> Decimal | None:
    """Pooled two-proportion z statistic for p1 - p2; None when the pooled rate is 0 or 1."""
    p1, p2 = proportion(k1, n1), proportion(k2, n2)
    pooled = Fraction(k1 + k2, n1 + n2)
    if pooled in (0, 1):
        return None
    var = pooled * (1 - pooled) * (Fraction(1, n1) + Fraction(1, n2))
    with localcontext() as ctx:
        ctx.prec = PRECISION
        num = p1 - p2
        return (Decimal(num.numerator) / Decimal(num.denominator)) / (Decimal(var.numerator) / Decimal(var.denominator)).sqrt()
