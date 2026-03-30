from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.evidence import INDICATOR_CATALOG, build_indicator_evidence
from utils.plotting import build_indicator_line_chart, relabel_columns
from utils.state import get_selected_date, get_selected_indicator, safe_switch_page, set_selected_date, set_selected_indicator
from utils.ui import render_debug_panel, render_sidebar, show_validation_messages

st.set_page_config(page_title="情绪细节看板 - 当日详情", layout="wide")
state = render_sidebar()
show_validation_messages(state)
render_debug_panel(state)

indicator_history_df = state.filtered_indicator_history_df
stock_df = state.filtered_stock_details_df

st.title("情绪细节看板 - 当日详情")
st.caption("当日值和历史曲线读取预计算历史，样本明细按需读取股票明细。")

if indicator_history_df is None or indicator_history_df.empty:
    st.info("当前日期范围内没有可展示的关键指标历史。")
    st.stop()

available_dates = sorted(indicator_history_df["date"].dropna().unique().tolist())
selected_date = get_selected_date()
if selected_date is None or selected_date not in set(available_dates):
    selected_date = available_dates[-1]
    set_selected_date(selected_date)

selected_index = available_dates.index(pd.Timestamp(selected_date))
nav1, nav2, nav3 = st.columns([2, 1, 1])
with nav1:
    date_input = st.selectbox("日期", options=available_dates, index=selected_index, format_func=lambda value: pd.Timestamp(value).strftime("%Y-%m-%d"))
with nav2:
    st.write("")
    st.write("")
    if st.button("上一天", use_container_width=True) and selected_index > 0:
        date_input = available_dates[selected_index - 1]
with nav3:
    st.write("")
    st.write("")
    if st.button("下一天", use_container_width=True) and selected_index < len(available_dates) - 1:
        date_input = available_dates[selected_index + 1]

selected_date = pd.Timestamp(date_input)
set_selected_date(selected_date)
indicator_day_df = indicator_history_df[indicator_history_df["date"] == selected_date].copy()
stock_day_df = None if stock_df is None else stock_df[stock_df["date"] == selected_date].copy()

st.subheader("当日关键指标总表")
display_df = indicator_day_df[["indicator_name", "display_value", "formula", "description", "sample_count"]].copy()
st.dataframe(relabel_columns(display_df), use_container_width=True, hide_index=True)

indicator_ids = indicator_day_df["indicator_id"].tolist()
selected_indicator = st.selectbox(
    "选择一个关键指标",
    options=indicator_ids,
    index=indicator_ids.index(get_selected_indicator()) if get_selected_indicator() in indicator_ids else 0,
    format_func=lambda indicator_id: INDICATOR_CATALOG[indicator_id]["label"],
)
set_selected_indicator(selected_indicator)
indicator_meta = INDICATOR_CATALOG[selected_indicator]
indicator_series_df = indicator_history_df[indicator_history_df["indicator_id"] == selected_indicator].copy().sort_values("date")

st.plotly_chart(build_indicator_line_chart(indicator_series_df, f"{indicator_meta['label']} - 历史走势"), use_container_width=True)
st.markdown(f"**指标名称**：{indicator_meta['label']}")
st.markdown(f"**计算方式**：{indicator_meta['formula']}")
st.markdown(f"**指标说明**：{indicator_meta['description']}")

if stock_day_df is None or stock_day_df.empty:
    st.info("当前未加载股票明细，暂时无法展示样本下钻。")
else:
    evidence_df = build_indicator_evidence(stock_day_df, selected_indicator)
    if evidence_df.empty:
        st.info("这一天该指标没有可展开的样本。")
    else:
        st.subheader("构成样本明细")
        st.dataframe(evidence_df, use_container_width=True, hide_index=True)

if st.button("打开单指标研究页"):
    safe_switch_page("pages/3_Feature_Explorer.py")
