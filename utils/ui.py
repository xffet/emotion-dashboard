from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
import streamlit as st

from utils.data_loader import apply_global_date_filter, available_date_bounds, load_dashboard_data
from utils.state import DashboardState, get_debug_mode, get_global_date_range, initialize_state, set_debug_mode, set_global_date_range


@dataclass
class SidebarResult(DashboardState):
    pass


def render_sidebar() -> SidebarResult:
    initialize_state()
    with st.sidebar:
        st.header("全局设置")
        st.caption("这里统一控制预计算历史文件、股票明细路径、日期范围和调试开关。")
        indicator_history_path = st.text_input("关键指标历史 CSV 路径", value=st.session_state["indicator_history_csv_path"])
        stock_details_path = st.text_input("股票明细 CSV 路径（样本下钻可选）", value=st.session_state["stock_details_csv_path"])
        debug_mode = st.toggle("调试模式", value=get_debug_mode())
        reload_clicked = st.button("重新加载数据", use_container_width=True)

        if reload_clicked:
            load_dashboard_data.clear()

        st.session_state["indicator_history_csv_path"] = indicator_history_path
        st.session_state["stock_details_csv_path"] = stock_details_path
        set_debug_mode(debug_mode)

        loaded = load_dashboard_data(indicator_history_path, stock_details_path)
        min_date, max_date = available_date_bounds(loaded.indicator_history_df, loaded.stock_details_df)

        if min_date is not None and max_date is not None:
            current_range = get_global_date_range()
            default_range = current_range if current_range is not None else (min_date, max_date)
            selected_range = st.date_input(
                "全局日期范围",
                value=(default_range[0].date(), default_range[1].date()),
                min_value=min_date.date(),
                max_value=max_date.date(),
            )
            if isinstance(selected_range, tuple) and len(selected_range) == 2:
                start_date = pd.Timestamp(selected_range[0])
                end_date = pd.Timestamp(selected_range[1])
                set_global_date_range(start_date, end_date)
                filtered_indicator_history_df, filtered_stock_details_df = apply_global_date_filter(
                    loaded.indicator_history_df,
                    loaded.stock_details_df,
                    (start_date, end_date),
                )
            else:
                filtered_indicator_history_df, filtered_stock_details_df = loaded.indicator_history_df, loaded.stock_details_df
        else:
            filtered_indicator_history_df, filtered_stock_details_df = loaded.indicator_history_df, loaded.stock_details_df

    return SidebarResult(
        indicator_history_df=loaded.indicator_history_df,
        stock_details_df=loaded.stock_details_df,
        filtered_indicator_history_df=filtered_indicator_history_df,
        filtered_stock_details_df=filtered_stock_details_df,
        indicator_history_path=indicator_history_path,
        stock_details_path=stock_details_path,
        debug_mode=debug_mode,
        validation=loaded.validation,
    )


def show_validation_messages(state: DashboardState) -> None:
    validation = state.validation
    if validation is None:
        return
    for error in getattr(validation, "errors", []):
        st.error(error)
    for warning in getattr(validation, "warnings", []):
        st.warning(warning)
    if not getattr(validation, "ok", False):
        st.stop()


def render_debug_panel(state: DashboardState) -> None:
    if not state.debug_mode:
        return
    with st.expander("调试数据快照", expanded=False):
        st.write("关键指标历史表形状", None if state.filtered_indicator_history_df is None else state.filtered_indicator_history_df.shape)
        st.write("股票明细表形状", None if state.filtered_stock_details_df is None else state.filtered_stock_details_df.shape)
        if state.filtered_indicator_history_df is not None:
            st.dataframe(state.filtered_indicator_history_df.head(5), use_container_width=True)
        if state.filtered_stock_details_df is not None:
            st.dataframe(state.filtered_stock_details_df.head(5), use_container_width=True)
