from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import streamlit as st

from utils.validation import combine_validation


@dataclass
class LoadedData:
    indicator_history_df: pd.DataFrame | None
    stock_details_df: pd.DataFrame | None
    filtered_indicator_history_df: pd.DataFrame | None
    filtered_stock_details_df: pd.DataFrame | None
    validation: object | None


def _resolve_path(path_text: str) -> Path:
    return Path(path_text).expanduser().resolve()


@st.cache_data(show_spinner=False)
def _read_csv_cached(resolved_path: str) -> pd.DataFrame:
    return pd.read_csv(resolved_path)


def _coerce_dates(df: pd.DataFrame, date_column: str) -> pd.DataFrame:
    if date_column not in df.columns:
        return df
    result = df.copy()
    result[date_column] = pd.to_datetime(result[date_column], errors="coerce")
    result = result[result[date_column].notna()].copy()
    return result.sort_values(date_column).reset_index(drop=True)


def _prepare_indicator_history_df(df: pd.DataFrame) -> pd.DataFrame:
    result = _coerce_dates(df, "date")
    for column in ["sample_count", "value"]:
        if column in result.columns:
            result[column] = pd.to_numeric(result[column], errors="coerce")
    return result


def _prepare_stock_details_df(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    if "trade_date" in result.columns:
        result["date"] = pd.to_datetime(result["trade_date"].astype(str), format="%Y%m%d", errors="coerce")
    elif "date" in result.columns:
        result = _coerce_dates(result, "date")
        return result
    else:
        return result
    result = result[result["date"].notna()].copy()
    result = result.sort_values(["date", "symbol"] if "symbol" in result.columns else ["date"]).reset_index(drop=True)
    return result


def load_dashboard_data(indicator_history_path_text: str, stock_details_path_text: str) -> LoadedData:
    indicator_history_df: pd.DataFrame | None = None
    stock_details_df: pd.DataFrame | None = None
    errors: list[str] = []
    warnings: list[str] = []

    try:
        indicator_history_df = _prepare_indicator_history_df(_read_csv_cached(str(_resolve_path(indicator_history_path_text))))
    except FileNotFoundError:
        errors.append(f"Indicator history CSV not found: {indicator_history_path_text}")
    except Exception as exc:
        errors.append(f"Failed to read indicator history CSV: {exc}")

    if stock_details_path_text.strip():
        try:
            stock_details_df = _prepare_stock_details_df(_read_csv_cached(str(_resolve_path(stock_details_path_text))))
        except FileNotFoundError:
            warnings.append(f"Stock details CSV not found: {stock_details_path_text}")
        except Exception as exc:
            warnings.append(f"Failed to read stock details CSV: {exc}")

    if errors:
        validation = type("ValidationStub", (), {"ok": False, "errors": errors, "warnings": warnings})()
        return LoadedData(None, None, None, None, validation)

    validation = combine_validation(indicator_history_df, stock_details_df)
    validation.stock_details.warnings.extend(warnings)
    return LoadedData(
        indicator_history_df,
        stock_details_df,
        indicator_history_df,
        stock_details_df,
        validation,
    )


def apply_global_date_filter(
    indicator_history_df: pd.DataFrame | None,
    stock_details_df: pd.DataFrame | None,
    date_range: tuple[pd.Timestamp, pd.Timestamp] | None,
) -> tuple[pd.DataFrame | None, pd.DataFrame | None]:
    if date_range is None:
        return indicator_history_df, stock_details_df
    start_date, end_date = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
    indicator_filtered = None if indicator_history_df is None else indicator_history_df[(indicator_history_df["date"] >= start_date) & (indicator_history_df["date"] <= end_date)].copy()
    stock_filtered = None if stock_details_df is None else stock_details_df[(stock_details_df["date"] >= start_date) & (stock_details_df["date"] <= end_date)].copy()
    return indicator_filtered, stock_filtered


def available_date_bounds(indicator_history_df: pd.DataFrame | None, stock_details_df: pd.DataFrame | None) -> tuple[pd.Timestamp | None, pd.Timestamp | None]:
    candidates = []
    for frame in [indicator_history_df, stock_details_df]:
        if frame is not None and not frame.empty and "date" in frame.columns:
            candidates.append((pd.Timestamp(frame["date"].min()), pd.Timestamp(frame["date"].max())))
    if not candidates:
        return None, None
    return min(item[0] for item in candidates), max(item[1] for item in candidates)
