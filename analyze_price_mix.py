"""Compare actual and fixed-mix HDB resale prices by town."""

import argparse
import csv
import hashlib
import sqlite3
from contextlib import closing
from pathlib import Path

from day1_check import EXPECTED_HASH, load_transactions

TOWN_SUMMARY = """
WITH all_sales AS (
    SELECT town, substr(month, 1, 4) AS year, count(*) AS sales
    FROM transactions
    GROUP BY town, year
),
by_type AS (
    SELECT town, substr(month, 1, 4) AS year, flat_type,
           count(*) AS sales, avg(price) AS mean_price
    FROM transactions
    WHERE flat_type IN ('3 ROOM', '4 ROOM', '5 ROOM')
    GROUP BY town, year, flat_type
),
by_year AS (
    SELECT town, year, count(*) AS types, min(sales) AS smallest_group,
           sum(sales) AS sales, sum(mean_price * sales) / sum(sales) AS mean_price
    FROM by_type
    GROUP BY town, year
),
fixed_mix AS (
    SELECT base.town, sum(base.sales * current.mean_price) / sum(base.sales) AS mean_price
    FROM by_type AS base
    JOIN by_type AS current USING (town, flat_type)
    WHERE base.year = '2024' AND current.year = '2025'
    GROUP BY base.town
    HAVING count(*) = 3
),
comparison AS (
    SELECT towns.town,
           coalesce(base.sales, 0) AS sales_2024,
           coalesce(current.sales, 0) AS sales_2025,
           100.0 * coalesce(base.sales, 0) / all_base.sales AS coverage_2024_pct,
           100.0 * coalesce(current.sales, 0) / all_current.sales AS coverage_2025_pct,
           base.mean_price AS actual_2024_sgd,
           current.mean_price AS actual_2025_sgd,
           fixed_mix.mean_price AS fixed_mix_2025_sgd,
           CASE
               WHEN fixed_mix.mean_price IS NULL THEN 'Missing flat type'
               WHEN min(base.smallest_group, current.smallest_group) < 20 THEN 'Low sales count'
               ELSE 'Eligible'
           END AS status
    FROM (SELECT DISTINCT town FROM all_sales) AS towns
    LEFT JOIN by_year AS base ON base.town = towns.town AND base.year = '2024'
    LEFT JOIN by_year AS current ON current.town = towns.town AND current.year = '2025'
    LEFT JOIN all_sales AS all_base ON all_base.town = towns.town AND all_base.year = '2024'
    LEFT JOIN all_sales AS all_current ON all_current.town = towns.town AND all_current.year = '2025'
    LEFT JOIN fixed_mix ON fixed_mix.town = towns.town
)
SELECT *,
       actual_2025_sgd - actual_2024_sgd AS actual_change_sgd,
       fixed_mix_2025_sgd - actual_2024_sgd AS within_type_change_sgd,
       actual_2025_sgd - fixed_mix_2025_sgd AS mix_contribution_sgd,
       100.0 * (actual_2025_sgd / actual_2024_sgd - 1) AS actual_growth_pct,
       100.0 * (fixed_mix_2025_sgd / actual_2024_sgd - 1) AS fixed_mix_growth_pct,
       100.0 * (actual_2025_sgd - fixed_mix_2025_sgd) / actual_2024_sgd AS mix_gap_pp
FROM comparison
ORDER BY CASE WHEN status = 'Eligible' THEN 0 ELSE 1 END, abs(mix_gap_pp) DESC, town
"""

TYPE_SUMMARY = """
WITH groups AS (
    SELECT town, substr(month, 1, 4) AS year, flat_type,
           count(*) AS sales, avg(price) AS mean_price_sgd
    FROM transactions
    WHERE flat_type IN ('3 ROOM', '4 ROOM', '5 ROOM')
    GROUP BY town, year, flat_type
)
SELECT *,
       100.0 * sales / sum(sales) OVER (PARTITION BY town, year) AS share_pct
FROM groups
ORDER BY town, year, flat_type
"""


def export(path, rows, headings):
    with path.open("w", encoding="utf-8-sig", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(headings)
        for row in rows:
            writer.writerow([round(value, 6) if isinstance(value, float) else value for value in row])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path, help="Path to the original HDB CSV")
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    args = parser.parse_args()

    try:
        checksum = hashlib.sha256(args.csv_path.read_bytes()).hexdigest().upper()
        print(f"SHA-256: {checksum}")
        print("Snapshot matches the README." if checksum == EXPECTED_HASH else "Snapshot differs from the README.")
        with closing(sqlite3.connect(":memory:")) as db:
            db.row_factory = sqlite3.Row
            count, skipped = load_transactions(args.csv_path, db)
            if count == 0:
                raise ValueError("The CSV contains no valid transactions for 2024 or 2025.")
            town_query = db.execute(TOWN_SUMMARY)
            towns = town_query.fetchall()
            type_query = db.execute(TYPE_SUMMARY)

            args.output_dir.mkdir(parents=True, exist_ok=True)
            export(args.output_dir / "town_price_mix.csv", towns, [column[0] for column in town_query.description])
            export(args.output_dir / "town_flat_type_sales.csv", type_query, [column[0] for column in type_query.description])
    except (OSError, ValueError, csv.Error, sqlite3.Error) as error:
        parser.exit(1, f"{error}\n")

    print(f"Valid transactions: {count:,}. Skipped rows: {skipped:,}.")
    eligible = [row for row in towns if row["status"] == "Eligible"]
    print(f"Towns eligible for ranking: {len(eligible)} of {len(towns)}.")
    bedok = next((row for row in towns if row["town"] == "BEDOK"), None)
    if bedok is not None and bedok["fixed_mix_2025_sgd"] is not None:
        print(
            f"Bedok: actual {bedok['actual_growth_pct']:+.2f}%, "
            f"fixed mix {bedok['fixed_mix_growth_pct']:+.2f}%, "
            f"mix contribution S${bedok['mix_contribution_sgd']:+,.2f}."
        )
    print("Largest differences between actual and fixed-mix growth")
    for row in eligible[:5]:
        print(
            f"{row['town'].title():<18} actual {row['actual_growth_pct']:+.2f}%  "
            f"fixed mix {row['fixed_mix_growth_pct']:+.2f}%  "
            f"mix gap {row['mix_gap_pp']:+.2f} pp"
        )
    print(f"Results written to {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
