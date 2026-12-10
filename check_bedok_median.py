"""Audit the Q4 2025 Bedok four-room median in an HDB transaction CSV."""

import argparse
import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import median

MONTHS = ("2025-10", "2025-11", "2025-12")
PUBLISHED_MEDIAN = Decimal("580000")


def report(label, prices):
    ordered = sorted(prices)
    n = len(ordered)
    if not n:
        print(f"{label}: 0 sales")
        return
    lower, upper = (n - 1) // 2, n // 2
    value = median(ordered)
    print(f"{label}: {n} sales")
    print(f"  Middle ranks (1-based): {lower + 1} and {upper + 1}")
    print(f"  Middle prices: S${ordered[lower]:,.2f} and S${ordered[upper]:,.2f}")
    print(f"  Median: S${value:,.2f}. Difference from HDB: S${value - PUBLISHED_MEDIAN:+,.2f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    path = parser.parse_args().csv_path
    prices, retained = [], []
    models, months = Counter(), Counter()
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        required = {"month", "town", "flat_type", "flat_model", "resale_price"}
        missing = required.difference(reader.fieldnames or [])
        if missing:
            parser.error(f"Missing columns: {', '.join(sorted(missing))}")
        for row in reader:
            month = row["month"].strip()
            kind = " ".join(row["flat_type"].upper().replace("-", " ").split())
            if month not in MONTHS or row["town"].strip().upper() != "BEDOK" or kind != "4 ROOM":
                continue
            model = row["flat_model"].strip()
            price = Decimal(row["resale_price"].strip())
            if not price.is_finite() or price <= 0:
                parser.error(f"Invalid resale price on CSV line {reader.line_num}")
            prices.append(price)
            models[model] += 1
            months[month] += 1
            if not any(word in model.casefold() for word in ("terrace", "converted")):
                retained.append(price)
    for month in MONTHS:
        print(f"{month}: {months[month]} sales")
    for model, count in sorted(models.items()):
        print(f"{model}: {count}")
    report("All matching registrations", prices)
    report("After excluding explicit terrace or converted labels", retained)


if __name__ == "__main__":
    main()
