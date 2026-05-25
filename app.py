import html
import math
import re
from textwrap import dedent
import streamlit as st
import pandas as pd
import numpy as np
import requests
from collections import Counter
from datetime import datetime, timedelta
from fpdf import FPDF

SHIFT_OPTIONS = ["Morning", "Afternoon", "Evening", "Full day"]

st.set_page_config(page_title="OperateIQ", page_icon="⚡", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=DM+Mono:wght@400;500&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; color: #1a1a2e; }
#MainMenu, footer, header { visibility: hidden; }

.stApp { background: #ffffff; }

[data-testid="stSidebar"] {
    background: #f8f9fc !important;
    border-right: 1px solid rgba(0,0,0,0.08);
}

.sidebar-logo {
    padding: 28px 0 20px 0;
    border-bottom: 1px solid rgba(0,0,0,0.08);
    margin-bottom: 24px;
}
.sidebar-logo .name {
    font-size: 1.5rem;
    font-weight: 700;
    color: #1a1a2e;
    letter-spacing: -0.5px;
}
.sidebar-logo .tag {
    font-size: 0.75rem;
    color: rgba(0,0,0,0.45);
    margin-top: 2px;
    font-family: 'DM Mono', monospace;
}
.sidebar-logo .dot {
    display: inline-block;
    width: 8px; height: 8px;
    background: #00b87a;
    border-radius: 50%;
    margin-right: 8px;
    box-shadow: 0 0 6px rgba(0,184,122,0.4);
}

.page-header {
    padding: 32px 0 24px 0;
    border-bottom: 1px solid rgba(0,0,0,0.08);
    margin-bottom: 32px;
}
.page-header h1 {
    font-size: 1.8rem;
    font-weight: 700;
    color: #1a1a2e;
    letter-spacing: -0.5px;
}
.page-header p {
    color: rgba(0,0,0,0.45);
    font-size: 0.88rem;
    margin-top: 4px;
    font-family: 'DM Mono', monospace;
}

.kpi-card {
    background: #ffffff;
    border: 1px solid rgba(0,0,0,0.08);
    border-radius: 16px;
    padding: 22px 24px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, #00b87a, transparent);
}
.kpi-label {
    font-size: 0.7rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: rgba(0,0,0,0.4);
    margin-bottom: 10px;
    font-family: 'DM Mono', monospace;
}
.kpi-value {
    font-size: 2rem;
    font-weight: 700;
    color: #1a1a2e;
    letter-spacing: -1px;
    line-height: 1;
}
.kpi-value.green { color: #00b87a; }
.kpi-value.red   { color: #e63956; }
.kpi-value.yellow { color: #c9a227; }
.kpi-delta {
    font-size: 0.78rem;
    margin-top: 6px;
    font-family: 'DM Mono', monospace;
}
.kpi-delta.up   { color: #00b87a; }
.kpi-delta.down { color: #e63956; }
.kpi-delta.flat { color: rgba(0,0,0,0.4); }

.section-header {
    font-size: 0.7rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 2px;
    color: rgba(0,0,0,0.35);
    margin: 28px 0 14px 0;
    font-family: 'DM Mono', monospace;
}

.data-card {
    background: #ffffff;
    border: 1px solid rgba(0,0,0,0.08);
    border-radius: 16px;
    padding: 20px 24px;
    margin-bottom: 12px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}
.data-card-title {
    font-size: 0.82rem;
    font-weight: 600;
    color: rgba(0,0,0,0.5);
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 14px;
    font-family: 'DM Mono', monospace;
}

.product-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 0;
    border-bottom: 1px solid rgba(0,0,0,0.06);
}
.product-row:last-child { border-bottom: none; }
.product-name { color: #2d2d44; font-size: 0.9rem; font-weight: 500; }
.product-bar-wrap {
    flex: 1;
    margin: 0 16px;
    background: rgba(0,0,0,0.06);
    border-radius: 4px;
    height: 6px;
    overflow: hidden;
}
.product-bar { height: 100%; border-radius: 4px; background: #00b87a; }
.product-val {
    color: #00b87a;
    font-size: 0.88rem;
    font-weight: 600;
    font-family: 'DM Mono', monospace;
    min-width: 60px;
    text-align: right;
}

.day-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 0;
    border-bottom: 1px solid rgba(0,0,0,0.06);
}
.day-row:last-child { border-bottom: none; }
.day-name { color: rgba(0,0,0,0.5); font-size: 0.82rem; font-family: 'DM Mono', monospace; width: 40px; }
.day-bar-wrap {
    flex: 1;
    margin: 0 14px;
    background: rgba(0,0,0,0.06);
    border-radius: 4px;
    height: 8px;
    overflow: hidden;
}
.day-bar { height: 100%; border-radius: 4px; }
.day-val { color: #1a1a2e; font-size: 0.82rem; font-family: 'DM Mono', monospace; min-width: 70px; text-align: right; }

.ai-box {
    background: linear-gradient(135deg, #f0faf6 0%, #ffffff 100%);
    border: 1px solid rgba(0,184,122,0.25);
    border-radius: 16px;
    padding: 22px 24px;
    margin-top: 8px;
}
.ai-box-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 14px;
}
.ai-dot {
    width: 8px; height: 8px;
    background: #00b87a;
    border-radius: 50%;
    box-shadow: 0 0 6px rgba(0,184,122,0.4);
    flex-shrink: 0;
}
.ai-label {
    font-size: 0.7rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 2px;
    color: #00b87a;
    font-family: 'DM Mono', monospace;
}
.ai-text {
    color: rgba(0,0,0,0.75);
    font-size: 0.9rem;
    line-height: 1.7;
}
.ai-bullet {
    color: rgba(0,0,0,0.65);
    font-size: 0.88rem;
    padding: 5px 0;
    border-bottom: 1px solid rgba(0,0,0,0.06);
    line-height: 1.5;
}
.ai-bullet:last-child { border-bottom: none; }
.ai-bullet::before { content: "→ "; color: #00b87a; font-weight: 700; }

.upload-zone {
    background: #f8f9fc;
    border: 1px dashed rgba(0,0,0,0.15);
    border-radius: 16px;
    padding: 40px 24px;
    text-align: center;
    margin-bottom: 24px;
}
.upload-zone h3 { color: #1a1a2e; font-size: 1.1rem; font-weight: 600; margin-bottom: 6px; }
.upload-zone p { color: rgba(0,0,0,0.45); font-size: 0.85rem; font-family: 'DM Mono', monospace; }

.alert-card {
    background: #ffffff;
    border: 1px solid rgba(230,57,86,0.25);
    border-left: 3px solid #e63956;
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 8px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}
.alert-card.warning {
    border-color: rgba(201,162,39,0.35);
    border-left-color: #c9a227;
}
.alert-card.success {
    border-color: rgba(0,184,122,0.3);
    border-left-color: #00b87a;
}
.alert-title { font-size: 0.88rem; font-weight: 600; color: #1a1a2e; }
.alert-desc { font-size: 0.8rem; color: rgba(0,0,0,0.5); margin-top: 2px; font-family: 'DM Mono', monospace; }

.stButton > button {
    background: #00b87a !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    font-size: 0.88rem !important;
    padding: 10px 20px !important;
    font-family: 'DM Sans', sans-serif !important;
    letter-spacing: 0.3px !important;
}
.stButton > button:hover { opacity: 0.88 !important; }

.stTabs [data-baseweb="tab-list"] {
    background: #f3f4f8;
    border: 1px solid rgba(0,0,0,0.08);
    border-radius: 12px;
    padding: 8px 12px;
    gap: 16px;
    width: 100%;
    display: flex !important;
    justify-content: space-between !important;
}
.stTabs [data-baseweb="tab"] {
    flex: 1 1 0 !important;
    justify-content: center !important;
    border-radius: 8px !important;
    color: rgba(0,0,0,0.45) !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    padding: 12px 24px !important;
    margin: 0 !important;
    min-height: 44px;
}
.stTabs [data-baseweb="tab"] p {
    margin: 0 !important;
}
.stTabs [aria-selected="true"] {
    background: #ffffff !important;
    color: #00b87a !important;
    box-shadow: 0 1px 2px rgba(0,0,0,0.06) !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    display: none !important;
}

.stTextInput input, .stNumberInput input, .stSelectbox > div > div {
    background: #ffffff !important;
    border: 1px solid rgba(0,0,0,0.12) !important;
    color: #1a1a2e !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stDataFrame { border-radius: 12px; overflow: hidden; }
hr { border-color: rgba(0,0,0,0.08) !important; }
.stCaption { color: rgba(0,0,0,0.4) !important; font-family: 'DM Mono', monospace !important; }
label, .stSelectbox label, .stTextInput label { color: rgba(0,0,0,0.55) !important; font-size: 0.8rem !important; }
[data-testid="stAlert"] { background: #f0f7ff; color: #1a1a2e; }

.notes-patterns {
    background: #fffbeb;
    border: 1px solid rgba(201,162,39,0.35);
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 16px;
}
.notes-patterns-title {
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: #9a7b0a;
    margin-bottom: 8px;
    font-family: 'DM Mono', monospace;
}
.notes-pattern-chip {
    display: inline-block;
    background: #ffffff;
    border: 1px solid rgba(201,162,39,0.3);
    border-radius: 20px;
    padding: 4px 12px;
    margin: 4px 6px 0 0;
    font-size: 0.82rem;
    color: #5c4a08;
    font-family: 'DM Mono', monospace;
}

.notes-timeline { position: relative; padding-left: 28px; }
.notes-timeline::before {
    content: '';
    position: absolute;
    left: 9px;
    top: 8px;
    bottom: 8px;
    width: 2px;
    background: rgba(0,0,0,0.08);
}
.timeline-item {
    position: relative;
    padding: 0 0 20px 0;
}
.timeline-item:last-child { padding-bottom: 0; }
.timeline-marker {
    position: absolute;
    left: -28px;
    top: 4px;
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: #ffffff;
    border: 2px solid #d0d4e0;
    z-index: 1;
}
.timeline-item.pattern .timeline-marker {
    border-color: #c9a227;
    background: #fffbeb;
    box-shadow: 0 0 0 3px rgba(201,162,39,0.15);
}
.timeline-content {
    background: #ffffff;
    border: 1px solid rgba(0,0,0,0.08);
    border-radius: 12px;
    padding: 14px 16px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}
.timeline-item.pattern .timeline-content {
    border-color: rgba(201,162,39,0.35);
    background: #fffef8;
}
.timeline-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 14px;
    align-items: center;
    margin-bottom: 8px;
    font-family: 'DM Mono', monospace;
    font-size: 0.75rem;
}
.timeline-date { color: #1a1a2e; font-weight: 600; }
.timeline-dow {
    color: rgba(0,0,0,0.45);
    background: #f3f4f8;
    padding: 2px 8px;
    border-radius: 6px;
}
.timeline-stat { color: #00b87a; }
.timeline-note {
    color: #2d2d44;
    font-size: 0.92rem;
    line-height: 1.55;
}
.timeline-note mark {
    background: rgba(0,184,122,0.15);
    color: #007a52;
    padding: 0 3px;
    border-radius: 3px;
}
.notes-empty {
    color: rgba(0,0,0,0.45);
    font-size: 0.88rem;
    padding: 8px 0;
}

.mom-compare {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
}
@media (max-width: 900px) {
    .mom-compare { grid-template-columns: 1fr; }
}
.mom-col {
    background: #ffffff;
    border: 1px solid rgba(0,0,0,0.08);
    border-radius: 16px;
    padding: 20px 22px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}
.mom-col.current {
    border-color: rgba(0,184,122,0.35);
    background: linear-gradient(180deg, #f8fffc 0%, #ffffff 100%);
}
.mom-col-header {
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: rgba(0,0,0,0.4);
    margin-bottom: 16px;
    font-family: 'DM Mono', monospace;
}
.mom-col.current .mom-col-header { color: #00b87a; }
.mom-metric {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    padding: 10px 0;
    border-bottom: 1px solid rgba(0,0,0,0.06);
}
.mom-metric:last-child { border-bottom: none; }
.mom-metric-label { font-size: 0.85rem; color: rgba(0,0,0,0.55); }
.mom-metric-val {
    font-size: 1rem;
    font-weight: 700;
    color: #1a1a2e;
    font-family: 'DM Mono', monospace;
}
.mom-change-row {
    display: flex;
    justify-content: center;
    gap: 24px;
    flex-wrap: wrap;
    margin-top: 14px;
    padding-top: 14px;
    border-top: 1px dashed rgba(0,0,0,0.1);
}
.mom-change-pill {
    font-size: 0.78rem;
    font-family: 'DM Mono', monospace;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 20px;
    background: #f3f4f8;
}
.mom-change-pill.up { color: #00b87a; background: #ecfdf5; }
.mom-change-pill.down { color: #e63956; background: #fef2f4; }

.growth-verdict {
    background: #f0f7ff;
    border: 1px solid rgba(59,130,246,0.2);
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 16px;
    font-size: 0.9rem;
    color: #1a1a2e;
    line-height: 1.55;
}
.growth-metrics {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin-bottom: 16px;
}
@media (max-width: 700px) {
    .growth-metrics { grid-template-columns: 1fr; }
}
.growth-metric-box {
    background: #f8f9fc;
    border-radius: 10px;
    padding: 12px 14px;
    text-align: center;
}
.growth-metric-label {
    font-size: 0.68rem;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: rgba(0,0,0,0.4);
    font-family: 'DM Mono', monospace;
}
.growth-metric-val {
    font-size: 1.25rem;
    font-weight: 700;
    margin-top: 4px;
    font-family: 'DM Mono', monospace;
}
.growth-metric-val.up { color: #00b87a; }
.growth-metric-val.down { color: #e63956; }
.growth-split {
    margin-top: 8px;
}
.growth-split-label {
    font-size: 0.7rem;
    color: rgba(0,0,0,0.45);
    margin-bottom: 6px;
    font-family: 'DM Mono', monospace;
}
.growth-split-bar {
    display: flex;
    height: 10px;
    border-radius: 6px;
    overflow: hidden;
    background: #eef0f5;
}
.growth-split-customers { background: #3b82f6; }
.growth-split-ticket { background: #c9a227; }
.growth-split-legend {
    display: flex;
    gap: 16px;
    margin-top: 8px;
    font-size: 0.75rem;
    font-family: 'DM Mono', monospace;
    color: rgba(0,0,0,0.55);
}
.growth-split-legend span::before {
    content: '';
    display: inline-block;
    width: 8px; height: 8px;
    border-radius: 2px;
    margin-right: 6px;
    vertical-align: middle;
}
.legend-customers::before { background: #3b82f6; }
.legend-ticket::before { background: #c9a227; }

.goal-card { margin-bottom: 20px; }
.goal-header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 12px;
}
.goal-title { font-size: 0.82rem; font-weight: 600; color: rgba(0,0,0,0.5); text-transform: uppercase; letter-spacing: 1px; font-family: 'DM Mono', monospace; }
.goal-amount { font-size: 1.5rem; font-weight: 700; color: #1a1a2e; }
.goal-amount span { color: #00b87a; }
.goal-status {
    font-size: 0.78rem;
    font-weight: 700;
    padding: 4px 12px;
    border-radius: 20px;
    font-family: 'DM Mono', monospace;
}
.goal-status.on-track { background: #ecfdf5; color: #00b87a; }
.goal-status.behind { background: #fef2f4; color: #e63956; }
.goal-progress-wrap {
    background: #eef0f5;
    border-radius: 10px;
    height: 14px;
    overflow: hidden;
    margin-bottom: 10px;
}
.goal-progress-fill {
    height: 100%;
    border-radius: 10px;
    background: linear-gradient(90deg, #00b87a, #3dd9a8);
    transition: width 0.3s;
}
.goal-progress-fill.behind { background: linear-gradient(90deg, #e63956, #ff7b93); }
.goal-pace-line {
    display: flex;
    justify-content: space-between;
    font-size: 0.8rem;
    color: rgba(0,0,0,0.5);
    font-family: 'DM Mono', monospace;
}
.goal-pace-marker {
    position: relative;
    height: 6px;
    background: transparent;
    margin-top: -20px;
    margin-bottom: 14px;
}
.goal-pace-marker span {
    position: absolute;
    top: 0;
    width: 2px;
    height: 14px;
    background: rgba(0,0,0,0.2);
}

.staff-shift-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 0;
    border-bottom: 1px solid rgba(0,0,0,0.06);
}
.staff-shift-row:last-child { border-bottom: none; }
.staff-shift-name { font-weight: 600; color: #1a1a2e; font-size: 0.9rem; }
.staff-shift-meta { font-size: 0.75rem; color: rgba(0,0,0,0.45); font-family: 'DM Mono', monospace; margin-top: 2px; }
.staff-shift-val {
    font-size: 1rem;
    font-weight: 700;
    color: #00b87a;
    font-family: 'DM Mono', monospace;
    text-align: right;
}
.staff-shift-val.muted { color: rgba(0,0,0,0.35); font-size: 0.85rem; }
.staff-best-badge {
    display: inline-block;
    font-size: 0.65rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #00b87a;
    background: #ecfdf5;
    padding: 2px 8px;
    border-radius: 6px;
    margin-left: 8px;
    font-family: 'DM Mono', monospace;
}
</style>
""", unsafe_allow_html=True)

# ── Helpers ───────────────────────────────────────────────────────────────────
def fmt_currency(n):
    if n >= 1_000_000: return f"${n/1_000_000:.1f}M"
    if n >= 1_000: return f"${n/1_000:.1f}K"
    return f"${n:,.0f}"

def fmt_pct(n): return f"{n:+.1f}%"

def pct_change(curr, prev):
    if prev == 0:
        return 100.0 if curr > 0 else 0.0
    return (curr - prev) / prev * 100

def clean_dates_df(df):
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"], errors="coerce")
    return out.dropna(subset=["date"]).sort_values("date")

def date_range_label(frame, fallback="—"):
    dates = frame["date"].dropna()
    if dates.empty:
        return fallback
    dmin, dmax = dates.min(), dates.max()
    if dmin == dmax:
        return dmin.strftime("%b %d, %Y")
    return f"{dmin.strftime('%b %d')} - {dmax.strftime('%b %d')}"

def get_mom_periods(df):
    valid = clean_dates_df(df)
    empty = valid.iloc[0:0]
    if valid.empty:
        return empty, empty, "No data", "No data"

    latest = valid["date"].max()
    this_start = latest.replace(day=1)
    last_end = this_start - pd.Timedelta(days=1)
    last_start = last_end.replace(day=1)
    curr = valid[valid["date"] >= this_start]
    prev = valid[(valid["date"] >= last_start) & (valid["date"] <= last_end)]

    if not prev.empty and not curr.empty:
        return (
            curr.copy(),
            prev.copy(),
            this_start.strftime("%B %Y"),
            last_start.strftime("%B %Y"),
        )

    n = len(valid)
    split = n // 2
    if split == 0:
        return valid.copy(), empty, date_range_label(valid, "Current"), "Prior"
    prev = valid.iloc[:split]
    curr = valid.iloc[split:]
    return curr.copy(), prev.copy(), date_range_label(curr), date_range_label(prev)

def summarize_period(period_df):
    if period_df.empty:
        return {
            "revenue": 0.0,
            "transactions": 0,
            "expenses": 0.0,
            "profit": 0.0,
            "avg_ticket": 0.0,
            "days": 0,
        }
    rev = period_df["revenue"].sum()
    txn = period_df["transactions"].sum()
    exp = period_df["expenses"].sum()
    prof = period_df["profit"].sum()
    ticket = rev / txn if txn > 0 else 0.0
    return {
        "revenue": rev,
        "transactions": int(txn),
        "expenses": exp,
        "profit": prof,
        "avg_ticket": ticket,
        "days": int(period_df["date"].nunique()),
    }

def growth_verdict(rev_pct, txn_pct, ticket_pct):
    if abs(rev_pct) < 1:
        return "Revenue is flat — neither customer count nor average ticket moved much."
    if rev_pct > 0:
        if txn_pct > 1 and ticket_pct <= 1:
            return "You're getting <strong>more customers</strong> — revenue is up while average ticket is flat or down."
        if ticket_pct > 1 and txn_pct <= 1:
            return "You're <strong>charging more per visit</strong> — revenue is up while transaction count is flat or down."
        if txn_pct > 0 and ticket_pct > 0:
            if abs(txn_pct) >= abs(ticket_pct) * 1.25:
                return "Revenue is growing from <strong>both</strong> factors, leaning toward <strong>more customers</strong>."
            if abs(ticket_pct) >= abs(txn_pct) * 1.25:
                return "Revenue is growing from <strong>both</strong> factors, leaning toward <strong>higher prices</strong> (avg ticket)."
            return "Revenue is up from <strong>more customers and higher average ticket</strong> together."
        return "Revenue rose, but the split between customers and ticket size is mixed — check the chart below."
    if txn_pct < 0 and ticket_pct < 0:
        return "Revenue is down because you have <strong>fewer customers and a lower average ticket</strong>."
    if txn_pct < 0:
        return "Revenue is down mainly from <strong>fewer customers</strong>, even if ticket size held up."
    if ticket_pct < 0:
        return "Revenue is down mainly from a <strong>lower average ticket</strong>, even if customer count held up."
    return "Revenue declined — review both customer count and pricing."

def growth_attribution(prev_s, curr_s):
    rev_pct = pct_change(curr_s["revenue"], prev_s["revenue"])
    txn_pct = pct_change(curr_s["transactions"], prev_s["transactions"])
    ticket_pct = pct_change(curr_s["avg_ticket"], prev_s["avg_ticket"])
    txn_share = ticket_share = 50.0
    if prev_s["revenue"] > 0 and curr_s["revenue"] != prev_s["revenue"]:
        r = curr_s["revenue"] / prev_s["revenue"]
        t_ratio = (curr_s["transactions"] / prev_s["transactions"]) if prev_s["transactions"] else 1.0
        tk_ratio = (curr_s["avg_ticket"] / prev_s["avg_ticket"]) if prev_s["avg_ticket"] else 1.0
        log_r = math.log(r) if r > 0 else 0
        if abs(log_r) > 1e-9:
            txn_share = max(0, min(100, math.log(t_ratio) / log_r * 100))
            ticket_share = 100 - txn_share
    return {
        "rev_pct": rev_pct,
        "txn_pct": txn_pct,
        "ticket_pct": ticket_pct,
        "txn_share": txn_share,
        "ticket_share": ticket_share,
        "verdict": growth_verdict(rev_pct, txn_pct, ticket_pct),
    }

def html_block(content):
    return dedent(content).strip()

def verdict_plain(text):
    return re.sub(r"</?strong>", "", text)

def show_growth_attribution(growth):
    st.markdown('<div class="section-header">Customers vs revenue</div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(verdict_plain(growth["verdict"]))
        c1, c2, c3 = st.columns(3)
        for col, label, key in zip(
            (c1, c2, c3),
            ("Revenue", "Customers", "Avg ticket"),
            ("rev_pct", "txn_pct", "ticket_pct"),
        ):
            with col:
                st.metric(label, fmt_pct(growth[key]))
        st.caption("What drove revenue change (estimated split)")
        txn_w = max(0.0, min(100.0, growth["txn_share"]))
        tk_w = 100.0 - txn_w
        split_left, split_right = st.columns([max(1, int(txn_w)), max(1, int(tk_w))])
        with split_left:
            st.progress(txn_w / 100.0)
            st.caption(f"More customers · {txn_w:.0f}%")
        with split_right:
            st.progress(tk_w / 100.0)
            st.caption(f"Higher avg ticket · {tk_w:.0f}%")

def show_mom_compare(prev_label, curr_label, prev_s, curr_s, growth):
    st.markdown('<div class="section-header">Month over month</div>', unsafe_allow_html=True)
    metrics = [
        ("Revenue", fmt_currency, "revenue"),
        ("Customers", lambda x: f"{x:,}", "transactions"),
        ("Avg ticket", fmt_currency, "avg_ticket"),
        ("Net profit", fmt_currency, "profit"),
        ("Expenses", fmt_currency, "expenses"),
    ]
    with st.container(border=True):
        prev_col, curr_col = st.columns(2)
        with prev_col:
            st.markdown(f"**{prev_label}** · {prev_s['days']} days")
            for label, fmt_fn, key in metrics:
                st.markdown(f"{label}: **{fmt_fn(prev_s[key])}**")
        with curr_col:
            st.markdown(f"**{curr_label}** · {curr_s['days']} days")
            for label, fmt_fn, key in metrics:
                st.markdown(f"{label}: **{fmt_fn(curr_s[key])}**")
        st.divider()
        ch1, ch2, ch3 = st.columns(3)
        for col, label, key in zip(
            (ch1, ch2, ch3),
            ("Revenue", "Customers", "Avg ticket"),
            ("rev_pct", "txn_pct", "ticket_pct"),
        ):
            with col:
                st.metric(f"{label} change", fmt_pct(growth[key]))

def ensure_shift_column(df):
    if "shift" not in df.columns:
        df["shift"] = "Full day"
    else:
        df["shift"] = df["shift"].fillna("Full day").replace("", "Full day").astype(str)
    return df

def month_goal_stats(df, target):
    valid = clean_dates_df(df)
    if valid.empty:
        today = pd.Timestamp(datetime.today())
        latest = today
    else:
        latest = valid["date"].max()
    month_start = latest.replace(day=1)
    days_in_month = (month_start + pd.offsets.MonthEnd(0)).day
    day_of_month = latest.day
    source = valid if not valid.empty else df
    mtd_rev = source[source["date"] >= month_start]["revenue"].sum()
    pct_goal = min(100.0, mtd_rev / target * 100) if target > 0 else 0.0
    pace_pct = day_of_month / days_in_month * 100
    on_track = pct_goal >= pace_pct * 0.92 if target > 0 else True
    remaining = max(0.0, target - mtd_rev)
    days_left = max(1, days_in_month - day_of_month)
    daily_needed = remaining / days_left if remaining > 0 else 0.0
    return {
        "month_label": month_start.strftime("%B %Y"),
        "mtd_rev": mtd_rev,
        "target": target,
        "pct_goal": pct_goal,
        "pace_pct": pace_pct,
        "on_track": on_track,
        "remaining": remaining,
        "daily_needed": daily_needed,
        "day_of_month": day_of_month,
        "days_in_month": days_in_month,
    }

def show_monthly_goal(goal):
    status_txt = "On track" if goal["on_track"] else "Behind pace"
    with st.container(border=True):
        st.markdown(f"**Monthly goal · {goal['month_label']}**")
        h1, h2 = st.columns([3, 1])
        with h1:
            st.markdown(f"### {fmt_currency(goal['mtd_rev'])} / {fmt_currency(goal['target'])}")
        with h2:
            st.markdown(f"**{status_txt}**")
        st.progress(min(1.0, goal["pct_goal"] / 100.0))
        p1, p2 = st.columns(2)
        with p1:
            st.caption(f"{goal['pct_goal']:.0f}% of monthly target")
            st.caption(f"{fmt_currency(goal['remaining'])} left to goal")
        with p2:
            st.caption(f"Day {goal['day_of_month']} of {goal['days_in_month']} ({goal['pace_pct']:.0f}% of month elapsed)")
            st.caption(f"Need {fmt_currency(goal['daily_needed'])}/day to hit target")

def staff_performance_stats(df):
    staff_df = df[df["staff_hours"] > 0].copy()
    if staff_df.empty:
        return None
    staff_df["rev_per_hour"] = staff_df["revenue"] / staff_df["staff_hours"]
    overall = staff_df["revenue"].sum() / staff_df["staff_hours"].sum()
    by_shift = (
        staff_df.groupby("shift", as_index=False)
        .agg(revenue=("revenue", "sum"), staff_hours=("staff_hours", "sum"), days=("date", "nunique"))
    )
    by_shift["rev_per_hour"] = by_shift["revenue"] / by_shift["staff_hours"]
    by_shift = by_shift.sort_values("rev_per_hour", ascending=False)
    return {"overall": overall, "by_shift": by_shift, "daily": staff_df}

def show_staff_performance(staff):
    st.markdown('<div class="section-header">Staff performance</div>', unsafe_allow_html=True)
    with st.container(border=True):
        if staff is None:
            st.caption("Log staff hours and shift when entering data to see revenue per hour.")
            return
        st.metric("All shifts (blended)", f"{fmt_currency(staff['overall'])}/hr")
        best_shift = staff["by_shift"].iloc[0]["shift"] if not staff["by_shift"].empty else ""
        for _, row in staff["by_shift"].iterrows():
            label = str(row["shift"])
            if label == best_shift:
                label += " · most profitable"
            st.metric(
                label,
                f"{fmt_currency(row['rev_per_hour'])}/hr",
                help=f"{int(row['days'])} days · {row['staff_hours']:.1f} staff hrs · {fmt_currency(row['revenue'])} revenue",
            )

def get_weekly_windows(df):
    valid = clean_dates_df(df)
    if valid.empty:
        end = pd.Timestamp(datetime.today()).normalize()
        return valid, valid, end, end
    end = pd.Timestamp(valid["date"].max()).normalize()
    week_start = end - timedelta(days=6)
    prev_start = week_start - timedelta(days=7)
    week_df = valid[valid["date"] >= week_start].copy()
    prev_df = valid[(valid["date"] >= prev_start) & (valid["date"] < week_start)].copy()
    return week_df, prev_df, week_start, end

def pdf_safe(text):
    text = str(text)
    for src, dst in (
        ("\u2013", "-"),
        ("\u2014", "-"),
        ("\u00b7", " | "),
        ("\u2018", "'"),
        ("\u2019", "'"),
        ("\u201c", '"'),
        ("\u201d", '"'),
    ):
        text = text.replace(src, dst)
    return text.encode("latin-1", errors="replace").decode("latin-1")

def build_weekly_report_pdf(
    business_name,
    business_type,
    week_df,
    prev_df,
    week_start,
    week_end,
    week_stats,
    prev_stats,
    goal,
    staff,
    growth,
    top_products,
):
    pdf = FPDF()
    pdf.set_margins(18, 18, 18)
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()
    content_w = pdf.epw

    def heading(text, size=14):
        pdf.set_font("Helvetica", "B", size)
        pdf.multi_cell(content_w, 7, pdf_safe(text), new_x="LMARGIN", new_y="NEXT")

    def line(text, size=10):
        pdf.set_font("Helvetica", size=size)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(content_w, 5, pdf_safe(text), new_x="LMARGIN", new_y="NEXT")

    heading("OperateIQ Weekly Report", 16)
    line(f"{business_name} | {business_type or 'Business'}", 11)
    line(
        f"Week of {week_start.strftime('%b %d')} - {week_end.strftime('%b %d, %Y')} | "
        f"Generated {datetime.now().strftime('%b %d, %Y')}",
        9,
    )
    pdf.ln(4)

    heading("Week at a glance", 12)
    line(f"Revenue: {fmt_currency(week_stats['revenue'])}", 10)
    line(f"Net profit: {fmt_currency(week_stats['profit'])}", 10)
    line(f"Expenses: {fmt_currency(week_stats['expenses'])}", 10)
    line(f"Customers (transactions): {week_stats['transactions']:,}", 10)
    line(f"Avg ticket: {fmt_currency(week_stats['avg_ticket'])}", 10)
    if prev_stats["revenue"] > 0:
        chg = pct_change(week_stats["revenue"], prev_stats["revenue"])
        line(f"vs prior week: {fmt_pct(chg)} revenue", 10)
    pdf.ln(2)

    if goal and goal["target"] > 0:
        heading("Monthly goal progress", 12)
        line(
            f"{goal['month_label']}: {fmt_currency(goal['mtd_rev'])} of {fmt_currency(goal['target'])} "
            f"({goal['pct_goal']:.0f}%) - {'On track' if goal['on_track'] else 'Behind pace'}",
            10,
        )
        line(f"Still needed: {fmt_currency(goal['remaining'])} ({fmt_currency(goal['daily_needed'])}/day)", 10)
        pdf.ln(2)

    heading("Month over month", 12)
    line(f"Revenue change: {fmt_pct(growth['rev_pct'])}", 10)
    line(f"Customers change: {fmt_pct(growth['txn_pct'])}", 10)
    line(f"Avg ticket change: {fmt_pct(growth['ticket_pct'])}", 10)
    pdf.ln(2)

    if staff:
        heading("Staff performance", 12)
        line(f"Overall: {fmt_currency(staff['overall'])}/staff hour", 10)
        for _, row in staff["by_shift"].iterrows():
            line(
                f"  {row['shift']}: {fmt_currency(row['rev_per_hour'])}/hr "
                f"({row['staff_hours']:.1f} hrs, {fmt_currency(row['revenue'])} revenue)",
                10,
            )
        pdf.ln(2)

    if top_products:
        heading("Top items this week", 12)
        for prod, cnt in top_products[:5]:
            line(f"  {prod}: {cnt} days logged", 10)
        pdf.ln(2)

    heading("Growth insight", 12)
    line(pdf_safe(growth["verdict"].replace("<strong>", "").replace("</strong>", "")), 10)
    pdf.ln(2)

    line("- OperateIQ | Confidential business summary", 8)
    out = pdf.output()
    return out if isinstance(out, bytes) else out.encode("latin-1")

def demo_shifts_for_dates(dates):
    rng = np.random.default_rng(42)
    shifts = []
    for d in dates:
        if d.dayofweek >= 5:
            shifts.append("Full day")
        else:
            shifts.append(
                rng.choice(["Morning", "Afternoon", "Evening"], p=[0.28, 0.42, 0.30])
            )
    return shifts

_NOTE_STOP = frozenset(
    "the a an and or to on in at for was is it we our of with that this be".split()
)
_PATTERN_KEYWORDS = ("slow", "quiet", "dead", "light", "busy", "rush", "packed", "empty")


def _notes_dataframe(df):
    if "notes" not in df.columns:
        return pd.DataFrame()
    out = df.copy()
    out["notes"] = out["notes"].fillna("").astype(str).str.strip()
    out = out[out["notes"] != ""]
    if out.empty:
        return out
    if "dow" not in out.columns:
        out["dow"] = out["date"].dt.day_name().str[:3]
    return out.sort_values("date", ascending=False)


def find_repeated_phrases(notes, min_count=2):
    counts = Counter()
    for note in notes:
        words = re.findall(r"[a-z0-9']+", note.lower())
        words = [w for w in words if w not in _NOTE_STOP and len(w) > 2]
        seen = set()
        for n in (2, 3):
            for i in range(len(words) - n + 1):
                phrase = " ".join(words[i : i + n])
                if len(phrase) >= 7 and phrase not in seen:
                    seen.add(phrase)
                    counts[phrase] += 1
    return {p: c for p, c in counts.items() if c >= min_count}


def find_dow_note_patterns(notes_df):
    patterns = []
    for dow in notes_df["dow"].unique():
        subset = notes_df[notes_df["dow"] == dow]
        if len(subset) < 2:
            continue
        for kw in _PATTERN_KEYWORDS:
            hits = subset["notes"].str.lower().str.contains(kw, regex=False, na=False).sum()
            if hits >= 2:
                patterns.append((dow, kw, int(hits)))
    return patterns


def highlight_phrases(text, phrases):
    if not phrases:
        return html.escape(text)
    escaped = sorted((html.escape(p) for p in phrases), key=len, reverse=True)
    out = html.escape(text)
    for phrase in escaped:
        idx = out.lower().find(phrase.lower())
        if idx >= 0:
            original = out[idx : idx + len(phrase)]
            out = out[:idx] + f"<mark>{original}</mark>" + out[idx + len(phrase) :]
    return out


def render_notes_feed(df):
    notes_df = _notes_dataframe(df)
    if notes_df.empty:
        return (
            html_block("""
                <div class="data-card">
                    <div class="data-card-title">Notes feed</div>
                    <p class="notes-empty">No notes yet — add notes when you log sales in <strong>Enter Data</strong>.</p>
                </div>
            """),
            [],
        )

    repeated = find_repeated_phrases(notes_df["notes"].tolist())
    dow_patterns = find_dow_note_patterns(notes_df)
    highlight_phrases_set = set(repeated.keys())

    pattern_banner = ""
    chips = []
    for phrase, count in sorted(repeated.items(), key=lambda x: (-x[1], x[0]))[:6]:
        chips.append(f'<span class="notes-pattern-chip">"{html.escape(phrase)}" · {count}×</span>')
    for dow, kw, count in dow_patterns[:4]:
        chips.append(
            f'<span class="notes-pattern-chip">{html.escape(dow)} + "{html.escape(kw)}" · {count} entries</span>'
        )
    if chips:
        pattern_banner = html_block(f"""
            <div class="notes-patterns">
                <div class="notes-patterns-title">Patterns spotted</div>
                {''.join(chips)}
            </div>
        """)

    items = []
    for _, row in notes_df.iterrows():
        note_lower = row["notes"].lower()
        is_pattern = any(p in note_lower for p in highlight_phrases_set) or any(
            row["dow"] == d and kw in note_lower for d, kw, _ in dow_patterns
        )
        item_class = "timeline-item pattern" if is_pattern else "timeline-item"
        note_html = highlight_phrases(row["notes"], highlight_phrases_set)
        items.append(html_block(f"""
            <div class="{item_class}">
                <div class="timeline-marker"></div>
                <div class="timeline-content">
                    <div class="timeline-meta">
                        <span class="timeline-date">{html.escape(row['date'].strftime('%b %d, %Y'))}</span>
                        <span class="timeline-dow">{html.escape(str(row['dow']))}</span>
                        <span class="timeline-stat">{html.escape(fmt_currency(row['revenue']))} revenue</span>
                    </div>
                    <div class="timeline-note">{note_html}</div>
                </div>
            </div>
        """))

    body = html_block(f"""
        <div class="data-card">
            <div class="data-card-title">Notes feed · {len(notes_df)} entries</div>
            {pattern_banner}
            <div class="notes-timeline">{''.join(items)}</div>
        </div>
    """)
    return body, list(repeated.keys()) + [f"{d}+{k}" for d, k, _ in dow_patterns]


def demo_notes_for_dates(dates):
    """Sample notes with repeating patterns for demo mode."""
    samples = {
        0: ["Slow Monday morning — light foot traffic", "Quiet Monday, dead until lunch"],
        1: ["Tuesday pickup after slow start", "Steady afternoon"],
        2: ["Midweek rush at lunch", "Busy lunch, slow evening"],
        3: ["Thursday catering order helped", "Average day"],
        4: ["Friday rush — packed by 6pm", "Busy Friday dinner service"],
        5: ["Saturday strong all day", "Weekend crowd"],
        6: ["Sunday brunch busy, quiet after 2pm", "Slow Sunday evening"],
    }
    notes = []
    for i, d in enumerate(dates):
        dow = d.dayofweek
        pool = samples.get(dow, [""])
        if dow == 0 and i % 2 == 0:
            notes.append(pool[0])
        elif dow == 0:
            notes.append(pool[-1] if len(pool) > 1 else pool[0])
        elif dow == 4 and i % 3 == 0:
            notes.append("Friday rush — lines out the door")
        elif i % 5 == 2:
            notes.append("Busy lunch rush")
        elif i % 7 == 0:
            notes.append("")
        else:
            notes.append(pool[i % len(pool)] if i % 3 else "")
    return notes


def get_ai_summary(data_summary, business_name, anthropic_key):
    if not anthropic_key: return None
    try:
        prompt = f"""You are a sharp business analyst. Analyze this small business data for {business_name} and give actionable insights.

DATA SUMMARY:
{data_summary}

Provide exactly:
1. HEADLINE: One punchy sentence summarizing overall business health
2. WINS: 2 specific things going well (reference actual numbers)
3. WARNINGS: 2 specific things to watch or improve
4. ACTION: The single most important thing they should do this week

Format EXACTLY like:
HEADLINE: [text]
WINS:
- [point]
- [point]
WARNINGS:
- [point]
- [point]
ACTION: [text]"""

        r = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={"Content-Type": "application/json", "x-api-key": anthropic_key, "anthropic-version": "2023-06-01"},
            json={"model": "claude-haiku-4-5-20251001", "max_tokens": 400,
                  "messages": [{"role": "user", "content": prompt}]},
            timeout=20
        )
        r.raise_for_status()
        return r.json()["content"][0]["text"].strip()
    except Exception:
        return None

def parse_ai(text):
    result = {}
    lines = text.strip().split("\n")
    current = None
    for line in lines:
        line = line.strip()
        if line.startswith("HEADLINE:"):
            result["headline"] = line.replace("HEADLINE:", "").strip()
        elif line == "WINS:":
            current = "wins"; result["wins"] = []
        elif line == "WARNINGS:":
            current = "warnings"; result["warnings"] = []
        elif line.startswith("ACTION:"):
            result["action"] = line.replace("ACTION:", "").strip()
            current = None
        elif line.startswith("- ") and current in ("wins", "warnings"):
            result.setdefault(current, []).append(line[2:])
    return result

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <div class="name"><span class="dot"></span>OperateIQ</div>
        <div class="tag">smart operations dashboard</div>
    </div>
    """, unsafe_allow_html=True)

    business_name = st.text_input("Business name", placeholder="e.g. Joe's Gym", value="My Business")
    business_type = st.text_input(
        "Business type",
        placeholder="e.g. Restaurant, Retail, Gym, Coffee Shop",
        value="",
    )
    st.divider()
    st.markdown("**Monthly revenue goal**")
    if "revenue_goal" not in st.session_state:
        st.session_state.revenue_goal = 50000.0
    revenue_goal = st.number_input(
        "Target ($)",
        min_value=0.0,
        step=500.0,
        value=float(st.session_state.revenue_goal),
        format="%.0f",
        label_visibility="collapsed",
    )
    st.session_state.revenue_goal = revenue_goal
    st.caption("Dashboard shows progress toward this month's target.")
    st.divider()
    anthropic_key = st.text_input("Anthropic API key (for AI insights)", type="password", placeholder="sk-ant-...")
    st.divider()
    st.caption("OperateIQ v1.0 · Built with Streamlit")

# ── Main ──────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="page-header">
    <h1>{business_name}</h1>
    <p>{(business_type.strip() or "Business").upper()} · {datetime.now().strftime("%B %d, %Y")}</p>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["📊  Dashboard", "➕  Enter Data", "🤖  AI Insights"])

# ── TAB 2: Data Entry (define first so data is available) ─────────────────────
with tab2:
    st.markdown('<div class="section-header">Manual Sales Entry</div>', unsafe_allow_html=True)

    if "sales_data" not in st.session_state:
        st.session_state.sales_data = []

    with st.expander("➕ Log a Sale / Day", expanded=False):
        c1, c2, c3 = st.columns(3)
        with c1:
            entry_date = st.date_input("Date", value=datetime.today())
            revenue    = st.number_input("Revenue ($)", min_value=0.0, step=10.0, format="%.2f")
        with c2:
            transactions = st.number_input("# Transactions", min_value=0, step=1)
            top_product  = st.text_input("Top product / item", placeholder="e.g. Latte, Burger")
        with c3:
            expenses  = st.number_input("Expenses ($)", min_value=0.0, step=10.0, format="%.2f")
            staff     = st.number_input("Staff hours worked", min_value=0.0, step=0.5, format="%.1f")
            shift     = st.selectbox("Shift", SHIFT_OPTIONS, index=3)
            notes     = st.text_input("Notes", placeholder="e.g. slow morning, busy lunch")

        if st.button("Save Entry", use_container_width=True):
            st.session_state.sales_data.append({
                "date": str(entry_date),
                "revenue": revenue,
                "expenses": expenses,
                "transactions": transactions,
                "top_product": top_product,
                "staff_hours": staff,
                "shift": shift,
                "notes": notes,
            })
            st.success("✅ Entry saved!")
            st.rerun()

    st.markdown('<div class="section-header">Or Upload CSV</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="upload-zone">
        <h3>Upload your sales CSV</h3>
        <p>Columns: date, revenue, expenses, transactions, top_product, staff_hours, shift, notes</p>
    </div>
    """, unsafe_allow_html=True)

    uploaded = st.file_uploader("", type=["csv"], label_visibility="collapsed")
    if uploaded:
        upload_id = f"{uploaded.name}:{uploaded.size}"
        if st.session_state.get("last_csv_upload") != upload_id:
            try:
                df_up = pd.read_csv(uploaded)
                for _, row in df_up.iterrows():
                    st.session_state.sales_data.append(row.to_dict())
                st.session_state.last_csv_upload = upload_id
                st.success(f"✅ Loaded {len(df_up)} rows!")
                st.rerun()
            except Exception as e:
                st.error(f"Could not read CSV: {e}")

    if st.session_state.sales_data:
        st.markdown('<div class="section-header">Logged Entries</div>', unsafe_allow_html=True)
        df_log = pd.DataFrame(st.session_state.sales_data)
        st.dataframe(df_log, use_container_width=True, hide_index=True)
        if st.button("🗑️ Clear all data"):
            st.session_state.sales_data = []
            st.session_state.pop("last_csv_upload", None)
            st.rerun()

        # Download
        csv = df_log.to_csv(index=False).encode()
        st.download_button("⬇️ Download CSV", csv, "operateiq_data.csv", "text/csv")

# ── Build dataframe ───────────────────────────────────────────────────────────
if st.session_state.get("sales_data"):
    df = pd.DataFrame(st.session_state.sales_data)
    raw_rows = len(df)
    df["date"]         = pd.to_datetime(df["date"], errors="coerce")
    df["revenue"]      = pd.to_numeric(df["revenue"], errors="coerce").fillna(0)
    df["expenses"]     = pd.to_numeric(df["expenses"], errors="coerce").fillna(0)
    df["transactions"] = pd.to_numeric(df["transactions"], errors="coerce").fillna(0)
    df["staff_hours"]  = pd.to_numeric(df.get("staff_hours", 0), errors="coerce").fillna(0)
    df = ensure_shift_column(df)
    df["profit"]       = df["revenue"] - df["expenses"]
    df["margin"]       = (df["profit"] / df["revenue"].replace(0, np.nan) * 100).fillna(0)
    if "notes" not in df.columns:
        df["notes"] = ""
    else:
        df["notes"] = df["notes"].fillna("").astype(str)
    df = df.dropna(subset=["date"]).sort_values("date")
    has_data = len(df) > 0
    if raw_rows > 0 and not has_data:
        st.sidebar.warning("Entries need a valid date (YYYY-MM-DD). Showing demo until fixed.")
else:
    has_data = False

if not has_data:
    np.random.seed(42)
    dates = pd.date_range(end=datetime.today(), periods=30, freq="D")
    base  = 1200
    demo_rev  = base + np.random.randn(30) * 200 + np.linspace(0, 300, 30)
    demo_exp  = demo_rev * (0.55 + np.random.randn(30) * 0.05)
    demo_txn  = np.maximum((demo_rev / 22 + np.random.randn(30) * 3).astype(int), 5)
    products  = ["Latte", "Burger", "Smoothie", "Sandwich", "Espresso", "Salad"]
    df = pd.DataFrame({
        "date":         dates,
        "revenue":      demo_rev.round(2),
        "expenses":     demo_exp.round(2),
        "transactions": demo_txn,
        "top_product":  np.random.choice(products, 30),
        "staff_hours":  (20 + np.random.randn(30) * 3).round(1),
        "shift":        demo_shifts_for_dates(dates),
        "notes":        demo_notes_for_dates(dates),
    })
    df["profit"] = df["revenue"] - df["expenses"]
    df["margin"] = (df["profit"] / df["revenue"] * 100).round(1)
    df = ensure_shift_column(df)
    df["staff_hours"] = pd.to_numeric(df["staff_hours"], errors="coerce").fillna(0)

# ── Metrics (shared across tabs) ──────────────────────────────────────────────
total_rev   = df["revenue"].sum()
total_exp   = df["expenses"].sum()
total_prof  = df["profit"].sum()
avg_margin  = df["margin"].mean()
total_txn   = df["transactions"].sum()
avg_ticket  = total_rev / total_txn if total_txn > 0 else 0
best_day    = df.loc[df["revenue"].idxmax()]
worst_day   = df.loc[df["revenue"].idxmin()]
mid = len(df) // 2
rev_prev = df.iloc[:mid]["revenue"].sum()
rev_curr = df.iloc[mid:]["revenue"].sum()
wow = ((rev_curr - rev_prev) / rev_prev * 100) if rev_prev > 0 else 0
dow_order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
df["dow"] = df["date"].dt.day_name().str[:3]
dow_rev = df.groupby("dow")["revenue"].mean().reindex(dow_order).fillna(0)
best_dow = dow_rev.idxmax() if dow_rev.max() > 0 else "N/A"
df["avg_ticket"] = df["revenue"] / df["transactions"].replace(0, np.nan)
mom_curr_df, mom_prev_df, mom_curr_label, mom_prev_label = get_mom_periods(df)
mom_curr_stats = summarize_period(mom_curr_df)
mom_prev_stats = summarize_period(mom_prev_df)
mom_growth = growth_attribution(mom_prev_stats, mom_curr_stats)
revenue_goal = float(st.session_state.get("revenue_goal", 0) or 0)
goal_stats = month_goal_stats(df, revenue_goal) if revenue_goal > 0 else None
staff_stats = staff_performance_stats(df)
week_df, prev_week_df, week_start, week_end = get_weekly_windows(df)
week_stats = summarize_period(week_df) if not week_df.empty else summarize_period(df)
prev_week_stats = summarize_period(prev_week_df) if not prev_week_df.empty else {"revenue": 0, "transactions": 0, "avg_ticket": 0, "profit": 0, "expenses": 0, "days": 0}
week_top_products = []
if "top_product" in week_df.columns and not week_df.empty:
    week_top_products = (
        week_df[week_df["top_product"].fillna("").astype(str).str.strip() != ""]["top_product"]
        .value_counts()
        .head(5)
        .items()
    )
try:
    weekly_pdf = build_weekly_report_pdf(
        business_name,
        business_type.strip() or "Business",
        week_df,
        prev_week_df,
        week_start,
        week_end,
        week_stats,
        prev_week_stats,
        goal_stats,
        staff_stats,
        mom_growth,
        list(week_top_products),
    )
except Exception:
    weekly_pdf = None

# ── TAB 1: Dashboard ──────────────────────────────────────────────────────────
with tab1:
    if not has_data:
        st.info("📊 Showing demo data — go to **Enter Data** tab to log your own sales.")

    export_col, _ = st.columns([1, 3])
    with export_col:
        st.download_button(
            "📄 Export weekly PDF",
            data=weekly_pdf or b"",
            file_name=f"operateiq_weekly_{week_end.strftime('%Y%m%d')}.pdf",
            mime="application/pdf",
            use_container_width=True,
            disabled=weekly_pdf is None,
        )
        if weekly_pdf is None:
            st.caption("PDF export failed — refresh and try again.")

    if goal_stats:
        show_monthly_goal(goal_stats)
    else:
        st.info("Set a **monthly revenue target** in the sidebar to track whether you're on pace this month.")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total revenue", fmt_currency(total_rev), fmt_pct(wow) + " vs prior period")
    with c2:
        st.metric("Net profit", fmt_currency(total_prof), f"margin {avg_margin:.1f}%")
    with c3:
        st.metric("Transactions", f"{int(total_txn):,}", f"avg ticket {fmt_currency(avg_ticket)}")
    with c4:
        st.metric("Best day", fmt_currency(best_day["revenue"]), best_day["date"].strftime("%b %d"))

    # Revenue chart
    st.markdown('<div class="section-header">Revenue over time</div>', unsafe_allow_html=True)
    chart_df = df.set_index("date")[["revenue", "expenses", "profit"]]
    st.line_chart(chart_df, height=260, color=["#00b87a", "#e63956", "#c9a227"])

    growth_left, growth_right = st.columns([1, 1])
    with growth_left:
        show_growth_attribution(mom_growth)
        trend_df = df.set_index("date")[["transactions", "avg_ticket"]].dropna()
        if not trend_df.empty:
            st.caption("Daily customers (transactions) vs average ticket")
            st.line_chart(trend_df, height=200, color=["#3b82f6", "#c9a227"])
    with growth_right:
        show_mom_compare(mom_prev_label, mom_curr_label, mom_prev_stats, mom_curr_stats, mom_growth)

    staff_left, staff_right = st.columns([1, 1])
    with staff_left:
        show_staff_performance(staff_stats)
    with staff_right:
        if staff_stats and not staff_stats["daily"].empty:
            st.markdown('<div class="section-header">Revenue per staff hour (daily)</div>', unsafe_allow_html=True)
            staff_chart = staff_stats["daily"].set_index("date")[["rev_per_hour"]]
            st.line_chart(staff_chart, height=220, color=["#00b87a"])
        else:
            with st.container(border=True):
                st.markdown("**Revenue per staff hour**")
                st.caption("Daily trend chart appears once staff hours are logged.")

    # Two columns
    left, right = st.columns([1, 1])

    with left:
        st.markdown('<div class="section-header">Revenue by day of week</div>', unsafe_allow_html=True)
        max_dow   = dow_rev.max()
        rows = ""
        for day, val in dow_rev.items():
            pct   = int((val / max_dow * 100)) if max_dow > 0 else 0
            color = "#00b87a" if val == max_dow else "#d0d4e0"
            rows += (
                f'<div class="day-row"><span class="day-name">{day}</span>'
                f'<div class="day-bar-wrap"><div class="day-bar" style="width:{pct}%;background:{color}"></div></div>'
                f'<span class="day-val">{fmt_currency(val)}</span></div>'
            )
        st.markdown(
            html_block(f'<div class="data-card"><div class="data-card-title">Avg revenue / day</div>{rows}</div>'),
            unsafe_allow_html=True,
        )

    with right:
        st.markdown('<div class="section-header">Top products</div>', unsafe_allow_html=True)
        if "top_product" in df.columns:
            prod_counts = df[df["top_product"].fillna("").astype(str).str.strip() != ""]["top_product"].value_counts().head(6)
            if not prod_counts.empty:
                max_p = prod_counts.max()
                rows = ""
                for prod, cnt in prod_counts.items():
                    pct = int((cnt / max_p * 100))
                    rows += (
                        f'<div class="product-row"><span class="product-name">{html.escape(str(prod))}</span>'
                        f'<div class="product-bar-wrap"><div class="product-bar" style="width:{pct}%"></div></div>'
                        f'<span class="product-val">{cnt}x</span></div>'
                    )
                st.markdown(
                    html_block(
                        f'<div class="data-card"><div class="data-card-title">Top items (by frequency)</div>{rows}</div>'
                    ),
                    unsafe_allow_html=True,
                )

    # Alerts
    st.markdown('<div class="section-header">Alerts & flags</div>', unsafe_allow_html=True)
    alerts = []
    if avg_margin < 20:
        alerts.append(("danger", "Low profit margin", f"Avg margin is {avg_margin:.1f}% — target 30%+"))
    if avg_margin >= 35:
        alerts.append(("success", "Strong margins", f"Avg margin of {avg_margin:.1f}% is healthy"))
    if wow < -10:
        alerts.append(("danger", "Revenue declining", f"Down {abs(wow):.1f}% vs prior period"))
    if wow > 10:
        alerts.append(("success", "Revenue growing", f"Up {wow:.1f}% vs prior period"))
    if avg_ticket < 15:
        alerts.append(("warning", "Low average ticket", f"${avg_ticket:.2f} avg — consider upselling"))
    if not alerts:
        alerts.append(("success", "All clear", "No major flags detected in your data"))

    for typ, title, desc in alerts:
        css = "alert-card" if typ == "danger" else ("alert-card warning" if typ == "warning" else "alert-card success")
        st.markdown(
            html_block(f"""
                <div class="{css}">
                    <div class="alert-title">{html.escape(title)}</div>
                    <div class="alert-desc">{html.escape(desc)}</div>
                </div>
            """),
            unsafe_allow_html=True,
        )

    st.markdown('<div class="section-header">Notes feed</div>', unsafe_allow_html=True)
    if not has_data:
        st.caption("Demo notes below — log your own in **Enter Data** to build your timeline.")
    notes_html, _ = render_notes_feed(df)
    st.markdown(notes_html, unsafe_allow_html=True)

# ── TAB 3: AI Insights ────────────────────────────────────────────────────────
with tab3:
    st.markdown('<div class="section-header">AI Business Analysis</div>', unsafe_allow_html=True)

    if not anthropic_key:
        st.markdown("""
        <div class="data-card">
            <div style="color:rgba(0,0,0,0.5);font-size:0.88rem;">Add your Anthropic API key in the sidebar to unlock AI insights.</div>
        </div>""", unsafe_allow_html=True)
    else:
        if st.button("⚡ Generate AI Insights", use_container_width=False):
            data_summary = f"""
Business: {business_name} ({business_type.strip() or "General"})
Period: {df['date'].min().strftime('%b %d')} to {df['date'].max().strftime('%b %d')}
Total Revenue: {fmt_currency(total_rev)}
Total Profit: {fmt_currency(total_prof)}
Avg Margin: {avg_margin:.1f}%
Total Transactions: {int(total_txn)}
Avg Ticket Size: {fmt_currency(avg_ticket)}
Week-over-week change: {wow:+.1f}%
Best day revenue: {fmt_currency(best_day['revenue'])} on {best_day['date'].strftime('%A %b %d')}
Worst day revenue: {fmt_currency(worst_day['revenue'])} on {worst_day['date'].strftime('%A %b %d')}
Top products: {', '.join(df['top_product'].value_counts().head(3).index.tolist()) if 'top_product' in df.columns else 'N/A'}
Best day of week: {best_dow}
"""
            with st.spinner("Analyzing your business..."):
                raw = get_ai_summary(data_summary, business_name, anthropic_key)

            if raw:
                ai = parse_ai(raw)
                st.markdown(f"""
                <div class="ai-box">
                    <div class="ai-box-header">
                        <div class="ai-dot"></div>
                        <div class="ai-label">AI Analysis · {datetime.now().strftime('%b %d, %Y')}</div>
                    </div>
                    <div class="ai-text" style="font-weight:600;font-size:1rem;margin-bottom:16px;">{ai.get('headline','')}</div>
                """, unsafe_allow_html=True)

                w1, w2 = st.columns(2)
                with w1:
                    wins_html = "".join([f'<div class="ai-bullet">{w}</div>' for w in ai.get("wins", [])])
                    st.markdown(f"""
                    <div style="margin-bottom:12px;">
                        <div style="color:#00b87a;font-size:0.7rem;font-weight:700;text-transform:uppercase;letter-spacing:2px;margin-bottom:8px;font-family:'DM Mono',monospace;">✓ What's working</div>
                        {wins_html}
                    </div>""", unsafe_allow_html=True)
                with w2:
                    warn_html = "".join([f'<div class="ai-bullet">{w}</div>' for w in ai.get("warnings", [])])
                    st.markdown(f"""
                    <div style="margin-bottom:12px;">
                        <div style="color:#c9a227;font-size:0.7rem;font-weight:700;text-transform:uppercase;letter-spacing:2px;margin-bottom:8px;font-family:'DM Mono',monospace;">⚠ Watch these</div>
                        {warn_html}
                    </div>""", unsafe_allow_html=True)

                if ai.get("action"):
                    st.markdown(f"""
                    <div style="background:#f0faf6;border:1px solid rgba(0,184,122,0.25);border-radius:10px;padding:14px 18px;margin-top:8px;">
                        <div style="color:#00b87a;font-size:0.7rem;font-weight:700;text-transform:uppercase;letter-spacing:2px;margin-bottom:6px;font-family:'DM Mono',monospace;">⚡ This week's priority</div>
                        <div style="color:#1a1a2e;font-size:0.92rem;font-weight:500;">{ai['action']}</div>
                    </div>
                    </div>""", unsafe_allow_html=True)
            else:
                st.error("Could not generate insights — check your API key.")
