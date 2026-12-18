# HDB resale prices: How much does the flat-type mix matter?

In Bedok, the average resale price rose for three-, four- and five-room flats. Five-room flats were the most expensive of the three, and their share of sales fell. How much more would the town average have risen if the mix had stayed the same?

[Read the short report · Did four-room flats in Geylang get cheaper?](docs/report.md) · [Technical report (10-page PDF)](docs/HDB_Technical_Report.pdf) · [What if I leave out one street?](docs/street_check.md)

## Findings

Average resale prices rose under both measures in 23 of the 24 towns that met the sales-count threshold. Geylang was the only town where prices fell under both measures. Changes in the mix of flats sold made the observed change higher in 12 towns and lower in the other 12.

Toa Payoh had the largest gap. Its average price rose by 14.26%, compared with 9.86% at the 2024 mix. Four- and five-room flats made up a larger share of sales in 2025. The change in mix added S$29,239 to the average relative to the fixed-mix comparison. In Bedok, the share of five-room sales fell from 20.32% to 15.85%, and the observed increase was 6.53%, compared with 7.99% at the 2024 mix.

![Actual and fixed-mix resale price growth across 24 HDB towns](figures/hdb_price_growth_by_town.png)

## Method

The comparison covers three-, four- and five-room flats registered for resale between January 2024 and December 2025. Within each town and year, a flat type's share is its number of sales divided by the total across all three types.

| Price | Calculation |
|---|---|
| 2024 average | Average price across the selected sales in 2024 |
| 2025 average at the 2024 mix | Each flat type's 2025 average price, weighted by its share of sales in 2024 |
| 2025 average | Average price across the selected sales in 2025 |

Subtracting the 2024 average from the fixed-mix average gives the change in price when the sales mix stays fixed. Subtracting the fixed-mix average from the actual 2025 average gives the contribution from the shift in sales shares. The two amounts should add up to the town's total change in Singapore dollars.

Each town in the comparison chart had at least 20 sales in each flat type in both years. Bukit Timah and Pasir Ris fell below this threshold. The [town summary](results/town_price_mix.csv) retains those rows and flags their sample size. The [flat-type breakdown](results/town_flat_type_sales.csv) shows the counts, prices and shares behind the comparison.

Even within one flat type, the homes sold can differ in floor area, storey and remaining lease. A change in the four-room average tells me about the homes that sold that year. Estimating how much an individual flat gained in value would take a different analysis.

## Does the order of the calculation matter?

Both prices and sales shares changed between 2024 and 2025. I checked how much the answer depends on which change I apply first. The original calculation values each flat type’s change in sales share at its 2025 average price. The alternative values the same shift at its 2024 price. Both use the town’s 2024 average price to express the contribution in percentage points.

| Town | Mix contribution at 2025 prices | At 2024 prices |
|---|---:|---:|
| Toa Payoh | +4.40 pp | +4.29 pp |
| Clementi | +4.38 pp | +3.55 pp |
| Marine Parade | +3.56 pp | +3.96 pp |

The contribution kept its sign in all 24 eligible towns. Toa Payoh had the largest absolute contribution under both calculations, in dollars and in percentage points. Clementi and Marine Parade switched second and third place when ranked by absolute percentage points. The precise ordering depends on which year's prices value the change in shares.

To reproduce the check using the two committed results tables, run `python check_mix_sensitivity.py` from the repository root. For each town the script checks that the within-type and mix contributions add up to the observed price change under both calculations, to within one cent. [Full sensitivity results](results/town_mix_sensitivity.csv)

## Did four-room prices per square metre also fall in Geylang?

Yes. The average resale price fell 1.95% and the average floor area fell 0.85%. Dividing each sale price by its floor area and then averaging gives a **1.35% decline per m²**. Each transaction counts once.

