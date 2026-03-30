from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.plotting import build_indicator_heatmap, relabel_columns
from utils.state import safe_switch_page, set_selected_date
from utils.ui import render_debug_panel, render_sidebar, show_validation_messages

st.set_page_config(page_title="情绪细节看板 - 总览", layout="wide")
state = render_sidebar()
show_validation_messages(state)
render_debug_panel(state)

indicator_history_df = state.filtered_indicator_history_df

st.title("情绪细节看板 - 总览")
st.caption("默认读取预计算好的关键指标历史文件，页面响应更快。")

if indicator_history_df is None or indicator_history_df.empty:
    st.info("当前日期范围内没有可展示的关键指标历史。")
    st.stop()

min_date = indicator_history_df["date"].min().date()
max_date = indicator_history_df["date"].max().date()
selected_range = st.date_input("日期范围", value=(min_date, max_date), min_value=min_date, max_value=max_date)
filtered_history = indicator_history_df.copy()
if isinstance(selected_range, tuple) and len(selected_range) == 2:
    start_date = pd.Timestamp(selected_range[0])
    end_date = pd.Timestamp(selected_range[1])
    filtered_history = filtered_history[(filtered_history["date"] >= start_date) & (filtered_history["date"] <= end_date)].copy()

indicator_options = filtered_history["indicator_name"].dropna().unique().tolist()
selected_indicators = st.multiselect("关键指标筛选", options=indicator_options, default=indicator_options)
if selected_indicators:
    filtered_history = filtered_history[filtered_history["indicator_name"].isin(selected_indicators)].copy()

st.subheader("关键指标历史热力图")
st.plotly_chart(build_indicator_heatmap(filtered_history), use_container_width=True)

st.subheader("某一天的关键指标")
selected_day = st.selectbox("查看某一天", options=sorted(filtered_history["date"].unique().tolist()), format_func=lambda value: pd.Timestamp(value).strftime("%Y-%m-%d"))
selected_day_df = filtered_history[filtered_history["date"] == pd.Timestamp(selected_day)].copy()
selected_day_df["date"] = selected_day_df["date"].dt.strftime("%Y-%m-%d")
st.dataframe(relabel_columns(selected_day_df[["date", "indicator_name", "display_value", "formula", "description", "sample_count"]]), use_container_width=True, hide_index=True)

if st.button("打开当日详情", use_container_width=True):
    set_selected_date(pd.Timestamp(selected_day))
    safe_switch_page("pages/2_Daily_Detail.py")
