from __future__ import annotations

import pandas as pd

from utils.plotting import format_number, format_ratio_percent, format_signed_percent

INDICATOR_CATALOG = {
    "broken_reseal_rate": {
        "label": "炸板回封率",
        "formula": "当日触板股票中，最终封住涨停的占比 = is_limit_up 在 hit_limit_up 样本中的均值",
        "description": "观察触板个股最终是否还能封回去。",
        "kind": "ratio",
    },
    "highest_board_height": {
        "label": "最高连板高度",
        "formula": "当日 consecutive_limit_days 的最大值",
        "description": "观察当天市场的最高连板高度，以及最高板是谁。",
        "kind": "count",
    },
    "high_level_pool_count": {
        "label": "高位池数量",
        "formula": "临时采用更严格口径：当日 consecutive_limit_days >= 2 的股票数量",
        "description": "先用连板高度至少 2 板的口径，避免原始 high_level_pool 过宽。",
        "kind": "count",
    },
    "prev_limit_up_open_feedback": {
        "label": "昨日涨停股今日开盘反馈",
        "formula": "当日 prev_is_limit_up=True 股票的 daily_open_return 均值",
        "description": "观察昨日涨停股今天开盘是溢价还是低开。",
        "kind": "signed_percent",
    },
    "prev_limit_up_close_feedback": {
        "label": "昨日涨停股今日收盘反馈",
        "formula": "当日 prev_is_limit_up=True 股票的 daily_close_return 均值",
        "description": "观察昨日涨停股今天收盘整体赚钱还是亏钱。",
        "kind": "signed_percent",
    },
    "prev_limit_down_open_feedback": {
        "label": "昨日跌停股今日开盘反馈",
        "formula": "当日 prev_is_limit_down=True 股票的 daily_open_return 均值",
        "description": "观察昨日跌停股今天开盘是否修复。",
        "kind": "signed_percent",
    },
    "prev_limit_down_close_feedback": {
        "label": "昨日跌停股今日收盘反馈",
        "formula": "当日 prev_is_limit_down=True 股票的 daily_close_return 均值",
        "description": "观察昨日跌停股今天收盘是否修复。",
        "kind": "signed_percent",
    },
    "nuclear_button_ratio": {
        "label": "核按钮比例",
        "formula": "当日 prev_is_limit_up=True 股票中，is_nuclear_button=True 的占比",
        "description": "观察昨日强势股今天是否出现极端负反馈。",
        "kind": "ratio",
    },
}


def _ensure_bool(frame: pd.DataFrame, column: str) -> pd.Series:
    if column not in frame.columns:
        return pd.Series(False, index=frame.index)
    return frame[column].astype(str).str.lower().eq("true")


def _safe_mean(series: pd.Series) -> float | None:
    if series.empty:
        return None
    numeric = pd.to_numeric(series, errors="coerce").dropna()
    if numeric.empty:
        return None
    return float(numeric.mean())


def _derived_high_level_pool_mask(df: pd.DataFrame) -> pd.Series:
    if "consecutive_limit_days" not in df.columns:
        return pd.Series(False, index=df.index)
    heights = pd.to_numeric(df["consecutive_limit_days"], errors="coerce").fillna(0)
    return heights >= 2


def _format_time_value(value: object) -> str:
    if value is None or pd.isna(value):
        return "-"
    try:
        numeric_value = int(float(value))
    except (TypeError, ValueError):
        text = str(value).strip()
        if text in {"", "nan", "None"}:
            return "-"
        digits = "".join(ch for ch in text if ch.isdigit())
        if not digits:
            return text
        numeric_value = int(digits)
    digits = str(numeric_value).zfill(6)[-6:]
    return f"{digits[0:2]}:{digits[2:4]}:{digits[4:6]}"


