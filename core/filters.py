"""
filters.py
--------------------------------
Filtering Engine

This module filters the uploaded party file according to
business rules before the selection engine starts.

Author : ChatGPT
"""
from core.ratio_rules import apply_ratio_filter
import pandas as pd

from config import (
    ALLOWED_SHAPES,
    ALLOWED_COLORS,
    ALLOWED_FINISH,
    RATIO_RULES,
)


# ------------------------------------------------------------
# Helper
# ------------------------------------------------------------

def normalize(value):

    if pd.isna(value):
        return ""

    return str(value).strip().upper()


# ------------------------------------------------------------
# Shape Filter
# ------------------------------------------------------------

def shape_filter(df):

    reject = ~df["Shape"].str.upper().isin(ALLOWED_SHAPES)

    rejected = df[reject].copy()

    rejected["Reason"] = "Shape Not Allowed"

    accepted = df[~reject].copy()

    return accepted, rejected


# ------------------------------------------------------------
# Color Filter
# ------------------------------------------------------------

def color_filter(df):

    reject = ~df["Color"].str.upper().isin(ALLOWED_COLORS)

    rejected = df[reject].copy()

    rejected["Reason"] = "Color Not Allowed"

    accepted = df[~reject].copy()

    return accepted, rejected


# ------------------------------------------------------------
# Cut Filter
# ------------------------------------------------------------

def cut_filter(df):

    values = df["Cut"].fillna("").str.upper()

    reject = ~values.isin(ALLOWED_FINISH)

    rejected = df[reject].copy()

    rejected["Reason"] = "Cut Not Allowed"

    accepted = df[~reject].copy()

    return accepted, rejected


# ------------------------------------------------------------
# Polish Filter
# ------------------------------------------------------------

def polish_filter(df):

    values = df["Polish"].fillna("").str.upper()

    reject = ~values.isin(ALLOWED_FINISH)

    rejected = df[reject].copy()

    rejected["Reason"] = "Polish Not Allowed"

    accepted = df[~reject].copy()

    return accepted, rejected


# ------------------------------------------------------------
# Symmetry Filter
# ------------------------------------------------------------

def symmetry_filter(df):

    values = df["Symmetry"].fillna("").str.upper()

    reject = ~values.isin(ALLOWED_FINISH)

    rejected = df[reject].copy()

    rejected["Reason"] = "Symmetry Not Allowed"

    accepted = df[~reject].copy()

    return accepted, rejected


# ------------------------------------------------------------
# Ratio Filter
# ------------------------------------------------------------

def ratio_filter(df):

    keep_rows = []

    reject_rows = []

    for _, row in df.iterrows():

        shape = normalize(row["Shape"])

        ratio = row["Ratio"]

        if shape not in RATIO_RULES:

            r = row.copy()

            r["Reason"] = "Shape Ratio Rule Missing"

            reject_rows.append(r)

            continue

        low, high = RATIO_RULES[shape]

        if pd.isna(ratio):

            r = row.copy()

            r["Reason"] = "Ratio Blank"

            reject_rows.append(r)

            continue

        if low <= ratio <= high:

            keep_rows.append(row)

        else:

            r = row.copy()

            r["Reason"] = f"Ratio Out ({low}-{high})"

            reject_rows.append(r)

    accepted = pd.DataFrame(keep_rows)

    rejected = pd.DataFrame(reject_rows)

    return accepted, rejected


# ------------------------------------------------------------
# Growth Rule
# ------------------------------------------------------------

def growth_filter(df):

    keep = []
    reject = []

    for _, row in df.iterrows():

        growth = normalize(row["Growth Type"])
        cts = float(row["Cts"])

        # Stones below 2.00 Cts
        if cts < 2.00:
            keep.append(row)
            continue

        # Stones 2.00 Cts and above
        if growth == "HPHT":

            r = row.copy()
            r["Reason"] = "HPHT Not Allowed Above 2.00 Cts"
            reject.append(r)

        else:
            # CVD or Blank Growth Type
            keep.append(row)

    return pd.DataFrame(keep), pd.DataFrame(reject)


# ------------------------------------------------------------
# Main Pipeline
# ------------------------------------------------------------

def run_filters(df):

    rejected_all = []

    df, r = shape_filter(df)
    rejected_all.append(r)

    df, r = color_filter(df)
    rejected_all.append(r)

    df, r = cut_filter(df)
    rejected_all.append(r)

    df, r = polish_filter(df)
    rejected_all.append(r)

    df, r = symmetry_filter(df)
    rejected_all.append(r)

    df, r = apply_ratio_filter(df)
    rejected_all.append(r)

    df, r = growth_filter(df)
    rejected_all.append(r)

    rejected = pd.concat(
        rejected_all,
        ignore_index=True
    )

    return (
        df.reset_index(drop=True),
        rejected.reset_index(drop=True)
    )