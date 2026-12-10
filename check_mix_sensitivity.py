"""Compare two ways of valuing the same change in flat-type shares."""

import argparse
import csv
from collections import defaultdict
from math import isclose
from pathlib import Path

FLAT_TYPES = ("3 ROOM", "4 ROOM", "5 ROOM")


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def compare(town, groups):
    name = town["town"]
    mix = {2024: 0.0, 2025: 0.0}
    within = {2024: 0.0, 2025: 0.0}
    totals = {year: int(town[f"sales_{year}"]) for year in (2024, 2025)}
    for year, total in totals.items():
        if sum(int(groups[year, kind]["sales"]) for kind in FLAT_TYPES) != total:
            raise ValueError(f"{name}: sales counts disagree for {year}")
    for kind in FLAT_TYPES:
        base, current = groups[2024, kind], groups[2025, kind]
        w0 = int(base["sales"]) / totals[2024]
        w1 = int(current["sales"]) / totals[2025]
        p0 = float(base["mean_price_sgd"])
        p1 = float(current["mean_price_sgd"])
        mix[2024] += (w1 - w0) * p0
        mix[2025] += (w1 - w0) * p1
        within[2024] += w0 * (p1 - p0)
        within[2025] += w1 * (p1 - p0)

    observed = float(town["actual_change_sgd"])
    for price_year, weight_year in [(2025, 2024), (2024, 2025)]:
        if not isclose(mix[price_year] + within[weight_year], observed, abs_tol=0.01):
            raise ValueError(f"{name}: components do not reproduce the observed change")
    if not isclose(mix[2025], float(town["mix_contribution_sgd"]), abs_tol=0.01):
        raise ValueError(f"{name}: baseline differs from the town summary")

    result = {"town": name, "observed_change_sgd": observed}
    for year in (2025, 2024):
        result[f"mix_at_{year}_prices_sgd"] = mix[year]
        result[f"mix_at_{year}_prices_pp"] = 100 * mix[year] / float(town["actual_2024_sgd"])
        result[f"within_at_{year}_shares_sgd"] = within[year]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    directory = parser.parse_args().results_dir
    groups = defaultdict(dict)
    for row in read_rows(directory / "town_flat_type_sales.csv"):
        key = (int(row["year"]), row["flat_type"])
        if key in groups[row["town"]]:
            raise ValueError(f"Duplicate group: {row['town']}, {key}")
        groups[row["town"]][key] = row
    eligible = [t for t in read_rows(directory / "town_price_mix.csv") if t["status"] == "Eligible"]
    if not eligible:
        parser.error("No eligible towns in the input.")
    results = [compare(t, groups[t["town"]]) for t in eligible]
    for year in (2025, 2024):
        for unit in ("pp", "sgd"):
            field = f"mix_at_{year}_prices_{unit}"
            ordered = sorted(results, key=lambda r: (-abs(r[field]), r["town"]))
            for rank, row in enumerate(ordered, 1):
                row[f"abs_rank_{year}_{unit}"] = rank
    results.sort(key=lambda r: r["abs_rank_2025_pp"])
    output = directory / "town_mix_sensitivity.csv"
    with output.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=list(results[0]), lineterminator="\n")
        writer.writeheader()
        for row in results:
            writer.writerow({k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()})
    print(f"Checked both decompositions for {len(results)} towns. Results: {output}")


if __name__ == "__main__":
    main()
