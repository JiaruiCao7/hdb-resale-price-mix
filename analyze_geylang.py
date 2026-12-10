"""Compare Geylang four-room prices per square metre in 2024 and 2025."""

import argparse
from math import isclose
from pathlib import Path

import pandas as pd

from day1_check import ANALYSIS_MONTHS

COLUMNS = ["month", "town", "flat_type", "street_name", "remaining_lease",
           "floor_area_sqm", "resale_price"]


def read_sales(path):
    """Accept the HDB CSV or a directory of monthly YYYY-MM.csv.gz files."""
    files = [path / f"{m}.csv.gz" for m in sorted(ANALYSIS_MONTHS)] if path.is_dir() else [path]
    raw = pd.concat(
        [pd.read_csv(f, usecols=COLUMNS, dtype=str, encoding="utf-8-sig") for f in files],
        ignore_index=True,
    )
    month = raw.month.str.strip()
    kind = raw.flat_type.str.upper().str.replace(r"[-\s]+", " ", regex=True).str.strip()
    selected = (month.isin(ANALYSIS_MONTHS) & raw.town.str.strip().str.upper().eq("GEYLANG")
                & kind.eq("4 ROOM"))
    # Two registrations can have identical public fields. Keep each source row.
    sales = raw.loc[selected].copy()
    if set(month[selected]) != ANALYSIS_MONTHS:
        raise ValueError("Expected Geylang four-room sales in all 24 months.")
    sales["year"] = month[selected].str[:4].astype(int)
    for field in ["resale_price", "floor_area_sqm"]:
        values = pd.to_numeric(sales[field], errors="coerce")
        invalid = ~(values.gt(0) & values.lt(float("inf")))
        if invalid.any():
            raise ValueError(f"{invalid.sum()} missing or invalid {field} values in the sample.")
        sales[field] = values

    sales["street"] = sales.street_name.fillna("").str.strip().str.upper()
    if sales.street.eq("").any():
        raise ValueError("Missing street name in the sample.")
    lease = sales.remaining_lease.str.strip().str.extract(
        r"^(\d+) years?(?: (\d+) months?)?$"
    ).astype(float)
    if lease[0].isna().any() or lease[1].gt(11).any():
        raise ValueError("Missing or invalid remaining lease in the sample.")
    sales["lease_months"] = (12 * lease[0] + lease[1].fillna(0)).astype(int)
    # Give each sale one vote, irrespective of floor area.
    sales["sgd_sqm"] = sales.resale_price / sales.floor_area_sqm
    return sales


def annual_summary(sales):
    return sales.groupby("year").agg(
        sales=("sgd_sqm", "size"),
        mean_price_sgd=("resale_price", "mean"),
        median_price_sgd=("resale_price", "median"),
        mean_area_sqm=("floor_area_sqm", "mean"),
        median_area_sqm=("floor_area_sqm", "median"),
        mean_sgd_sqm=("sgd_sqm", "mean"),
        median_sgd_sqm=("sgd_sqm", "median"),
        median_lease_months=("lease_months", "median"),
    )


def check_baseline(annual, path):
    reference = pd.read_csv(path)
    target = reference[(reference.town == "GEYLANG") & (reference.flat_type == "4 ROOM")]
    if sorted(target.year) != [2024, 2025]:
        raise ValueError("Expected one Geylang four-room reference row per year.")
    for row in target.itertuples():
        actual = annual.loc[row.year]
        if actual.sales != row.sales or not isclose(actual.mean_price_sgd, row.mean_price_sgd,
                                                    rel_tol=0, abs_tol=0.01):
            raise ValueError(f"{row.year}: count or mean price differs from {path}.")


def group_table(sales, labels):
    """Keep one-sided groups visible. Only the fixed-mix calculation needs overlap."""
    groups = sales.groupby([labels.rename("group"), "year"]).sgd_sqm
    counts = groups.size().unstack(fill_value=0)
    prices = groups.mean().unstack()
    table = pd.DataFrame(index=counts.index)
    for year in (2024, 2025):
        table[f"sales_{year}"] = counts[year]
        table[f"share_{year}_pct"] = 100 * counts[year] / counts[year].sum()
        table[f"mean_{year}_sgd_sqm"] = prices[year]
    table["growth_pct"] = 100 * (prices[2025] / prices[2024] - 1)
    return table.sort_values(["sales_2024", "sales_2025"], ascending=False)


def compare(groups, minimum=1):
    """Recompute both years' weights on precisely the same set of groups."""
    common = groups[(groups.sales_2024 >= minimum) & (groups.sales_2025 >= minimum)]
    if common.empty:
        raise ValueError(f"No groups with at least {minimum} sales in both years.")
    w0 = common.sales_2024 / common.sales_2024.sum()
    w1 = common.sales_2025 / common.sales_2025.sum()
    p0 = common.mean_2024_sgd_sqm
    p1 = common.mean_2025_sgd_sqm
    base, current, fixed = w0 @ p0, w1 @ p1, w0 @ p1
    within = w0 @ (p1 - p0)
    mix = (w1 - w0) @ p1
    if not isclose(within + mix, current - base, abs_tol=0.01):
        raise ValueError("Street and mix contributions do not reconcile.")
    return dict(min_sales_each_year=minimum, groups=len(common),
                sales_2024=common.sales_2024.sum(), sales_2025=common.sales_2025.sum(),
                mean_2024_sgd_sqm=base, mean_2025_sgd_sqm=current, fixed_2025_sgd_sqm=fixed,
                observed_growth_pct=100 * (current / base - 1),
                fixed_growth_pct=100 * (fixed / base - 1),
                within_sgd_sqm=within, mix_sgd_sqm=mix)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Original HDB CSV or monthly archive directory")
    parser.add_argument("--reference", type=Path, default=Path("results/town_flat_type_sales.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    args = parser.parse_args()
    try:
        sales = read_sales(args.source)
        annual = annual_summary(sales)
        check_baseline(annual, args.reference)
        start = 5 * (sales.lease_months // 60)
        labels = {
            "circuit_vs_rest": sales.street.where(sales.street == "CIRCUIT RD", "OTHER STREETS"),
            "street": sales.street,
            "street_lease": sales.street + " | " + start.astype(str) + "-" + (start + 4).astype(str),
        }
        tables = {name: group_table(sales, group) for name, group in labels.items()}
        comparisons = [dict(grouping=name, **compare(table)) for name, table in tables.items()]
        comparisons.append(dict(grouping="street_lease", **compare(tables["street_lease"], 5)))
        mix = pd.DataFrame(comparisons)
        outputs = {"annual": annual.reset_index(),
                   "groups": pd.concat(tables, names=["grouping", "group"]).reset_index(),
                   "mix": mix}
        args.output_dir.mkdir(parents=True, exist_ok=True)
        for name, data in outputs.items():
            data.to_csv(args.output_dir / f"geylang_4room_{name}.csv",
                        index=False, float_format="%.6f", lineterminator="\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")

    print("Annual counts and mean prices match the flat-type breakdown.")
    print(annual.round(2).to_string())
    print(mix.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
