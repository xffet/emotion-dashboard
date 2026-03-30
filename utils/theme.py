from __future__ import annotations

import streamlit as st


def inject_theme() -> None:
    st.markdown(
        """
        <style>
        :root {
            --bg-top: #070b18;
            --bg-bottom: #0e1430;
            --panel: rgba(18, 24, 52, 0.86);
            --panel-strong: rgba(16, 22, 48, 0.96);
            --line: rgba(130, 150, 255, 0.22);
            --text: #f7f9ff;
            --muted: #c0c9e6;
            --blue: #7da5ff;
            --violet: #a68cff;
            --cyan: #7cf3ff;
        }

        .stApp {
            background:
                radial-gradient(circle at 0% 0%, rgba(124, 243, 255, 0.10), transparent 24%),
                radial-gradient(circle at 100% 0%, rgba(166, 140, 255, 0.16), transparent 28%),
                linear-gradient(180deg, var(--bg-top) 0%, var(--bg-bottom) 100%);
            color: var(--text);
        }

        .block-container {
            padding-top: 1rem;
            padding-bottom: 1.4rem;
            max-width: 1340px;
        }

        section[data-testid="stSidebar"] {
            background:
                radial-gradient(circle at top, rgba(124, 243, 255, 0.08), transparent 20%),
                linear-gradient(180deg, rgba(7, 11, 24, 0.98) 0%, rgba(10, 14, 28, 0.98) 100%);
            border-right: 1px solid var(--line);
        }

        section[data-testid="stSidebar"] .block-container {
            padding-top: 1rem;
            padding-bottom: 1rem;
        }

        h1, h2, h3, label, p, span, div {
            color: var(--text);
        }

        .dashboard-hero {
            padding: 1.05rem 1.15rem;
            border: 1px solid rgba(124, 243, 255, 0.16);
            background: linear-gradient(135deg, rgba(18, 28, 62, 0.96) 0%, rgba(52, 34, 104, 0.92) 100%);
            border-radius: 22px;
            margin-bottom: 0.85rem;
            box-shadow: 0 18px 46px rgba(2, 6, 18, 0.40);
        }

        .dashboard-hero h1 {
            margin: 0;
            font-size: 2.3rem;
            line-height: 1.04;
            color: #ffffff;
            letter-spacing: -0.04em;
        }

        .dashboard-hero p {
            margin: 0.42rem 0 0 0;
            color: var(--muted);
            font-size: 0.98rem;
        }

        .info-chip-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.4rem;
            margin-top: 0.75rem;
        }

        .info-chip {
            background: rgba(125, 165, 255, 0.11);
            border: 1px solid rgba(125, 165, 255, 0.15);
            color: #edf2ff;
            border-radius: 999px;
            padding: 0.22rem 0.6rem;
            font-size: 0.78rem;
        }

        .section-kicker {
            font-size: 0.74rem;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: var(--cyan);
            margin-bottom: 0.22rem;
            font-weight: 700;
        }

        .section-title {
            font-size: 1.02rem;
            font-weight: 700;
            color: #ffffff;
            margin-bottom: 0.55rem;
        }

        .mini-card {
            background: linear-gradient(180deg, rgba(20, 29, 62, 0.96) 0%, rgba(15, 21, 45, 0.96) 100%);
            border: 1px solid var(--line);
            border-radius: 16px;
            padding: 0.9rem 1rem;
            min-height: 104px;
            box-shadow: 0 12px 28px rgba(4, 8, 22, 0.26);
        }

        .mini-label {
            font-size: 0.75rem;
            color: var(--muted);
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-bottom: 0.32rem;
        }

        .mini-value {
            font-size: 1.35rem;
            font-weight: 700;
            color: #ffffff;
            line-height: 1.1;
        }

        .mini-note {
            margin-top: 0.3rem;
            font-size: 0.84rem;
            color: var(--muted);
        }

        div[data-testid="stDataFrame"] {
            border: 1px solid var(--line);
            border-radius: 16px;
            overflow: hidden;
            background: var(--panel-strong);
        }

        div[data-baseweb="select"] > div,
        div[data-testid="stDateInput"] > div,
        div[data-testid="stTextInput"] > div,
        div[data-testid="stExpander"] {
            background: rgba(16, 22, 48, 0.98);
            border: 1px solid var(--line);
            border-radius: 14px;
            color: var(--text);
        }

        .stButton > button {
            border-radius: 12px;
            border: 1px solid rgba(124, 243, 255, 0.16);
            background: linear-gradient(180deg, rgba(31, 43, 88, 0.98) 0%, rgba(20, 28, 58, 0.98) 100%);
            color: #ffffff;
            font-weight: 600;
        }

        .stButton > button:hover {
            border-color: rgba(124, 243, 255, 0.34);
            box-shadow: 0 0 0 1px rgba(124, 243, 255, 0.08), 0 0 24px rgba(124, 243, 255, 0.08);
        }

        .stMultiSelect [data-baseweb="tag"] {
            background: rgba(125, 165, 255, 0.14);
        }

        [data-testid="stMarkdownContainer"] code {
            color: #ebf0ff;
            background: rgba(125, 165, 255, 0.12);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero(title: str, subtitle: str = "", chips: list[str] | None = None) -> None:
    chips_html = ""
    if chips:
        chips_html = '<div class="info-chip-row">' + "".join(f'<span class="info-chip">{chip}</span>' for chip in chips) + "</div>"
    subtitle_html = f"<p>{subtitle}</p>" if subtitle else ""
    st.markdown(
        f"""
        <div class="dashboard-hero">
            <h1>{title}</h1>
            {subtitle_html}
            {chips_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(label: str, title: str) -> None:
    st.markdown(
        f"""
        <div class="section-kicker">{label}</div>
        <div class="section-title">{title}</div>
        """,
        unsafe_allow_html=True,
    )


def render_metric_strip(items: list[tuple[str, str, str | None]]) -> None:
    columns = st.columns(len(items))
    for column, (label, value, note) in zip(columns, items):
        with column:
            note_html = f'<div class="mini-note">{note}</div>' if note else ""
            st.markdown(
                f"""
                <div class="mini-card">
                    <div class="mini-label">{label}</div>
                    <div class="mini-value">{value}</div>
                    {note_html}
                </div>
                """,
                unsafe_allow_html=True,
            )
