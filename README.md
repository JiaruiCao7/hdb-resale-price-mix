# HDB resale prices: How much does the flat-type mix matter?

If five-room flats accounted for a larger share of sales in Bedok in 2025, the town's average resale price could rise even if prices stayed the same within each flat type. What would the 2025 average look like if three-, four- and five-room flats had sold in the same proportions as in 2024?

I've downloaded the public transaction data. My first step is to check the figures for Bedok before applying the same calculation to other towns.

## Method

The comparison covers three-, four- and five-room flats registered for resale between January 2024 and December 2025. Within each town and year, a flat type's share is its number of sales divided by the total across all three types.

| Price | Calculation |
|---|---|
| 2024 average | Average price across the selected sales in 2024 |
| 2025 average at the 2024 mix | Each flat type's 2025 average price, weighted by its share of sales in 2024 |
| 2025 average | Average price across the selected sales in 2025 |

Subtracting the 2024 average from the fixed-mix average gives the change in price when the sales mix stays fixed. Subtracting the fixed-mix average from the actual 2025 average gives the contribution from the shift in sales shares. The two amounts should add up to the town's total change in Singapore dollars.

## First check

The first check uses HDB's published median prices for four-room flats in the last quarter of 2025. The figures to check against are S$580,000 in Bedok and S$655,000 in Tampines. If my medians differ, I'll check which sales HDB excludes and whether rounding to the nearest hundred dollars explains the gap. [HDB quarterly median prices, Q4 2025](https://www.hdb.gov.sg/-/media/doc/SCEG/20260123-4Q2025RPI/AnnexC.pdf)

## Planned results

The SQL summary will show each town's price changes alongside its sales counts. I'll flag towns where any of the three flat types had fewer than 20 sales in either year. If a flat type had no sales in one year, I'll leave the fixed-mix comparison unpublished for that town.

Even within one flat type, the homes sold can differ in floor area, storey and remaining lease. A change in the four-room average tells me about the homes that sold that year. Estimating how much an individual flat gained in value would take a different analysis.

## Data

I'm using HDB's public resale transactions registered from January 2017 onwards. The source file is updated over time. The download date and SHA-256 checksum identify the copy used for this project. [HDB resale transactions on data.gov.sg](https://data.gov.sg/datasets/d_8b84c4ee58e3cfc0ece0d773c8ca6abc/view)

| Source file detail | Value |
|---|---|
| Original filename | `ResaleflatpricesbasedonregistrationdatefromJan2017onwards.csv` |
| Download date | 08 Dec 2026 |
| SHA-256 | 12A3AD2CD605932CD97D83F74D686FEC25F4430E5DE0DB3E1247C4665D5BC017 |

## How to run

## How to run

Download the HDB resale CSV from the data source above and place it in the repository folder. From that folder, run:

```bash
python day1_check.py "ResaleflatpricesbasedonregistrationdatefromJan2017onwards.csv"
```

The script prints the file's SHA-256 checksum, checks the quarterly medians for Bedok and Tampines, and summarises Bedok sales by year and flat type. If the checksum differs from the one above, you're using a different copy of the source file. The script will still run.
