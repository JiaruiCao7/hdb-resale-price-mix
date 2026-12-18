<!-- SINGAPORE    /    HDB RESALE PRICES / JiaruiCao7/hdb-resale-price-mix / c3147ef04ffd9729b141f8edf72e8514a59ad764 -->

<!-- GEYLANG    /    ONE STREET AT A TIME -->

# Does it all come down to Circuit Road?

*Jiarui Cao · 18 December 2026 · [Analysis version c3147ef](https://github.com/JiaruiCao7/hdb-resale-price-mix/tree/c3147ef04ffd9729b141f8edf72e8514a59ad764)*

> If I took Circuit Road out of both years, the observed change would turn positive. Would the rise at fixed street shares disappear as well?

I left out one street at a time. Each time I counted the remaining transactions again, used their own 2024 mean as the starting point and recalculated the sales shares. That gave me 17 comparisons, each covering 16 streets.

| Street left out | Sales 2024 / 2025 | 2024 per m² | Observed | Fixed |
| --- | ---: | ---: | ---: | ---: |
| All streets included | 248 / 227 | S$8,305 | −1.35% | +4.33% |
| **Circuit Road** | 154 / 165 | S$7,144 | +2.09% | +4.83% |
| Ubi Avenue 1 | 189 / 176 | S$9,026 | −4.04% | +3.21% |
| Eunos Crescent | 231 / 203 | S$8,309 | −1.39% | +4.70% |

![Each point leaves out one street. Only the observed change crosses zero.](figures/street_omissions.png)

*Each row has 17 points. The orange diamond leaves out Circuit Road. The small vertical offsets separate the points. All changes use the retained streets in both years.*

### Why the two questions give different answers

Circuit Road is the only omission that reverses the observed fall. Yet all 17 fixed-share comparisons still rose, by 3.21% to 4.83%. The smallest rise came when I took out Ubi Avenue 1. Its 59 sales in 2024 gave a 9.72% increase there quite a bit of weight.

I can check that contribution directly. Multiplying the rise of S$582.54 per m² on Ubi Avenue 1 by 59/248 gives S$138.59 of the S$359.40 within-street rise on page 7 of the [technical report](HDB_Technical_Report.pdf). Circuit Road supplied a further S$144.92. Together they accounted for about 79%.

### How I’d read the range

Each omission changes the homes in the comparison. The range shows how much one street can matter. It has no probability attached to it. I’d still use all 475 registrations to describe Geylang, and check the lease and block before drawing a conclusion about a particular flat.

[Street counts and prices](../results/geylang_4room_groups.csv) · [Full-sample comparison](../results/geylang_4room_mix.csv) · [Analysis code](../analyze_geylang.py) · [Data notes](../docs/geylang.md)


## Reproduce the 17 omissions

Run this from the repository root with pandas installed. Each weighted mean divides by the remaining count for its own weight year. The two growth rates share the reduced sample’s 2024 mean.

```python
import pandas as pd

groups = pd.read_csv("results/geylang_4room_groups.csv")
streets = groups.loc[groups.grouping == "street"]

def mean_price(rows, prices, weights):
    n = rows[f"sales_{weights}"]
    return (rows[f"mean_{prices}_sgd_sqm"] * n).sum() / n.sum()

for name in streets.group:
    rows = streets.loc[streets.group != name]
    base = mean_price(rows, 2024, 2024)
    observed = mean_price(rows, 2025, 2025)
    fixed = mean_price(rows, 2025, 2024)
    print(name, f"{observed / base - 1:+.2%}", f"{fixed / base - 1:+.2%}")
```

Housing & Development Board, Singapore. [Resale transactions](https://data.gov.sg/datasets/d_8b84c4ee58e3cfc0ece0d773c8ca6abc/view) under the [Singapore Open Data Licence](https://data.gov.sg/open-data-licence).
