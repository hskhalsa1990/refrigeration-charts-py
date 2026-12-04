"""Clean a CSV of measured thermodynamic points before plotting them.

Typical input: columns such as T_C, p_bar, h_kJkg with duplicate rows,
blanks, text numbers and out-of-range values.

    python examples/clean_data.py measurements.csv cleaned.csv
    python examples/clean_data.py measurements.csv cleaned.csv --range p_bar 0.1 50

Steps: strip column names, convert numeric text, drop rows with missing
values in the key columns, drop exact duplicates, and keep only rows inside
any --range given. The cleaned file is written and a short report is printed.

Requires pandas (pip install pandas).
"""
import argparse
import sys
from typing import List, Optional, Sequence, Tuple

import pandas as pd


def clean(df: pd.DataFrame, key_columns: Sequence[str],
          ranges: Sequence[Tuple[str, float, float]] = ()) -> Tuple[pd.DataFrame, dict]:
    """Return a cleaned copy and a report dict of what was removed."""
    report = {"input_rows": len(df)}
    out = df.copy()
    out.columns = [str(c).strip() for c in out.columns]
    for col in out.columns:
        converted = pd.to_numeric(out[col], errors="coerce")
        # keep text columns as they are; convert numeric-looking ones
        if converted.notna().sum() >= out[col].notna().sum() * 0.5 and converted.notna().any():
            out[col] = converted
    missing = [c for c in key_columns if c not in out.columns]
    if missing:
        raise KeyError("missing column(s): " + ", ".join(missing))
    before = len(out)
    out = out.dropna(subset=list(key_columns))
    report["dropped_missing"] = before - len(out)
    before = len(out)
    out = out.drop_duplicates()
    report["dropped_duplicates"] = before - len(out)
    for col, low, high in ranges:
        if col not in out.columns:
            raise KeyError("missing column for range: " + col)
        before = len(out)
        out = out[(out[col] >= low) & (out[col] <= high)]
        report["dropped_range_" + col] = before - len(out)
    report["output_rows"] = len(out)
    return out.reset_index(drop=True), report


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--keys", nargs="+", default=None, help="key columns that must not be empty (default: all)")
    ap.add_argument("--range", nargs=3, action="append", metavar=("COLUMN", "LOW", "HIGH"), default=[])
    args = ap.parse_args(argv)
    df = pd.read_csv(args.input)
    keys = args.keys or list(df.columns)
    ranges = [(c, float(lo), float(hi)) for c, lo, hi in args.range]
    try:
        cleaned, report = clean(df, keys, ranges)
    except KeyError as err:
        print("error:", err, file=sys.stderr)
        return 2
    cleaned.to_csv(args.output, index=False)
    for k, v in report.items():
        print("{0}: {1}".format(k, v))
    return 0


if __name__ == "__main__":
    sys.exit(main())
