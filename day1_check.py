"""Check the source snapshot and summarise Bedok resale transactions."""

import argparse
import csv
import hashlib
import math
import sqlite3
from collections import defaultdict
from pathlib import Path
from statistics import median

EXPECTED_HASH = "12A3AD2CD605932CD97D83F74D686FEC25F4430E5DE0DB3E1247C4665D5BC017"
ANALYSIS_MONTHS = {
    f"{year}-{month:02d}" for year in (2024, 2025) for month in range(1, 13)
}
REFERENCE_MEDIANS = {"BEDOK": 580_000, "TAMPINES": 655_000}
QUARTER_MONTHS = {"2025-10", "2025-11", "2025-12"}

BEDOK_SUMMARY = """
WITH by_type AS (
    SELECT substr(month, 1, 4) AS year, flat_type,
           count(*) AS sales, avg(price) AS mean_price
    FROM transactions
    WHERE town = 'BEDOK' AND flat_type IN ('3 ROOM', '4 ROOM', '5 ROOM')
    GROUP BY year, flat_type
)
SELECT year, flat_type, sales, mean_price,
       100.0 * sales / sum(sales) OVER (PARTITION BY year) AS share_pct
FROM by_type
ORDER BY year, flat_type
"""


def load_transactions(path, db):
    """Keep valid prices for the two analysis years and count skipped rows."""
    skipped = 0
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        required = {"month", "town", "flat_type", "resale_price"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing CSV columns: {', '.join(sorted(missing))}")

        records = []
        for row in reader:
            month = (row["month"] or "").strip()
            if month not in ANALYSIS_MONTHS:
                continue
            town = (row["town"] or "").strip().upper()
            flat_type = " ".join((row["flat_type"] or "").upper().replace("-", " ").split())
            try:
                price = float(row["resale_price"])
            except (TypeError, ValueError):
                skipped += 1
                continue
            if not town or not flat_type or not math.isfinite(price) or price <= 0:
                skipped += 1
                continue
            records.append((month, town, flat_type, price))

    db.execute("CREATE TABLE transactions (month TEXT, town TEXT, flat_type TEXT, price REAL)")
    db.executemany("INSERT INTO transactions VALUES (?, ?, ?, ?)", records)
    return len(records), skipped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path, help="Path to the original HDB CSV")
    path = parser.parse_args().csv_path

    try:
        checksum = hashlib.sha256(path.read_bytes()).hexdigest().upper()
        with sqlite3.connect(":memory:") as db:
            count, skipped = load_transactions(path, db)
            observed_months = {month for (month,) in db.execute("SELECT DISTINCT month FROM transactions")}
            quarter_prices = defaultdict(list)
            for month, town, price in db.execute(
                "SELECT month, town, price FROM transactions WHERE flat_type = '4 ROOM'"
            ):
                if month in QUARTER_MONTHS and town in REFERENCE_MEDIANS:
                    quarter_prices[town].append(price)
            summary = db.execute(BEDOK_SUMMARY).fetchall()
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"{error}\n")

    print(f"SHA-256: {checksum}")
    print("Snapshot matches the README." if checksum == EXPECTED_HASH else "Snapshot differs from the README.")
    print(f"Valid transactions in 2024 and 2025: {count:,}")
    print(f"Skipped rows in the same period: {skipped:,}")
    print(f"Months covered: {len(observed_months)}/24")
    if missing_months := ANALYSIS_MONTHS - observed_months:
        print("Missing months:", ", ".join(sorted(missing_months)))

    print("\nFour-room resale medians for Q4 2025")
    for town, official in REFERENCE_MEDIANS.items():
        prices = quarter_prices[town]
        if prices:
            observed = median(prices)
            print(
                f"{town.title():9} {len(prices):>4} sales  "
                f"CSV S${observed:,.2f}  HDB S${official:,.0f}  "
                f"difference S${observed - official:+,.2f}"
            )
        else:
            print(f"{town.title()}: No matching sales.")

    print("\nBedok sales by year and flat type")
    print(f"{'Year':<6}{'Flat type':<12}{'Sales':>8}{'Mean (SGD)':>15}{'Share':>10}")
    for year, flat_type, sales, mean_price, share in summary:
        print(f"{year:<6}{flat_type:<12}{sales:>8,}{mean_price:>15,.2f}{share:>9.2f}%")
    if len(summary) != 6:
        print(f"Found {len(summary)} of the six expected year and flat type groups.")


if __name__ == "__main__":
    main()
