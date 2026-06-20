"""
data_engine.py
================
Core backend logic for the Thales 6G Smart Factory Analytics platform.

Responsibilities:
    - Load & validate the raw sensor dataset
    - Clean / standardize fields
    - Compute all derived KPIs (Machine Health Index, Defect Density, etc.)
    - Provide reusable, cached, filtered data access for every dashboard page

This module contains NO Streamlit UI code on purpose — it is the
"backend" layer that the page components (frontend) call into.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

import numpy as np
import pandas as pd
import streamlit as st

# ----------------------------------------------------------------------------
# Constants
# ----------------------------------------------------------------------------

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "Thales_Group_Manufacturing.csv")

EFFICIENCY_ORDER = ["Low", "Medium", "High"]
EFFICIENCY_COLORS = {"High": "#00E5A8", "Medium": "#FFB547", "Low": "#FF4D6D"}
MODE_COLORS = {"Active": "#3DD9D6", "Idle": "#8C8FFF", "Maintenance": "#FF8A5B"}

# Threshold bands used for "near-limit" machine health flagging.
# These are derived from the realistic operating envelope of the dataset
# (see EDA notebook) rather than arbitrary guesses.
THRESHOLDS = {
    "Temperature_C": {"warn": 80, "critical": 90},
    "Vibration_Hz": {"warn": 4.0, "critical": 4.5},
    "Power_Consumption_kW": {"warn": 9.0, "critical": 9.8},
    "Network_Latency_ms": {"warn": 35, "critical": 45},
    "Packet_Loss_%": {"warn": 2.5, "critical": 4.0},
    "Quality_Control_Defect_Rate_%": {"warn": 6.0, "critical": 9.0},
    "Error_Rate_%": {"warn": 10.0, "critical": 13.0},
}


# ----------------------------------------------------------------------------
# Loading & Cleaning
# ----------------------------------------------------------------------------

@st.cache_data(show_spinner=False)
def load_raw_data(path: str = DATA_PATH) -> pd.DataFrame:
    """Load the raw CSV from disk."""
    df = pd.read_csv(path)
    return df


@st.cache_data(show_spinner=False)
def clean_and_prepare(df: pd.DataFrame) -> pd.DataFrame:
    """
    Validate sensor ranges, handle missing/inconsistent records, standardize
    identifiers, and engineer the time-based columns used across the app.
    """
    df = df.copy()

    # --- Standardize column names defensively (in case of stray whitespace) ---
    df.columns = [c.strip() for c in df.columns]

    # --- Standardize identifiers ---
    df["Machine_ID"] = df["Machine_ID"].astype(int)
    df["Machine_Label"] = "M-" + df["Machine_ID"].astype(str).str.zfill(2)
    df["Operation_Mode"] = df["Operation_Mode"].astype(str).str.strip().str.title()
    df["Efficiency_Status"] = df["Efficiency_Status"].astype(str).str.strip().str.title()

    # --- Build a unified datetime column from Date + Timestamp ---
    df["DateTime"] = pd.to_datetime(
        df["Date"].astype(str) + " " + df["Timestamp"].astype(str),
        format="%d-%m-%Y %H:%M:%S",
        errors="coerce",
    )
    # Drop rows where datetime parsing failed (inconsistent time records)
    df = df.dropna(subset=["DateTime"])

    df["Hour"] = df["DateTime"].dt.hour
    df["DateOnly"] = df["DateTime"].dt.date
    df["Shift"] = pd.cut(
        df["Hour"],
        bins=[-1, 7, 15, 23],
        labels=["Night (00-08)", "Morning (08-16)", "Evening (16-24)"],
    )

    # --- Validate numeric sensor ranges (clip impossible negative physical values) ---
    numeric_cols = [
        "Temperature_C", "Vibration_Hz", "Power_Consumption_kW",
        "Network_Latency_ms", "Packet_Loss_%", "Quality_Control_Defect_Rate_%",
        "Production_Speed_units_per_hr", "Predictive_Maintenance_Score", "Error_Rate_%",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=numeric_cols)
    for col in ["Vibration_Hz", "Power_Consumption_kW", "Network_Latency_ms",
                "Packet_Loss_%", "Quality_Control_Defect_Rate_%",
                "Production_Speed_units_per_hr", "Error_Rate_%"]:
        df[col] = df[col].clip(lower=0)

    df = df.sort_values("DateTime").reset_index(drop=True)
    return df


@st.cache_data(show_spinner=False)
def engineer_kpis(df: pd.DataFrame) -> pd.DataFrame:
    """
    Engineer row-level derived KPI fields:
        - Machine Health Index (composite, 0-100, higher = healthier)
        - Defect Density Score
        - Error Frequency contribution
    """
    df = df.copy()

    def norm(series: pd.Series, invert: bool = False) -> pd.Series:
        lo, hi = series.min(), series.max()
        if hi == lo:
            return pd.Series(np.full(len(series), 0.5), index=series.index)
        scaled = (series - lo) / (hi - lo)
        return 1 - scaled if invert else scaled

    # Lower temperature / vibration / power (relative to dataset spread) -> healthier
    temp_score = norm(df["Temperature_C"], invert=True)
    vib_score = norm(df["Vibration_Hz"], invert=True)
    power_score = norm(df["Power_Consumption_kW"], invert=True)

    df["Machine_Health_Index"] = ((temp_score * 0.4 + vib_score * 0.35 + power_score * 0.25) * 100).round(2)

    # Defect density relative to production volume (defects per 100 units produced)
    df["Defect_Density_Score"] = (
        df["Quality_Control_Defect_Rate_%"] / df["Production_Speed_units_per_hr"].replace(0, np.nan) * 1000
    ).fillna(0).round(3)

    return df


@st.cache_data(show_spinner=False)
def get_master_dataframe() -> pd.DataFrame:
    """Single entry point: load -> clean -> engineer. Cached end-to-end."""
    raw = load_raw_data()
    cleaned = clean_and_prepare(raw)
    enriched = engineer_kpis(cleaned)
    return enriched


# ----------------------------------------------------------------------------
# Filtering
# ----------------------------------------------------------------------------

@dataclass
class FilterState:
    machines: Optional[list] = None
    modes: Optional[list] = None
    date_range: Optional[tuple] = None


def apply_filters(df: pd.DataFrame, filters: FilterState) -> pd.DataFrame:
    """Apply the global sidebar filters to any dataframe view."""
    out = df
    if filters.machines:
        out = out[out["Machine_Label"].isin(filters.machines)]
    if filters.modes:
        out = out[out["Operation_Mode"].isin(filters.modes)]
    if filters.date_range and len(filters.date_range) == 2:
        start, end = filters.date_range
        out = out[(out["DateOnly"] >= start) & (out["DateOnly"] <= end)]
    return out


# ----------------------------------------------------------------------------
# KPI Aggregations (used across dashboard pages)
# ----------------------------------------------------------------------------

def factory_overview_kpis(df: pd.DataFrame) -> dict:
    """High-level KPIs for the Factory Health Overview page."""
    if df.empty:
        return {}
    total = len(df)
    eff_counts = df["Efficiency_Status"].value_counts(normalize=True).reindex(EFFICIENCY_ORDER).fillna(0) * 100
    return {
        "total_records": total,
        "active_machines": df["Machine_ID"].nunique(),
        "avg_health_index": df["Machine_Health_Index"].mean(),
        "avg_production_speed": df["Production_Speed_units_per_hr"].mean(),
        "avg_defect_rate": df["Quality_Control_Defect_Rate_%"].mean(),
        "avg_error_rate": df["Error_Rate_%"].mean(),
        "avg_latency": df["Network_Latency_ms"].mean(),
        "high_pct": eff_counts.get("High", 0),
        "medium_pct": eff_counts.get("Medium", 0),
        "low_pct": eff_counts.get("Low", 0),
    }


def machine_scorecards(df: pd.DataFrame) -> pd.DataFrame:
    """Per-machine aggregated scorecard table for the Machine Health Dashboard."""
    if df.empty:
        return pd.DataFrame()
    agg = df.groupby("Machine_Label").agg(
        Avg_Health_Index=("Machine_Health_Index", "mean"),
        Avg_Temperature_C=("Temperature_C", "mean"),
        Avg_Vibration_Hz=("Vibration_Hz", "mean"),
        Avg_Power_kW=("Power_Consumption_kW", "mean"),
        Avg_Defect_Rate=("Quality_Control_Defect_Rate_%", "mean"),
        Avg_Error_Rate=("Error_Rate_%", "mean"),
        Avg_Production_Speed=("Production_Speed_units_per_hr", "mean"),
        Avg_Maintenance_Score=("Predictive_Maintenance_Score", "mean"),
        Records=("Machine_ID", "count"),
    ).reset_index()
    agg = agg.round(2).sort_values("Avg_Health_Index", ascending=False)
    return agg


def near_threshold_flags(df: pd.DataFrame) -> pd.DataFrame:
    """Identify machines operating near/over warning & critical threshold limits."""
    if df.empty:
        return pd.DataFrame()
    rows = []
    for metric, bands in THRESHOLDS.items():
        sub = df[df[metric] >= bands["warn"]]
        if sub.empty:
            continue
        counts = sub.groupby("Machine_Label").size().reset_index(name="Breach_Count")
        counts["Metric"] = metric
        counts["Warn_Threshold"] = bands["warn"]
        counts["Critical_Threshold"] = bands["critical"]
        rows.append(counts)
    if not rows:
        return pd.DataFrame()
    return pd.concat(rows, ignore_index=True).sort_values("Breach_Count", ascending=False)


def efficiency_distribution(df: pd.DataFrame, by: str) -> pd.DataFrame:
    """Efficiency_Status distribution grouped by a categorical column ('Operation_Mode', 'Shift', 'Machine_Label')."""
    if df.empty:
        return pd.DataFrame()
    grouped = df.groupby([by, "Efficiency_Status"], observed=True).size().reset_index(name="Count")
    totals = grouped.groupby(by, observed=True)["Count"].transform("sum")
    grouped["Percentage"] = (grouped["Count"] / totals * 100).round(2)
    return grouped


def correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Cross-metric correlation matrix for diagnostics."""
    cols = [
        "Temperature_C", "Vibration_Hz", "Power_Consumption_kW",
        "Network_Latency_ms", "Packet_Loss_%", "Quality_Control_Defect_Rate_%",
        "Production_Speed_units_per_hr", "Predictive_Maintenance_Score", "Error_Rate_%",
        "Machine_Health_Index",
    ]
    cols = [c for c in cols if c in df.columns]
    if df.empty:
        return pd.DataFrame()
    return df[cols].corr().round(3)


def time_series_resample(df: pd.DataFrame, value_col: str, freq: str = "h") -> pd.DataFrame:
    """Resample a metric over time for trend charts."""
    if df.empty:
        return pd.DataFrame()
    ts = df.set_index("DateTime")[value_col].resample(freq).mean().reset_index()
    return ts
