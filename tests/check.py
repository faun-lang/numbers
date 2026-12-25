"""Checks the library against Python's decimal, fractions and float, on random
numbers of many sizes.

    tests/check.py EVALUATE

`EVALUATE` is tests/evaluate.fn, built.
"""

import decimal
import math
import random
import struct
import subprocess
import sys
from decimal import Decimal
from fractions import Fraction

ROUNDINGS = {
    "Floor": decimal.ROUND_FLOOR,
    "Ceil": decimal.ROUND_CEILING,
    "TowardZero": decimal.ROUND_DOWN,
    "AwayFromZero": decimal.ROUND_UP,
    "HalfEven": decimal.ROUND_HALF_EVEN,
    "HalfAwayFromZero": decimal.ROUND_HALF_UP,
}
ORDERS = {-1: "Lt", 0: "Eq", 1: "Gt"}
decimal.getcontext().prec = 5000
chance = random.Random(1)


def written(value):
    text = f"{value:f}"
    text = text.rstrip("0").rstrip(".") if "." in text else text
    return "0" if text == "-0" else text


def rounded(value, places, rounding):
    """The fraction to a number of places, rounded in integers alone."""
    scaled = abs(value) * 10**places
    whole, left = divmod(scaled.numerator, scaled.denominator)
    # Three quarters, a half and a quarter round as anything beside them does.
    twice = (left * 2 > scaled.denominator) - (left * 2 < scaled.denominator)
    tail = "0" if left == 0 else {-1: "25", 0: "5", 1: "75"}[twice]
    near = Decimal(f"{'-' if value < 0 else ''}{whole}.{tail}")
    units = near.quantize(Decimal(1), rounding=ROUNDINGS[rounding])
    return units.scaleb(-places)


def rooted(value, places, rounding):
    scaled = value * 100 ** (places + 1)
    floor = math.isqrt(scaled.numerator // scaled.denominator)
    exact = Fraction(floor) ** 2 == scaled
    near = Fraction(floor * 10 + (0 if exact else 1), 10 ** (places + 2))
    return rounded(near, places, rounding)


def a_decimal():
    size = chance.choice([1, 2, 5, 18, 19, 20, 40, 150])
    digits = chance.choice([chance.randrange(10**size), 10 ** chance.randrange(size), 5 * 10 ** (size - 1)])
    places = chance.choice([0, 1, 2, chance.randrange(size + 1), size + 3])
    text = f"{chance.choice(['', '', '-', '+'])}{digits}e-{places}"
    return text if chance.random() < 0.3 else f"{Decimal(text):f}"


def a_fraction():
    size = chance.choice([1, 2, 5, 18, 20, 60])
    top = chance.randrange(-(10**size), 10**size)
    return f"{top}/{chance.randrange(1, 10 ** chance.choice([1, size]) + 1)}"


def float_bits(value):
    value = float(value) + 0.0
    return struct.unpack("<Q", struct.pack("<d", value))[0]


def euclidean(a, b):
    return a if b == 0 else a - abs(b) * math.floor(Fraction(a) / Fraction(abs(b)))


DECIMALS = {
    "add": lambda a, b, places, rounding: written(a + b),
    "sub": lambda a, b, places, rounding: written(a - b),
    "mul": lambda a, b, places, rounding: written(a * b),
    "mod": lambda a, b, places, rounding: written(euclidean(a, b)),
    "divide": lambda a, b, places, rounding: written(rounded(Fraction(a) / Fraction(b) if b else Fraction(0), places, rounding)),
    "sqrt": lambda a, b, places, rounding: "failed" if a < 0 else written(rooted(Fraction(a), places, rounding)),
    "round": lambda a, b, places, rounding: written(rounded(Fraction(a), places, rounding)),
    "fixed": lambda a, b, places, rounding: f"{rounded(Fraction(a), places, 'HalfEven') + 0:.{places}f}",
    "compare": lambda a, b, places, rounding: ORDERS[int(a.compare(b))],
    "float": lambda a, b, places, rounding: str(float_bits(a)),
    "pow": lambda a, b, places, rounding: written(a**places if places else Decimal(1)),
}
FRACTIONS = {
    "f_add": lambda a, b, places, rounding: str(a + b),
    "f_sub": lambda a, b, places, rounding: str(a - b),
    "f_mul": lambda a, b, places, rounding: str(a * b),
    "f_div": lambda a, b, places, rounding: str(a / b if b else Fraction(0)),
    "f_compare": lambda a, b, places, rounding: ORDERS[(a > b) - (a < b)],
    "f_round": lambda a, b, places, rounding: written(rounded(a, places, rounding)),
    "f_limit": lambda a, b, places, rounding: str(a.limit_denominator(max(places, 1))),
}

lines, expected = [], []
for operations, number, read in [(DECIMALS, a_decimal, Decimal), (FRACTIONS, a_fraction, Fraction)]:
    for name, operation in operations.items():
        for _ in range(3000):
            a, b = number(), number()
            places = chance.choice([0, 1, 2, 7, 19, 30])
            rounding = chance.choice(list(ROUNDINGS))
            lines.append(f"{name} {a} {b} {places} {rounding}")
            expected.append(operation(read(a), read(b), places, rounding))

done = subprocess.run([sys.argv[1]], input="\n".join(lines).encode(), capture_output=True, check=True)
printed = done.stdout.decode().splitlines()
assert len(printed) == len(lines), f"{len(printed)} results for {len(lines)} lines"
wrong = [case for case in zip(lines, printed, expected) if case[1] != case[2]]
for line, got, want in wrong[:10]:
    print(f"{line}\n  printed  {got}\n  expected {want}")
sys.exit(f"{len(wrong)} of {len(lines)} differ" if wrong else print(f"{len(lines)} results agree"))
