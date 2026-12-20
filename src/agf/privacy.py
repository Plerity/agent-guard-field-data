"""Can a suppressed command count be recovered from what is published?

The publication floor hides every weekly cell with fewer than 10 commands. Published totals can still give such a
cell away: when a week's `all` row and every other family row are published, the one missing family is the
difference. The same holds for the period pools, which are sums of weekly cells. This module builds every published
sum as a linear equation over the hidden counts and asks two questions of it:

* **Linear:** is any hidden count fixed exactly by the equations (its unit vector lies in their row space)? That
  covers every chain of subtractions, not only the single one.
* **Bounds:** with every hidden count at least 1, does interval propagation over the equations pin any of them to one
  value (for example two hidden cells whose published sum is 2)?

`agf check` runs both on the published files, and the extractor that wrote them used the same functions to hide
further cells until neither question finds anything ("complementary suppression"). The guarantee is about command
counts. It does not cover failure counts: a published total of zero failures says every hidden cell it contains had
none.
"""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from .analysis import calendar
from .data import FAMILY_HEADER, POOLS_HEADER, SUPPRESSED, Config, DataError, _rows

Cell = tuple[str, str, str]  # (scope, week, family)
PoolKey = tuple[str, str, str, str]  # (scope, family, first week, last week)
Equation = tuple[int, dict[tuple[str, tuple], int]]  # (constant, {("c", cell) or ("p", pool): coefficient}); sum = constant

INF = 10**12
MAX_PASSES = 1000


def build_equations(
    cells: dict[Cell, int],
    pools: dict[PoolKey, int],
    totals: dict[tuple[str, str], int],
    hidden_cells: set[Cell],
    hidden_pools: set[PoolKey],
) -> list[Equation]:
    """Every published sum, as an equation over the hidden counts.

    `cells` maps every weekly family cell that exists (not `all`) to its count; the count of a hidden one is never
    used. `totals` maps (scope, week) to a published `all` count. `pools` maps each pool to its count.
    """
    eqs: list[Equation] = []
    groups: dict[tuple[str, str], list[Cell]] = {}
    for cell in cells:
        groups.setdefault((cell[0], cell[1]), []).append(cell)
    for group, members in groups.items():
        if group not in totals:
            continue
        hidden = [c for c in members if c in hidden_cells]
        if hidden:
            rest = sum(cells[c] for c in members if c not in hidden_cells)
            eqs.append((totals[group] - rest, {("c", c): 1 for c in hidden}))
    for pool_key, pool_n in pools.items():
        scope, family, first, last = pool_key
        weeks = calendar(first, last)
        members = [(scope, w, family) for w in weeks if (scope, w, family) in cells]
        hidden = [c for c in members if c in hidden_cells]
        pool_hidden = pool_key in hidden_pools
        if not hidden and not pool_hidden:
            continue
        rest = sum(cells[c] for c in members if c not in hidden_cells)
        terms: dict[tuple[str, tuple], int] = {("c", c): 1 for c in hidden}
        if pool_hidden:
            terms[("p", pool_key)] = -1
            eqs.append((-rest, terms))
        else:
            eqs.append((pool_n - rest, terms))
    return eqs


def linear_exposed(equations: list[Equation]) -> set[tuple[str, tuple]]:
    """Hidden variables whose value the equations fix exactly (unit vector in the row space), ignoring bounds."""
    variables = sorted({v for _, terms in equations for v in terms}, key=repr)
    matrix = [[Fraction(terms.get(v, 0)) for v in variables] for _, terms in equations]
    rank = 0
    for col in range(len(variables)):
        pivot = next((i for i in range(rank, len(matrix)) if matrix[i][col] != 0), None)
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        scale = matrix[rank][col]
        matrix[rank] = [x / scale for x in matrix[rank]]
        for i in range(len(matrix)):
            if i != rank and matrix[i][col] != 0:
                factor = matrix[i][col]
                matrix[i] = [a - factor * b for a, b in zip(matrix[i], matrix[rank], strict=True)]
        rank += 1
    out = set()
    for row in matrix[:rank]:
        nonzero = [j for j, x in enumerate(row) if x != 0]
        if len(nonzero) == 1:
            out.add(variables[nonzero[0]])
    return out


def bounds_exposed(equations: list[Equation]) -> set[tuple[str, tuple]]:
    """Hidden variables pinned to one value by interval propagation, each hidden count being at least 1."""
    variables = {v for _, terms in equations for v in terms}
    lo = {v: 1 for v in variables}
    hi = {v: INF for v in variables}
    changed = True
    passes = 0
    while changed:
        changed = False
        passes += 1
        if passes > MAX_PASSES:
            raise DataError("published sums contradict each other (the bounds never settled)")
        for const, terms in equations:
            for var, coef in terms.items():
                smin = smax = 0
                for other, oc in terms.items():
                    if other == var:
                        continue
                    a, b = (oc * lo[other], oc * hi[other]) if oc > 0 else (oc * hi[other], oc * lo[other])
                    smin += a
                    smax += b
                rhs_lo, rhs_hi = const - smax, const - smin
                new_lo, new_hi = (rhs_lo, rhs_hi) if coef == 1 else (-rhs_hi, -rhs_lo)
                if new_lo > lo[var]:
                    lo[var] = new_lo
                    changed = True
                if new_hi < hi[var]:
                    hi[var] = new_hi
                    changed = True
                if lo[var] > hi[var]:  # no count can satisfy the published sums
                    raise DataError("published sums contradict each other")
    return {v for v in variables if lo[v] >= hi[v]}


def exposed(equations: list[Equation]) -> set[tuple[str, tuple]]:
    return linear_exposed(equations) | bounds_exposed(equations)


def published_structure(root: Path, cfg: Config) -> tuple[dict[Cell, int], dict[PoolKey, int], dict[tuple[str, str], int], set[Cell], set[PoolKey]]:
    """The hidden cells, pools and published totals as the data files show them."""
    cells: dict[Cell, int] = {}
    hidden_cells: set[Cell] = set()
    totals: dict[tuple[str, str], int] = {}
    path = root / "data" / "weekly_family.csv"
    for _line, row in _rows(path, FAMILY_HEADER):
        week, scope, family, commands = row[0], row[1], row[2], row[3]
        if family == "all":
            if commands != SUPPRESSED:
                totals[(scope, week)] = int(commands)
            continue
        cell = (scope, week, family)
        if commands == SUPPRESSED:
            hidden_cells.add(cell)
            cells[cell] = 0  # the value of a hidden cell is never read
        else:
            cells[cell] = int(commands)
    pools: dict[PoolKey, int] = {}
    hidden_pools: set[PoolKey] = set()
    for _line, row in _rows(root / "data" / "period_pools.csv", POOLS_HEADER):
        key = (row[2], row[3], row[0], row[1])
        if row[4] == SUPPRESSED:
            hidden_pools.add(key)
            pools[key] = 0
        else:
            pools[key] = int(row[4])
    return cells, pools, totals, hidden_cells, hidden_pools


def recoverable(root: Path, cfg: Config) -> list[str]:
    """One line per hidden count that the published files fix exactly. Empty when none does."""
    equations = build_equations(*published_structure(root, cfg))
    out = []
    for kind, found in (("linear", linear_exposed(equations)), ("bounds", bounds_exposed(equations))):
        for tag, key in sorted(found, key=repr):
            out.append(f"{kind}: a suppressed {'weekly cell' if tag == 'c' else 'pool'} is fixed by the published sums: {key}")
    return out
