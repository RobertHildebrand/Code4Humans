"""Round two integer forms at one LP vertex using exact arithmetic.

The equality eliminates x1. All coefficient pairs refer to (x2, x3).
See README.md in this directory for the two tight inequalities.
"""

import argparse
import json
from fractions import Fraction as F
from math import floor, gcd, lcm


def tableau(a, b):
    """Return beta and slopes r in a*x2 + b*x3 + r1*s1 + r2*s2 = beta."""
    # Adding the tight equations with their slacks gives 3*x2 = 5 - s1 - s2.
    # Substitution into the first gives 9*x3 = 7 - 2*s1 + s2.
    beta = a * F(5, 3) + b * F(7, 9)
    return beta, (F(3 * a + 2 * b, 9), F(3 * a - b, 9))


def coefficient(r, f):
    """GMI coefficient for an integer slack, given 0 < f < 1."""
    # Subtract the floor, even for negative slopes. For -1/9 we need 8/9.
    t = r - floor(r)
    if t <= f:
        return t / f
    return (1 - t) / (1 - f)


def pull_back(g1, g2):
    """Write g1*s1 + g2*s2 >= 1 as primitive integers (u,v,h) for u*x2+v*x3 <= h."""
    # s1 = 4 - x2 - 3*x3 and s2 = 1 - 2*x2 + 3*x3.
    row = (g1 + 2 * g2, 3 * (g1 - g2), 4 * g1 + g2 - 1)
    scale = lcm(*(v.denominator for v in row))
    integers = tuple(int(scale * v) for v in row)
    # A positive divisor preserves the direction of the inequality.
    divisor = gcd(*integers)
    return tuple(v // divisor for v in integers)


def cut(a, b):
    """Record the derivation for an integer form, or skip an integral row."""
    beta, slopes = tableau(a, b)
    f = beta - floor(beta)
    record = {"form": [a, b], "beta": str(beta), "slopes": list(map(str, slopes))}
    if f == 0:
        return {**record, "weights": None, "cut": None}
    weights = [coefficient(r, f) for r in slopes]
    return {**record, "weights": list(map(str, weights)), "cut": list(pull_back(*weights))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit the two derivations as JSON")
    args = parser.parse_args()
    rows = [cut(1, -1), cut(0, 1)]
    if args.json:
        print(json.dumps(rows, indent=2))
        return
    for row in rows:
        a, b = row["form"]
        u, v, h = row["cut"]
        print(f"Form {a}*x2 {b:+}*x3 at the vertex = {row['beta']}")
        print("  Slopes:", *row["slopes"], "  GMI weights:", *row["weights"])
        print(f"  Cut: {u}*x2 {v:+}*x3 <= {h}")


if __name__ == "__main__":
    main()
