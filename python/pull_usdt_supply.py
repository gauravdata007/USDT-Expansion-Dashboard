"""Pull month-start USDT supply by blockchain from DefiLlama and save it as a CSV.

Usage:  python python/pull_usdt_supply.py
Output: data/usdt_supply_by_chain.csv (Month, Chain, Supply in USD bn)
"""
from pathlib import Path

import pandas as pd
import requests

API = "https://stablecoins.llama.fi/stablecoincharts/{chain}?stablecoin=1"  # 1 = USDT
NAMED_CHAINS = ["Tron", "Ethereum", "BSC", "Solana"]
START, END = "2025-12-01", "2026-11-01"
OUT = Path(__file__).resolve().parents[1] / "data" / "usdt_supply_by_chain.csv"


def fetch(chain: str) -> pd.DataFrame:
    """Return the daily USDT supply history of one chain ("all" = every chain)."""
    response = requests.get(API.format(chain=chain), timeout=30)
    response.raise_for_status()
    return pd.DataFrame(
        {
            "Month": pd.to_datetime(int(x["date"]), unit="s"),
            "Chain": chain,
            "Supply": x["totalCirculating"]["peggedUSD"] / 1e9,
        }
        for x in response.json()
    )


def build() -> pd.DataFrame:
    """Keep the 1st of each month and work out 'All other chains'."""
    df = pd.concat([fetch(c) for c in ["all", *NAMED_CHAINS]], ignore_index=True)
    df = df[(df.Month.dt.day == 1) & df.Month.between(START, END)]
    wide = df.pivot(index="Month", columns="Chain", values="Supply")
    wide["All other chains"] = wide["all"] - wide[NAMED_CHAINS].sum(axis=1)
    return (
        wide.drop(columns="all")
        .reset_index()
        .melt(id_vars="Month", var_name="Chain", value_name="Supply")
    )


if __name__ == "__main__":
    data = build()
    data.to_csv(OUT, index=False)
    print(f"Saved {len(data)} rows to {OUT}")