def _calc_metrics(stock_day_df: pd.DataFrame) -> dict[str, tuple[float | None, int]]:
    hit_pool = stock_day_df.loc[_ensure_bool(stock_day_df, "hit_limit_up")].copy()
    prev_up_pool = stock_day_df.loc[_ensure_bool(stock_day_df, "prev_is_limit_up")].copy()
    prev_down_pool = stock_day_df.loc[_ensure_bool(stock_day_df, "prev_is_limit_down")].copy()
    strict_high_pool = stock_day_df.loc[_derived_high_level_pool_mask(stock_day_df)].copy()
    highest_board = pd.to_numeric(stock_day_df.get("consecutive_limit_days"), errors="coerce").max()
    return {
        "broken_reseal_rate": (None if hit_pool.empty else float(_ensure_bool(hit_pool, "is_limit_up").mean()), int(hit_pool.shape[0])),
        "highest_board_height": (None if pd.isna(highest_board) else float(highest_board), int(stock_day_df.shape[0])),
        "high_level_pool_count": (float(strict_high_pool.shape[0]), int(stock_day_df.shape[0])),
        "prev_limit_up_open_feedback": (_safe_mean(prev_up_pool.get("daily_open_return", pd.Series(dtype=float))), int(prev_up_pool.shape[0])),
        "prev_limit_up_close_feedback": (_safe_mean(prev_up_pool.get("daily_close_return", pd.Series(dtype=float))), int(prev_up_pool.shape[0])),
        "prev_limit_down_open_feedback": (_safe_mean(prev_down_pool.get("daily_open_return", pd.Series(dtype=float))), int(prev_down_pool.shape[0])),
        "prev_limit_down_close_feedback": (_safe_mean(prev_down_pool.get("daily_close_return", pd.Series(dtype=float))), int(prev_down_pool.shape[0])),
        "nuclear_button_ratio": (None if prev_up_pool.empty else float(_ensure_bool(prev_up_pool, "is_nuclear_button").mean()), int(prev_up_pool.shape[0])),
    }


def format_indicator_value(indicator_id: str, value: float | None) -> str:
    kind = INDICATOR_CATALOG[indicator_id]["kind"]
    if kind == "ratio":
        return format_ratio_percent(value)
    if kind == "signed_percent":
        return format_signed_percent(value)
    return format_number(value)


def build_indicator_snapshot(stock_day_df: pd.DataFrame) -> pd.DataFrame:
    if stock_day_df is None or stock_day_df.empty:
        return pd.DataFrame(columns=["indicator_id", "indicator_name", "display_value", "formula", "description", "sample_count", "value"])
    metrics = _calc_metrics(stock_day_df)
    rows = []
    for indicator_id, meta in INDICATOR_CATALOG.items():
        value, sample_count = metrics[indicator_id]
        rows.append(
            {
                "indicator_id": indicator_id,
                "indicator_name": meta["label"],
                "display_value": format_indicator_value(indicator_id, value),
                "formula": meta["formula"],
                "description": meta["description"],
                "sample_count": sample_count,
                "value": value,
            }
        )
    return pd.DataFrame(rows)


def build_indicator_history(stock_df: pd.DataFrame) -> pd.DataFrame:
    if stock_df is None or stock_df.empty:
        return pd.DataFrame(columns=["date", "indicator_id", "indicator_name", "display_value", "formula", "description", "sample_count", "value"])
    rows = []
    for date_value, day_df in stock_df.groupby("date", sort=True):
        snapshot = build_indicator_snapshot(day_df)
        snapshot["date"] = pd.Timestamp(date_value)
        rows.append(snapshot)
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def _format_evidence_values(evidence: pd.DataFrame) -> pd.DataFrame:
    formatted = evidence.copy()
    for column in ["开盘涨跌幅", "收盘涨跌幅"]:
        if column in formatted.columns:
            formatted[column] = formatted[column].apply(format_signed_percent)
    for column in ["首次封板时间", "最后封板时间"]:
        if column in formatted.columns:
            formatted[column] = formatted[column].apply(_format_time_value)
    return formatted


