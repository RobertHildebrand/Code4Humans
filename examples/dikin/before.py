"""Original compact form of the integer-slack calculation."""

from math import floor


def coefficient(r, f):
    t=r-floor(r)
    if t<=f: return t/f
    return (1-t)/(1-f)
