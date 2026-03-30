from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd
import streamlit as st

DEFAULT_INDICATOR_HISTORY_PATH = "./data/dashboard_indicator_history.csv"
DEFAULT_STOCK_DETAILS_PATH = "./data/dashboard_stock_evidence.csv"
DEFAULT_FEATURE = "A1_breadth_ratio"
DEFAULT_MINI_HISTORY_WINDOW = "120D"


@dataclass
class DashboardState:
    indicator_history_df: pd.DataFrame | None
    stock_details_df: pd.DataFrame | None
    filtered_indicator_history_df: pd.DataFrame | None
    filtered_stock_details_df: pd.DataFrame | None
    indicator_history_path: str
    stock_details_path: str
    debug_mode: bool
    validation: Any


def initialize_state() -> None:
    defaults = {
        "indicator_history_csv_path": DEFAULT_INDICATOR_HISTORY_PATH,
        "stock_details_csv_path": DEFAULT_STOCK_DETAILS_PATH,
        "selected_date": None,
        "selected_feature": DEFAULT_FEATURE,
        "selected_indicator": "broken_reseal_rate",
        "global_date_range": None,
        "debug_mode": False,
        "feature_history_window": DEFAULT_MINI_HISTORY_WINDOW,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def set_selected_date(date_value: pd.Timestamp | None) -> None:
    st.session_state["selected_date"] = None if date_value is None else pd.Timestamp(date_value)


def get_selected_date() -> pd.Timestamp | None:
    value = st.session_state.get("selected_date")
    if value is None:
        return None
    return pd.Timestamp(value)


def set_selected_feature(feature_name: str) -> None:
    st.session_state["selected_feature"] = feature_name


def get_selected_feature() -> str:
    return st.session_state.get("selected_feature", DEFAULT_FEATURE)


def set_selected_indicator(indicator_id: str) -> None:
    st.session_state["selected_indicator"] = indicator_id


def get_selected_indicator() -> str:
    return st.session_state.get("selected_indicator", "broken_reseal_rate")


def set_global_date_range(start_date: pd.Timestamp, end_date: pd.Timestamp) -> None:
    st.session_state["global_date_range"] = (pd.Timestamp(start_date), pd.Timestamp(end_date))


def get_global_date_range() -> tuple[pd.Timestamp, pd.Timestamp] | None:
    return st.session_state.get("global_date_range")


def set_debug_mode(enabled: bool) -> None:
    st.session_state["debug_mode"] = bool(enabled)


def get_debug_mode() -> bool:
    return bool(st.session_state.get("debug_mode", False))


def safe_switch_page(page_path: str) -> None:
    try:
        st.switch_page(page_path)
    except Exception:
        st.info(f"Selected state saved. Open `{page_path}` from the page navigation if auto-switch is unavailable.")

