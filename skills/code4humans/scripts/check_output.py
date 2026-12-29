"""Compare two JSON results. Preserve types and use explicit tolerances for decimals."""

import argparse
import json
import sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def reject(token):
    raise ValueError(f"non-finite number {token}")


def load(text):
    return json.loads(text, parse_constant=reject, object_pairs_hook=unique_keys,
                      parse_float=Decimal)


def tolerance(value):
    try:
        number = Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise argparse.ArgumentTypeError("use a finite number") from exc
    if number < 0:
        raise argparse.ArgumentTypeError("tolerances must be nonnegative")
    return number


def compare(expected, actual, *, absolute=0, relative=0, path="$"):
    """Raise at the first difference. Only decimal pairs allow rounding errors."""
    if type(actual) is not type(expected):
        raise ValueError(f"{path}: expected {type(expected).__name__}, got {type(actual).__name__}")
    if isinstance(expected, dict):
        if expected.keys() != actual.keys():
            raise ValueError(f"{path}: differing keys {sorted(expected.keys() ^ actual.keys())}")
        for key in expected:
            compare(expected[key], actual[key], absolute=absolute, relative=relative,
                    path=f"{path}[{key!r}]")
        return
    if isinstance(expected, list):
        if len(expected) != len(actual):
            raise ValueError(f"{path}: expected {len(expected)} items, got {len(actual)}")
        for i, item in enumerate(expected):
            compare(item, actual[i], absolute=absolute, relative=relative, path=f"{path}[{i}]")
        return
    if expected == actual:
        return
    if isinstance(expected, Decimal) and (absolute or relative):
        # Exact rational arithmetic avoids binary floating point at the threshold.
        x, y = Fraction(expected), Fraction(actual)
        if abs(x - y) <= max(absolute, relative * max(abs(x), abs(y))):
            return
    raise ValueError(f"{path}: expected {expected!r}, got {actual!r}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expected", type=Path)
    parser.add_argument("actual", help="path to a result or - for standard input")
    parser.add_argument("--atol", type=tolerance, default=0)
    parser.add_argument("--rtol", type=tolerance, default=0)
    args = parser.parse_args()
    try:
        actual = sys.stdin.read() if args.actual == "-" else Path(args.actual).read_text("utf8")
        compare(load(args.expected.read_text("utf8")), load(actual),
                absolute=args.atol, relative=args.rtol)
    except (ValueError, OSError, ArithmeticError, RecursionError) as error:
        sys.exit(f"FAIL: {error}")
    print(f"PASS  JSON values and types (atol={args.atol}, rtol={args.rtol})")


if __name__ == "__main__":
    main()