def build_indicator_evidence(stock_day_df: pd.DataFrame, indicator_id: str) -> pd.DataFrame:
    if stock_day_df is None or stock_day_df.empty:
        return pd.DataFrame()
    df = stock_day_df.copy()
    for column in ["hit_limit_up", "is_limit_up", "is_broken_limit", "prev_is_limit_up", "prev_is_limit_down", "is_nuclear_button", "is_red", "is_limit_down"]:
        if column in df.columns:
            df[column] = _ensure_bool(df, column)
    if indicator_id == "broken_reseal_rate":
        evidence = df.loc[df["hit_limit_up"]].copy()
        columns = ["symbol", "instrument_name", "high", "close", "limit_up_price", "is_limit_up", "is_broken_limit", "break_up_count", "limit_up_start_time", "limit_up_end_time", "daily_close_return"]
    elif indicator_id == "highest_board_height":
        max_height = pd.to_numeric(df.get("consecutive_limit_days"), errors="coerce").max()
        evidence = df.loc[pd.to_numeric(df.get("consecutive_limit_days"), errors="coerce") == max_height].copy()
        columns = ["symbol", "instrument_name", "consecutive_limit_days", "seal_count", "daily_close_return"]
    elif indicator_id == "high_level_pool_count":
        evidence = df.loc[_derived_high_level_pool_mask(df)].copy().sort_values(["consecutive_limit_days", "daily_close_return"], ascending=[False, False])
        columns = ["symbol", "instrument_name", "consecutive_limit_days", "seal_count", "daily_open_return", "daily_close_return"]
    elif indicator_id == "prev_limit_up_open_feedback":
        evidence = df.loc[df["prev_is_limit_up"]].copy().sort_values("daily_open_return", ascending=False)
        columns = ["symbol", "instrument_name", "daily_open_return", "daily_close_return", "is_red", "is_limit_up", "is_nuclear_button", "consecutive_limit_days"]
    elif indicator_id == "prev_limit_up_close_feedback":
        evidence = df.loc[df["prev_is_limit_up"]].copy().sort_values("daily_close_return", ascending=False)
        columns = ["symbol", "instrument_name", "daily_open_return", "daily_close_return", "is_red", "is_limit_up", "is_nuclear_button", "consecutive_limit_days"]
    elif indicator_id == "prev_limit_down_open_feedback":
        evidence = df.loc[df["prev_is_limit_down"]].copy().sort_values("daily_open_return", ascending=False)
        columns = ["symbol", "instrument_name", "daily_open_return", "daily_close_return", "is_red", "is_limit_down", "consecutive_limit_days"]
    elif indicator_id == "prev_limit_down_close_feedback":
        evidence = df.loc[df["prev_is_limit_down"]].copy().sort_values("daily_close_return", ascending=False)
        columns = ["symbol", "instrument_name", "daily_open_return", "daily_close_return", "is_red", "is_limit_down", "consecutive_limit_days"]
    elif indicator_id == "nuclear_button_ratio":
        evidence = df.loc[df["prev_is_limit_up"]].copy().sort_values(["is_nuclear_button", "daily_close_return"], ascending=[False, True])
        columns = ["symbol", "instrument_name", "daily_open_return", "daily_close_return", "is_nuclear_button", "is_limit_up", "consecutive_limit_days"]
    else:
        return pd.DataFrame()
    columns = [column for column in columns if column in evidence.columns]
    evidence = evidence[columns].copy()
    evidence = evidence.rename(columns={
        "symbol": "代码",
        "instrument_name": "名称",
        "high": "最高价",
        "close": "收盘价",
        "limit_up_price": "涨停价",
        "is_limit_up": "最终封板",
        "is_broken_limit": "是否炸板",
        "break_up_count": "炸板次数",
        "limit_up_start_time": "首次封板时间",
        "limit_up_end_time": "最后封板时间",
        "daily_close_return": "收盘涨跌幅",
        "consecutive_limit_days": "连板高度",
        "seal_count": "原始连板字段",
        "daily_open_return": "开盘涨跌幅",
        "is_red": "是否红盘",
        "is_nuclear_button": "是否核按钮",
        "is_limit_down": "是否跌停",
    })
    return _format_evidence_values(evidence)


