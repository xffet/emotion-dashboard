from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.evidence import INDICATOR_CATALOG
from utils.plotting import build_histogram, build_indicator_line_chart, relabel_columns
from utils.state import get_selected_indicator, safe_switch_page, set_selected_date, set_selected_indicator
from utils.ui import render_debug_panel, render_sidebar, show_validation_messages

st.set_page_config(page_title="情绪细节看板 - 单指标研究", layout="wide")
state = render_sidebar()
show_validation_messages(state)
render_debug_panel(state)

indicator_history_df = state.filtered_indicator_history_df

st.title("情绪细节看板 - 单指标研究")
st.caption("读取预计算好的关键指标历史，适合后续云端部署。")

if indicator_history_df is None or indicator_history_df.empty:
    st.info("当前日期范围内没有可展示的关键指标历史。")
    st.stop()

indicator_ids = indicator_history_df["indicator_id"].dropna().unique().tolist()
default_indicator = get_selected_indicator() if get_selected_indicator() in indicator_ids else indicator_ids[0]
col1, col2 = st.columns([2, 2])
with col1:
    selected_indicator = st.selectbox("关键指标", options=indicator_ids, index=indicator_ids.index(default_indicator), format_func=lambda indicator_id: INDICATOR_CATALOG[indicator_id]["label"])
with col2:
    min_date = indicator_history_df["date"].min().date()
    max_date = indicator_history_df["date"].max().date()
    selected_range = st.date_input("日期范围", value=(min_date, max_date), min_value=min_date, max_value=max_date)
set_selected_indicator(selected_indicator)

indicator_df = indicator_history_df[indicator_history_df["indicator_id"] == selected_indicator].copy().sort_values("date")
if isinstance(selected_range, tuple) and len(selected_range) == 2:
    start_date = pd.Timestamp(selected_range[0])
    end_date = pd.Timestamp(selected_range[1])
    indicator_df = indicator_df[(indicator_df["date"] >= start_date) & (indicator_df["date"] <= end_date)].copy()

meta = INDICATOR_CATALOG[selected_indicator]
st.markdown(f"**指标名称**：{meta['label']}")
st.markdown(f"**计算方式**：{meta['formula']}")
st.markdown(f"**指标说明**：{meta['description']}")

st.subheader("指标历史")
st.plotly_chart(build_indicator_line_chart(indicator_df, f"{meta['label']} - 历史走势"), use_container_width=True)

st.subheader("分布")
st.plotly_chart(build_histogram(indicator_df, f"{meta['label']} - 原始值分布"), use_container_width=True)

st.subheader("统计摘要")
series = indicator_df["value"]
stats_df = pd.DataFrame([
    {
        "统计项": "原始值",
        "样本数": int(series.notna().sum()),
        "均值": series.mean(),
        "中位数": series.median(),
        "标准差": series.std(),
        "最小值": series.min(),
        "最大值": series.max(),
        "缺失占比": float(series.isna().mean()),
    }
])
st.dataframe(stats_df, use_container_width=True, hide_index=True)

extreme_col1, extreme_col2 = st.columns(2)
with extreme_col1:
    st.markdown("**最高的 5 个日期**")
    highest_df = indicator_df.sort_values("value", ascending=False).head(5)[["date", "display_value"]].copy()
    highest_df["date"] = highest_df["date"].dt.strftime("%Y-%m-%d")
    st.dataframe(relabel_columns(highest_df), use_container_width=True, hide_index=True)
with extreme_col2:
    st.markdown("**最低的 5 个日期**")
    lowest_df = indicator_df.sort_values("value", ascending=True).head(5)[["date", "display_value"]].copy()
    lowest_df["date"] = lowest_df["date"].dt.strftime("%Y-%m-%d")
    st.dataframe(relabel_columns(lowest_df), use_container_width=True, hide_index=True)

jump_date = st.selectbox("跳转到当日详情", options=indicator_df["date"].tolist(), format_func=lambda value: pd.Timestamp(value).strftime("%Y-%m-%d"))
if st.button("打开这个日期"):
    set_selected_date(pd.Timestamp(jump_date))
    safe_switch_page("pages/2_Daily_Detail.py")
