"""Check the two emitted cuts without importing the generator or solving an LP."""

import json
import sys
from fractions import Fraction as F


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integer_points():
    """Exhaust all 28 nonnegative triples summing to six."""
    for y in range(7):
        for z in range(7 - y):
            if y + 3 * z <= 4 and 2 * y - 3 * z <= 1:
                yield (6 - y - z, y, z)


def certify(row, proof):
    """Prove the best post-cut LP bound by matching upper and lower witnesses.

    Combine the proposed cut with one original inequality using nonnegative
    multipliers. A feasible point attaining that upper bound proves equality.
    """
    form, other, multipliers, point, bound = proof
    require(isinstance(row, dict) and row.get("form") == form, "wrong form or ordering")
    cut = row.get("cut")
    require(isinstance(cut, list) and len(cut) == 3 and all(type(v) is int for v in cut),
            "expected three integer entries in the cut")
    u, v, rhs = cut
    for x, y, z in integer_points():
        require(u*y + v*z <= rhs, f"cut removes the integer point {(x, y, z)}")
    alpha, gamma = multipliers
    require(min(alpha, gamma) >= 0, "negative multiplier")
    combined = [alpha*c + gamma*d for c, d in zip(cut, other)]
    require(combined == [5, -3, bound], f"upper bound certificate failed for {cut}")
    x, y, z = point
    require(min(point) >= 0 and x + y + z == 6, "point outside the simplex")
    require(y + 3*z <= 4 and 2*y - 3*z <= 1 and u*y + v*z <= rhs, "infeasible point")
    require(5*y - 3*z == bound, "point does not attain the claimed bound")
    return bound


def verify(rows):
    # The original LP upper bound is the first inequality plus twice the second.
    # The point (32/9, 5/3, 7/9) attains it.
    require(isinstance(rows, list) and len(rows) == 2, "expected both cuts")
    proofs = [
        ([1, -1], [1, 3, 4], (F(9, 2), F(1, 2)), (4, 1, 1), F(2)),
        ([0, 1], [0, -1, 0], (F(5, 2), F(1, 2)), (F(11, 2), F(1, 2), 0), F(5, 2)),
    ]
    return [certify(row, proof) for row, proof in zip(rows, proofs)]


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate key")
    return obj


if __name__ == "__main__":
    try:
        bounds = verify(json.load(sys.stdin, object_pairs_hook=unique))
    except (ValueError, TypeError) as error:
        sys.exit(f"FAIL: {error}")
    for bound in bounds:
        print(f"PASS  bound {bound}, fraction closed {(6 - bound) / 4}")
