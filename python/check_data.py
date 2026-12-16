"""Recalculate the dashboard KPIs from the source files and run data-quality checks.

Usage:  python python/check_data.py     (exits with an error if any check fails)
"""
import sys
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
XLSX = DATA / "USDT_supply.xlsx"
results = []


def check(name, passed, detail=""):
    results.append(bool(passed))
    print(f"{'PASS' if passed else 'FAIL'}  {name}  {detail}")


supply = pd.read_excel(XLSX, "USDT_supply").set_axis(["Month", "Chain", "Supply"], axis=1)
market = pd.read_excel(XLSX, "Market").set_index("Month")
reserves = pd.read_excel(XLSX, "Reserves_Q3_2026").dropna().set_index("Measure (as of 30 Sep 2026)")["USD bn"]
partners = pd.read_excel(XLSX, "Partners_official")
deals = pd.read_excel(XLSX, "Investments")
pulled = pd.read_csv(DATA / "usdt_supply_by_chain.csv", parse_dates=["Month"])

print("DATA QUALITY")
check("60 supply rows, no blanks or duplicates", len(supply) == 60 and supply.notna().all(axis=None) and not supply.duplicated(["Month", "Chain"]).any())
gap = supply.merge(pulled, on=["Month", "Chain"], suffixes=("", "_api"))
worst = (gap.Supply - gap.Supply_api).abs().max()
check("Workbook matches the Python pull", len(gap) == 60 and worst < 0.005, f"largest gap {worst:.4f} bn")
total = supply.groupby("Month").Supply.sum()
check("Chain total equals the market sheet", (total - market["USDT"]).abs().max() < 0.005)
parts = market[["USDT", "USDC", "Other USD stablecoins"]].sum(axis=1)
check("Market parts add up to the total", (parts - market["All USD stablecoins"]).abs().max() < 0.005)
check("Every partner and deal has a source link", partners.Source.str.startswith("https://").all() and deals.Source.str.startswith("https://").all())
oct_gap = total["2026-10-01"] / reserves["USDT issued"] - 1
check("DefiLlama 1 Oct vs reported USDT issued 30 Sep", abs(oct_gap) < 0.01, f"{oct_gap:.2%} gap")

print("\nDASHBOARD KPIs")
wide = supply.pivot(index="Month", columns="Chain", values="Supply")
share = wide.iloc[-1] / total.iloc[-1]
kpis = [
    ("Latest supply (USD bn)", total.iloc[-1], 179.80, 2),
    ("Month-on-month %", (total.iloc[-1] / total.iloc[-2] - 1) * 100, -2.20, 2),
    ("Change since Dec 2025 %", (total.iloc[-1] / total.iloc[0] - 1) * 100, -2.59, 2),
    ("Change from peak %", (total.iloc[-1] / total.max() - 1) * 100, -5.14, 2),
    ("Tron share %", share["Tron"] * 100, 51.4, 1),
    ("Ethereum share %", share["Ethereum"] * 100, 39.3, 1),
    ("USDT market share %", (market["USDT"] / market["All USD stablecoins"]).iloc[-1] * 100, 60.83, 2),
    ("USDC market share %", (market["USDC"] / market["All USD stablecoins"]).iloc[-1] * 100, 24.32, 2),
    ("Reserve coverage %", reserves["Total reserves"] / reserves["USDT issued"] * 100, 104.3, 1),
    ("2026 investments (USD m)", deals.loc[deals["Date announced"].dt.year == 2026, "Amount (USD m)"].sum(), 275, 0),
]
for name, value, shown, digits in kpis:
    check(name, abs(value - shown) <= 0.5 * 10**-digits + 1e-9, f"calculated {value:.{digits}f}, dashboard {shown}")

print(f"\n{sum(results)} of {len(results)} checks passed")
sys.exit(not all(results))
