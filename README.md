# USDT Expansion Performance Dashboard (Power BI)

A three-page Power BI report on where USDT is growing, how it compares with other USD stablecoins, and which investments and partnerships Tether has announced.

> Personal project built from public data. It is not affiliated with Tether and does not use Tether's internal data.

![USDT supply by blockchain](images/1_usdt_supply.png)

## Questions it answers

1. Is USDT supply growing, and on which blockchains?
2. Is USDT gaining or losing share of the USD stablecoin market?
3. What has Tether announced in investments and partnerships, and in which product areas?

## Key figures (data to 1 Nov 2026)

| Measure | Value |
|---|---|
| USDT supply | USD 179.80 bn |
| Change on the previous month | -2.20% |
| Change since Dec 2025 | -2.59% |
| Below the May 2026 peak (189.55 bn) | -5.14% |
| Tron / Ethereum share of supply | 51.4% / 39.3% |
| USDT / USDC share of USD stablecoins | 60.83% / 24.32% |
| Reserve coverage (30 Sep 2026) | 104.3% |

- Tron overtook Ethereum as the largest chain for USDT: Tron rose from 78.2 bn to 92.4 bn over the period, while Ethereum fell from 88.2 bn to 70.7 bn.
- USDT's market share stayed between 60.0% and 62.2%. In November its supply fell, but so did the whole USD stablecoin market, so its share held at about 60.8%.
- The four 2026 deals in the workbook's Investments sheet total USD 275m, of which Gold.com (150m) and Anchorage Digital (100m) make up 250m. This is not every 2026 deal: Whop reported a USD 200m investment from Tether, which is not in that total.

## Pages

| Market and reserves | Investments and partners |
|---|---|
| ![Market and reserves](images/2_market_reserves.png) | ![Investments and partners](images/3_investments_partners.png) |

## Repository contents

| Path | What it is |
|---|---|
| `Tether_dashboard.pbix` | The Power BI report, with data loaded |
| `data/USDT_supply.xlsx` | Source workbook: supply, market, reserves, partners, investments |
| `data/usdt_supply_by_chain.csv` | Output of the Python pull |
| `python/pull_usdt_supply.py` | Pulls month-start USDT supply by chain from the DefiLlama API |
| `python/check_data.py` | Recalculates the KPIs and runs data-quality checks |

## How to use it

Open `Tether_dashboard.pbix` in Power BI Desktop. The data is already loaded, so no refresh is needed to view it.

To update the data:

1. Edit `USDT_supply.xlsx` and save it.
2. In Power BI, go to Transform data > Edit parameters and set `ExcelPath` to the full path of that file. The default is `E:\Tether\USDT_supply.xlsx`.
3. Click Refresh, then save the report.

The "Key insight" boxes and the reserve note are typed text, so update them by hand after a refresh.

To run the Python scripts:

```
pip install -r requirements.txt
python python/pull_usdt_supply.py
python python/check_data.py
```

The Python pull updates the CSV. The report itself reads the Excel workbook.

## Main DAX measures

```DAX
Latest Supply =
VAR d = MAX ( USDT_supply[Month] )
RETURN CALCULATE ( [Total Supply], USDT_supply[Month] = d )

MoM Growth % = DIVIDE ( [Latest Supply] - [Previous Supply], [Previous Supply] )

Chain Share % =
DIVIDE ( [Latest Supply], CALCULATE ( [Latest Supply], ALL ( USDT_supply[Chain] ) ) )

Change From Peak % = DIVIDE ( [Latest Supply] - [Peak Supply], [Peak Supply] )

USDT Market Share % = DIVIDE ( [USDT Mkt], [All Stable Mkt] )
```

## Sources and limits

- **Supply and market:** DefiLlama, value on the 1st of each month, pulled 9 Dec 2026. "All other chains" is the total minus the four named chains.
- **Reserves:** stablecoininsider.org quoting Tether's Q3 2026 attestation. This is a secondary source.
- **Investments:** The Block. **Partnerships:** tether.io news. Both cover selected public announcements, not a full list. Links are in the workbook.
- **Assessment columns:** Milestone check, KPI tracked, Status, Area and "Why Tether may have done it" are opinions based on public information, not Tether's targets or results.
- Anchorage Digital appears in both the investments and partnerships tables.
- Supply shows tokens in circulation. It does not measure users or payment volume.

## Tools

Power BI, DAX, Power Query, Python, Excel, AI assistance (Claude).
