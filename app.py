from __future__ import annotations

import streamlit as st

from utils.ui import render_sidebar, show_validation_messages

st.set_page_config(
    page_title="情绪细节看板",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

state = render_sidebar()
show_validation_messages(state)

st.title("情绪细节看板")
st.caption("预计算关键指标历史 + 股票明细下钻，适合后续做轻量线上部署。")

st.markdown(
    """
这个版本的看板使用两层数据：

- `关键指标历史`：预计算好的 8 个指标日度序列，保证页面响应更快
- `股票明细`：只在当日详情里用于样本下钻，保证口径可追溯
"""
)

col1, col2, col3 = st.columns(3)
with col1:
    st.info("先从 `总览` 开始，快速定位想研究的日期和指标。")
with col2:
    st.info("在 `当日详情` 里看当天值、历史走势和构成样本。")
with col3:
    st.info("在 `单指标研究` 里看某个指标的全历史和极值日期。")

if state.filtered_indicator_history_df is not None and not state.filtered_indicator_history_df.empty:
    st.subheader("当前数据范围")
    snap_col1, snap_col2, snap_col3 = st.columns(3)
    with snap_col1:
        st.metric("交易日数量", int(state.filtered_indicator_history_df["date"].nunique()))
    with snap_col2:
        min_date = state.filtered_indicator_history_df["date"].min()
        st.metric("起始日期", min_date.strftime("%Y-%m-%d") if min_date is not None else "-")
    with snap_col3:
        max_date = state.filtered_indicator_history_df["date"].max()
        st.metric("结束日期", max_date.strftime("%Y-%m-%d") if max_date is not None else "-")
