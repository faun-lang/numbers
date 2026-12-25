# numbers

Exact decimals and fractions of any size for
[Faun](https://github.com/faun-lang/faun).

The [documentation](https://faun-lang.github.io/numbers/) lists the API, with
examples. [`examples/invoice.fn`](examples/invoice.fn) adds tax to a bill and
splits it without losing a cent, [`examples/pi.fn`](examples/pi.fn) computes pi
to any number of places, and [`examples/egyptian.fn`](examples/egyptian.fn)
takes a fraction apart.

## Which to use

- **`Nat` and `Int`,** Faun's own, for whole numbers. They already have any
  size, so this library adds nothing to them.
- **`Decimal`** for what people write in decimals: money, rates, measurements.
- **`Fraction`** where dividing must be exact too, such as in ratios and
  probabilities. Long sums of fractions can grow very long.
- **`F64`,** Faun's own, where a tiny error is fine and speed matters.

## Decisions

`+`, `-` and `*` are exact. When you divide a `Decimal`, take a square root or
call `round`, you pass the number of decimal places and how to round. These have
no default, and no setting elsewhere in the program can change a result.

`Decimal` has no `/`. A third has no last digit, and an operator has no way to
say where to stop. `Fraction` does have `/`.

1.50 and 1.5 are equal, have the same hash and are both written `1.5`. To show a
fixed number of places, use `to_fixed`. It rounds ties to even, so call `round`
first to round another way.

You give precision in decimal places instead of significant digits, because that
is how prices and tolerances are given.

Dividing by zero gives zero, as it does for every integer in Faun. Check the
divisor first if a zero would be a mistake.

There is no infinity or NaN. Converting an `F64` that is one of them returns
`Error(NotFinite)`.

When parsing, an exponent past 9999 in either direction returns `Error(TooBig)`.
Without a limit, a few bytes such as `1e999999999` would fill the memory.

Logarithms and trigonometry aren't included. For most uses, `F64` is the right
type for them.

Leaving out trailing zeros follows JavaScript's
[proposed Decimal](https://github.com/tc39/proposal-decimal), and asking for the
rounding at each division follows Gleam's
[bigdecimal](https://bigdecimal.hexdocs.pm/). `limit_denominator` is
[Python's](https://docs.python.org/3/library/fractions.html).

## Beside Rust's crates

The time this library takes as a multiple of the time
[bigdecimal](https://docs.rs/bigdecimal) and, for fractions,
[num-rational](https://docs.rs/num-rational) take, so below 1 is faster. The
[benchmarks](https://github.com/faun-lang/benchmarks) repository has the
programs, in `libraries/numbers`. Rust is built with link-time optimization.

| Case                                        | Faun / Rust |
| ------------------------------------------- | ----------- |
| Divide amounts by exchange rates            | 0.02x       |
| Add up 1/1 to 1/1000 as fractions           | 0.05x       |
| Read, multiply and round prices             | 0.27x       |
| Pi to 1,000 places                          | 1.6x        |
| Pi to 10,000 places                         | 3.7x        |
| Read, add and write numbers of 1,000 digits | 22x         |

Numbers of everyday size fit a machine word, and Faun keeps them there.
bigdecimal computes a hundred digits of every quotient, which is most of the
first row, and num-rational reduces much larger numbers for each sum. Rust is
ahead on long numbers, which Faun reads and writes one digit at a time.

## How to add to your project

Each [release](https://github.com/faun-lang/numbers/releases)'s notes give
the line to add to your package's `uses`.

## Releasing

Push a version tag. The release workflow tests the library, bundles it,
publishes the bundle on the tag's release, and publishes the documentation
to GitHub Pages. A breaking change raises the minor version, and anything
else the patch version.

## License

[Zero-Clause BSD](LICENSE), as Faun is.