Circuit Road helps explain the result. Its mean price per m² rose 3.75%, and the mean across the other 16 streets rose 2.09%. But Circuit Road was more expensive and accounted for only 62 of 227 sales in 2025, down from 94 of 248 in 2024.

![Circuit Road's share fell from 37.9% to 27.3%. Mean prices per square metre rose on Circuit Road and across the other streets combined, while the overall mean fell.](figures/geylang_4room.png)

With each of the 17 streets held at its 2024 share, the mean would have **risen 4.33%**. The shift in where sales took place more than offset the increase within streets. The [Geylang analysis](docs/geylang.md) also checks remaining lease, shows which sales enter each comparison and explains how to reproduce the results.

## Data checks

The source snapshot contains 52,916 valid transactions across all 24 months in 2024 and 2025. I checked the four-room median for the last quarter of 2025 in two towns. Tampines matched HDB at S$655,000. Bedok came to S$582,500 in the transaction file, compared with S$580,000 in the published table. A second check of the public records returned 92 sales (24 in October, 20 in November and 48 in December). In price order, sales 46 and 47 were S$580,000 and S$585,000. Their midpoint reproduces the transaction median. Screening the flat model labels for “terrace” and “converted” removed zero records. Rounding the midpoint to the nearest hundred leaves it unchanged. The published figure equals the lower middle observation, but the available evidence does not establish which transactions or median convention HDB used for this cell. [HDB quarterly median prices, Q4 2025](https://www.hdb.gov.sg/-/media/hdb-pulse/news/2026/4th-quarter-2025-public-housing-data-and-upcoming-flat-supply/AnnexC.pdf)

## Data

I'm using HDB's public resale transactions registered from January 2017 onwards. The source file is updated over time. The download date and SHA-256 checksum identify the copy used for this project. [HDB resale transactions on data.gov.sg](https://data.gov.sg/datasets/d_8b84c4ee58e3cfc0ece0d773c8ca6abc/view)

| Source file detail | Value |
|---|---|
| Original filename | `ResaleflatpricesbasedonregistrationdatefromJan2017onwards.csv` |
| Download date | 08 Dec 2026 |
| SHA-256 | 12A3AD2CD605932CD97D83F74D686FEC25F4430E5DE0DB3E1247C4665D5BC017 |

## How to run

The two town-level scripts use Python 3.9 or later and the standard library. Download the CSV linked above, place it in the repository folder and run these commands from that folder.

```bash
python day1_check.py "ResaleflatpricesbasedonregistrationdatefromJan2017onwards.csv"
python analyze_price_mix.py "ResaleflatpricesbasedonregistrationdatefromJan2017onwards.csv" --output-dir results
```

The first command checks the source snapshot and prints the quarterly medians and the Bedok summary. The second writes the town comparison and flat-type breakdown to `results/`. If the source checksum differs, the scripts report the difference and continue with the file you supplied.

To inspect the Bedok counts, flat models and middle prices, run:

```bash
python check_bedok_median.py "ResaleflatpricesbasedonregistrationdatefromJan2017onwards.csv"
```

To rebuild the figure from the included town summary, use Python 3.10 or later and run:

```bash
python -m pip install -r requirements-plot.txt
python plot_price_growth.py
```

The plot reads `results/town_price_mix.csv` and writes `figures/hdb_price_growth_by_town.png`. Use `--input` and `--output` for other paths.

For the four-room case study, see [how to reproduce the Geylang tables and chart](docs/geylang.md#reproduce-the-analysis).

## Licence

Project code is available under the [MIT License](LICENSE). The results and figures contain information from HDB's [resale flat price dataset](https://data.gov.sg/datasets/d_8b84c4ee58e3cfc0ece0d773c8ca6abc/view), made available under the [Singapore Open Data Licence](https://data.gov.sg/open-data-licence). The town comparison uses the 8 December 2026 download. The Geylang analysis uses a [monthly archive of the same dataset](docs/geylang.md#source-and-checks).
