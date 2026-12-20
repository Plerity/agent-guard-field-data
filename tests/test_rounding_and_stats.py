from decimal import Decimal
from fractions import Fraction

import pytest

from agf.rounding import fixed, pct, signed_pts
from agf.stats import newcombe_diff, pooled_z, proportion, wilson


def test_half_goes_to_the_larger_number() -> None:
    assert pct(Fraction(21, 40), 0) == "53"  # 52.5
    assert fixed(Fraction(-85, 2), 0) == "-42"  # -42.5
    assert fixed(Fraction(1, 8), 2) == "0.13"
    assert fixed(Fraction(-1, 8), 2) == "-0.12"


def test_no_binary_float_surprise() -> None:
    # 0.285 as a float is a hair below 0.285; the exact fraction 57/200 is exactly halfway and rounds up
    assert fixed(Fraction(57, 200), 2) == "0.29"
    assert pct(Fraction(1, 3)) == "33.3"


def test_zero_and_sign_printing() -> None:
    assert fixed(Fraction(-1, 100), 1) == "0.0"
    assert signed_pts(Fraction(0)) == "0.0"
    assert signed_pts(Fraction(3, 100)) == "+3.0"
    assert signed_pts(Fraction(-3, 100)) == "-3.0"
    assert fixed(Fraction(5), 0) == "5"


def test_decimal_is_read_exactly() -> None:
    assert fixed(Decimal("0.125"), 2) == "0.13"
    assert pct(Decimal("0.0552"), 2) == "5.52"


def test_wilson_matches_published_value() -> None:
    lo, hi = wilson(10, 100)
    assert fixed(lo, 4) == "0.0552"
    assert fixed(hi, 4) == "0.1744"


def test_wilson_edges_stay_inside_zero_one() -> None:
    lo, hi = wilson(0, 10)
    assert lo == 0
    assert fixed(hi, 3) == "0.278"
    lo, hi = wilson(10, 10)
    assert hi == 1
    assert fixed(lo, 3) == "0.722"


def test_newcombe_matches_the_published_example() -> None:
    # Newcombe (1998), Statistics in Medicine 17:873, table II: 56/70 against 48/80, hybrid score interval
    diff, lo, hi = newcombe_diff(56, 70, 48, 80)
    assert diff == Fraction(1, 5)
    assert fixed(lo, 4) == "0.0524"
    assert fixed(hi, 4) == "0.3339"


def test_newcombe_is_antisymmetric() -> None:
    d1, lo1, hi1 = newcombe_diff(5, 100, 20, 100)
    d2, lo2, hi2 = newcombe_diff(20, 100, 5, 100)
    assert d1 == -d2
    assert fixed(lo1, 6) == fixed(-hi2, 6)
    assert fixed(hi1, 6) == fixed(-lo2, 6)


def test_pooled_z_sign_and_degenerate_case() -> None:
    z = pooled_z(5, 100, 20, 100)
    assert z is not None and z < 0
    assert pooled_z(0, 50, 0, 50) is None


@pytest.mark.parametrize(("k", "n"), [(1, 0), (-1, 5), (6, 5)])
def test_bad_counts_are_refused(k: int, n: int) -> None:
    with pytest.raises(ValueError):
        proportion(k, n)
    with pytest.raises(ValueError):
        wilson(k, n)
