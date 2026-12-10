"""Plot Geylang's changing sales shares and mean prices from the results CSVs."""

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

INK = "#182c36"
MUTED = "#465967"
TEAL = "#136d75"
RUST = "#b45130"
LIGHT = "#dce9ed"


def draw(directory, output):
    groups = pd.read_csv(directory / "geylang_4room_groups.csv")
    pair = groups[groups.grouping == "circuit_vs_rest"].set_index("group")
    mix = pd.read_csv(directory / "geylang_4room_mix.csv").set_index("grouping")
    all_sales, fixed = mix.loc["circuit_vs_rest"], mix.loc["street"]
    circuit, other = pair.loc["CIRCUIT RD"], pair.loc["OTHER STREETS"]

    fig = plt.figure(figsize=(10, 5.6))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, 100), ylim=(0, 56))
    ax.axis("off")

    def label(x, y, text, size=11, color=INK, weight="normal", align="left"):
        ax.text(x, y, text, fontsize=size, color=color, fontweight=weight, ha=align, va="center")

    label(4, 52.2, "Four-room resale prices in Geylang", 19, weight="bold")
    label(4, 48.3, "Circuit Road had higher prices per m² than the rest of Geylang. Its share of sales fell in 2025.",
          11.5, MUTED)
    label(4, 43.6, "Share of transactions", 12, weight="bold")
    for year, y in [(2024, 39.8), (2025, 35.3)]:
        label(4, y, str(year), weight="bold")
        left = 12
        for row, name, fill, text_color in [(circuit, "Circuit Rd", TEAL, "white"),
                                            (other, "Other streets", LIGHT, INK)]:
            share = row[f"share_{year}_pct"]
            width = 84 * share / 100
            ax.barh(y, width, height=3.7, left=left, color=fill)
            label(left + width / 2, y, f"{name}  {share:.1f}%", 10.5, text_color, "bold", "center")
            left += width

    label(4, 29.6, "Mean price per m²", 12, weight="bold")
    for x, title in [(39, "2024"), (55, "2025"), (94, "Change")]:
        label(x, 29.6, title, 10.5, MUTED, "bold", "right")
    ax.hlines([27.6, 17.9], 4, 96, colors=LIGHT, linewidth=1)
    rows = [("Circuit Road", circuit, circuit.growth_pct),
            (f"Other {int(fixed.groups) - 1} streets", other, other.growth_pct),
            ("All Geylang", all_sales, all_sales.observed_growth_pct)]
    scale = 15 / max(abs(change) for _, _, change in rows)
    ax.vlines(68, 12.5, 27.6, color="#97aab1", linewidth=1)
    for y, (name, row, change) in zip([25, 20.6, 14.9], rows):
        weight = "bold" if name == "All Geylang" else "normal"
        label(4, y, name, 11.5, weight=weight)
        for year, x in [(2024, 39), (2025, 55)]:
            label(x, y, f"S${row[f'mean_{year}_sgd_sqm']:,.0f}", 11.5, INK, weight, "right")
        color = TEAL if change >= 0 else RUST
        ax.barh(y, scale * change, left=68, color=color, height=1.9)
        label(94, y, f"{change:+.2f}%", 11.5, color, "bold", "right")

    ax.hlines(11.4, 4, 96, colors=LIGHT)
    label(4, 8.3, f"At the 2024 sales shares for all {int(fixed.groups)} streets, the 2025 mean would be "
          f"S${fixed.fixed_2025_sgd_sqm:,.0f}/m² ({fixed.fixed_growth_pct:+.2f}%).", 11, INK, "bold")
    label(4, 3.8, f"Source: HDB resale registrations on data.gov.sg. {int(all_sales.sales_2024)} sales in 2024 "
          f"and {int(all_sales.sales_2025)} in 2025. Each sale has equal weight in the observed mean.", 9, MUTED)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=170, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    parser.add_argument("--output", type=Path, default=Path("figures/geylang_4room.png"))
    args = parser.parse_args()
    draw(args.results_dir, args.output)
