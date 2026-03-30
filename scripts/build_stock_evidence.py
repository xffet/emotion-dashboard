from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

USECOLS = [
    'trade_date', 'symbol', 'instrument_name', 'high', 'close', 'limit_up_price', 'is_limit_up', 'hit_limit_up',
    'is_broken_limit', 'break_up_count', 'limit_up_start_time', 'limit_up_end_time', 'daily_close_return',
    'daily_open_return', 'consecutive_limit_days', 'seal_count', 'is_red', 'is_limit_down',
    'prev_is_limit_up', 'prev_is_limit_down', 'is_nuclear_button'
]


def _bool_mask(series: pd.Series) -> pd.Series:
    return series.astype(str).str.lower().eq('true')


def main() -> None:
    parser = argparse.ArgumentParser(description='Build lightweight dashboard evidence CSV.')
    parser.add_argument('--source', required=True, help='Path to stock_emotion_features.csv')
    parser.add_argument('--output', required=True, help='Path to dashboard_stock_evidence.csv')
    args = parser.parse_args()

    source_path = Path(args.source).expanduser().resolve()
    output_path = Path(args.output).expanduser().resolve()

    df = pd.read_csv(source_path, usecols=USECOLS)
    mask = (
        _bool_mask(df['hit_limit_up'])
        | _bool_mask(df['prev_is_limit_up'])
        | _bool_mask(df['prev_is_limit_down'])
        | (pd.to_numeric(df['consecutive_limit_days'], errors='coerce').fillna(0) >= 2)
    )
    evidence_df = df.loc[mask].copy().sort_values(['trade_date', 'symbol']).reset_index(drop=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    evidence_df.to_csv(output_path, index=False, encoding='utf-8-sig')

    print(f'Wrote {len(evidence_df)} rows to {output_path}')


if __name__ == '__main__':
    main()
