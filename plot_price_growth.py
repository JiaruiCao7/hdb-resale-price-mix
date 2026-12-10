"""Plot actual and fixed-mix growth from the town summary CSV."""

import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("results/town_price_mix.csv"))
    parser.add_argument("--output", type=Path, default=Path("figures/hdb_price_growth_by_town.png"))
    args = parser.parse_args()
    with args.input.open(encoding="utf-8-sig", newline="") as source:
        rows = [row for row in csv.DictReader(source) if row["status"] == "Eligible"]
    if not rows:
        parser.error("The input contains no eligible towns.")
    rows.sort(key=lambda row: -float(row["mix_gap_pp"]))
    actual = [float(row["actual_growth_pct"]) for row in rows]
    fixed = [float(row["fixed_mix_growth_pct"]) for row in rows]
    y = range(len(rows))
    fig, ax = plt.subplots(figsize=(9, max(5, 3 + len(rows) / 4)))
    fig.subplots_adjust(left=.24, right=.96, top=.85, bottom=.12)
    ax.hlines(y, fixed, actual, color="#8c9ca7", linewidth=1.7, zorder=2)
    ax.scatter(actual, y, color="#136d75", s=42, label="Actual growth", zorder=4)
    ax.scatter(fixed, y, facecolors="white", edgecolors="#ba5836", s=40,
               linewidth=1.5, label="Growth at the 2024 flat-type mix", zorder=3)
    ax.set_yticks(list(y), [row["town"].title() for row in rows])
    ax.set_ylim(len(rows) - .4, -.6)
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    ax.set_xlabel("Change in average resale price, 2024 to 2025", labelpad=9)
    ax.grid(axis="x", color="#e3e9ec")
    ax.axvline(0, color="#657783", linewidth=1)
    ax.tick_params(axis="both", length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.text(.055, .958, "How the flat-type mix changed reported resale price growth",
             fontsize=16, fontweight="bold", color="#182c36")
    fig.text(.055, .923, f"{len(rows)} HDB towns ranked by the signed gap between actual and fixed-mix growth",
             fontsize=10, color="#465967")
    ax.legend(loc="lower left", bbox_to_anchor=(-.24, 1.012), ncol=2, frameon=False, fontsize=9)
    fig.text(.055, .03, "Source: HDB resale transactions on data.gov.sg. Three-, four- and five-room flats.\n"
             "Each town shown had at least 20 sales in each flat type in both years.", fontsize=8.5)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=170, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
