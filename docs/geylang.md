# Geylang four-room flats, 2024 to 2025

The average sale price fell by S$15,181. Homes sold in 2025 were slightly smaller, but the mean price per square metre fell too. The direction changes when each street keeps its 2024 share of sales.

## Did smaller flats account for the drop?

| Measure | 2024 | 2025 | Change |
|---|---:|---:|---:|
| Registrations | 248 | 227 | −21 |
| Mean resale price | S$778,610 | S$763,428 | −1.95% |
| Median resale price | S$840,944 | S$700,000 | −16.76% |
| Mean floor area | 93.88 m² | 93.08 m² | −0.85% |
| Median floor area | 93 m² | 93 m² | 0 m² |
| Mean price per m² | S$8,305.39 | S$8,193.62 | −1.35% |
| Median price per m² | S$8,914.77 | S$7,230.77 | −18.89% |
| Median remaining lease | 74.96 years | 59.75 years | −15.21 years |

For each sale, divide `resale_price` by `floor_area_sqm`. Then take the mean or median of those ratios within each year. Dividing total spending by total floor area gives larger flats more weight. That calculation yields S$8,294.07 and S$8,202.26 per m², respectively. The difference between the total-price and unit-price growth rates does not isolate an area effect.

The [annual table](../results/geylang_4room_annual.csv) reports leases in months. The median lease is much shorter among the flats sold in 2025. These are different sets of transactions, so the median change cannot be read as one year's depreciation on the same homes.

## How did the streets change the average?

![Circuit Road and the other streets both recorded higher group means. Circuit Road's share of sales fell, pulling down the overall mean.](../figures/geylang_4room.png)

Start with two groups. Circuit Road had the most sales in 2024. Applying its 2024 weight to its 2025 mean and doing the same for all remaining streets combined gives

```text
(94 / 248) × S$10,590.77 + (154 / 248) × S$7,292.87 ≈ S$8,542.88 per m²
```

That is 2.86% above the 2024 mean. This calculation still allows sales to shift between the other streets. Giving **each of the 17 streets** its own 2024 weight puts the 2025 mean at S$8,664.79 per m², up 4.33%. Twelve streets recorded higher means and five recorded lower means.

| Change in the mean across all 17 streets | S$ per m² |
|---|---:|
| Changes within streets at 2024 sales shares | +359.40 |
| Change in street shares valued at 2025 prices | −471.18 |
| Observed change | **−111.78** |

Calculations use unrounded values. The [group table](../results/geylang_4room_groups.csv) gives counts, shares and mean prices for each grouping. Read each grouping separately because the same sales appear in all three.

## What if the remaining lease also differs?

Within each street, group sales by remaining lease in five-year bands. For example, 60–64 covers 60 years through 64 years and 11 months. Keep only groups meeting the minimum in both years, then recalculate each year's shares within that sample. Each row below uses its own 2024 baseline.

| Grouping | Groups | Sales in 2024 / 2025 | Observed change | At 2024 shares |
|---|---:|---:|---:|---:|
| Street | 17 | 248 / 227 | −1.35% | +4.33% |
| Street and lease band | 24 | 205 / 212 | +0.29% | +5.69% |
| Street and lease band, at least five sales per year | 6 | 114 / 145 | −7.72% | +4.40% |

The fixed-share result stays positive, but a few transactions can carry substantial weight. On Ubi Avenue 1, the 60–64 year group had 49 sales in 2024 and only two in 2025. A lease can cross a band boundary in a single year. The stricter check reduces this problem at the cost of excluding many sales. The [comparison table](../results/geylang_4room_mix.csv) includes the three price levels behind each calculation.

These checks describe how the mix of sales affects the average. Floor level, block, condition and other differences remain. Estimating appreciation for a particular home would require more evidence.

## Source and checks

The input was the [1 December 2026 monthly archive](https://github.com/angbinmarist/hdb-resale-data/tree/25e4842fcaa15a7ef23dc547bbb57ae1a10a700d/data/raw/monthly) of [HDB resale registrations](https://data.gov.sg/datasets/d_8b84c4ee58e3cfc0ece0d773c8ca6abc/view), accessed on 10 December 2026 under the [Singapore Open Data Licence](https://data.gov.sg/open-data-licence). The original 8 December CSV is absent from this repository. The archived 24 months contain 52,916 sales and reproduce the committed town and flat-type tables byte for byte. This checks the aggregates. It does not establish that the two source files are identical.

All 475 selected registrations had valid prices, areas, streets and leases. Two January 2025 rows agree on all public fields. The file does not identify individual units, so both registrations count. The script checks monthly coverage, rejects missing or invalid inputs in the selected sample and verifies each year's count and mean price against the [flat-type breakdown](../results/town_flat_type_sales.csv) before writing results.

## Reproduce the analysis

From the project root, using Python 3.12 and the original HDB CSV, run

```bash
python -m pip install pandas==2.2.3 -r requirements-plot.txt
python analyze_geylang.py "ResaleflatpricesbasedonregistrationdatefromJan2017onwards.csv"
python plot_geylang.py
python -m unittest discover -s tests
```

For the archived input used here, substitute these commands for the CSV analysis step. Only the 24 months in 2024 and 2025 enter the calculation.

```bash
git clone --no-checkout https://github.com/angbinmarist/hdb-resale-data.git data/raw/hdb-resale-data
git -C data/raw/hdb-resale-data checkout 25e4842fcaa15a7ef23dc547bbb57ae1a10a700d -- data/raw/monthly
python analyze_geylang.py data/raw/hdb-resale-data/data/raw/monthly
```

The plot and unit tests also run from the committed files without a raw data download. To compare a revised source against a new flat-type table, pass `--reference path/to/town_flat_type_sales.csv` and use `--output-dir` to keep the new results separate.
