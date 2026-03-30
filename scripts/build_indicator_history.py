from __future__ import annotations

import argparse
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.evidence import build_indicator_history  # noqa: E402


def prepare_stock_details_df(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    if "trade_date" in result.columns:
        result["date"] = pd.to_datetime(result["trade_date"].astype(str), format="%Y%m%d", errors="coerce")
    elif "date" in result.columns:
        result["date"] = pd.to_datetime(result["date"], errors="coerce")
    else:
        raise ValueError("stock details CSV must contain trade_date or date column")
    result = result[result["date"].notna()].copy()
    return result.sort_values(["date", "symbol"] if "symbol" in result.columns else ["date"]).reset_index(drop=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build precomputed dashboard indicator history CSV.")
    parser.add_argument("--source", required=True, help="Path to stock_emotion_features.csv")
    parser.add_argument("--output", required=True, help="Path to dashboard_indicator_history.csv")
    args = parser.parse_args()

    source_path = Path(args.source).expanduser().resolve()
    output_path = Path(args.output).expanduser().resolve()

    stock_df = pd.read_csv(source_path)
    stock_df = prepare_stock_details_df(stock_df)
    indicator_history_df = build_indicator_history(stock_df)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    indicator_history_df.to_csv(output_path, index=False, encoding="utf-8-sig")

    print(f"Wrote {len(indicator_history_df)} rows to {output_path}")


if __name__ == "__main__":
    main()
