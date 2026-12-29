"""One coefficient of a Gomory mixed-integer cut for an integer slack."""

from math import floor


def coefficient(r, f):
    """Use the tableau slope r and fractional right side f, where 0 < f < 1."""
    # Truncating toward zero would give the wrong branch for r = -1/9.
    t = r - floor(r)
    if t <= f:
        return t / f
    return (1 - t) / (1 - f)
