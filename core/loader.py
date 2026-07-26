"""
loader.py
----------
Reads and validates the Master Report and Party File.
"""

from __future__ import annotations

import pandas as pd


# -------------------------------------------------------
# REQUIRED COLUMNS
# -------------------------------------------------------

MASTER_REQUIRED_COLUMNS = [
    "KEY",
    "Shape",
    "Color",
    "Clarity",
    "Size Group",
    "Grid",
    "Available",
]

PARTY_REQUIRED_COLUMNS = [
    "KEY",
    "Stock ID",
    "Shape",
    "Color",
    "Clarity",
    "Size Group",
    "Cts",
    "Ratio",
    "Cut",
    "Polish",
    "Symmetry",
    "Growth Type",
]


# -------------------------------------------------------
# COMMON CLEANING
# -------------------------------------------------------

def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize string columns.
    """

    df = df.copy()

    df.columns = df.columns.str.strip()

    object_cols = df.select_dtypes(include="object").columns

    for col in object_cols:
        df[col] = (
            df[col]
            .fillna("")
            .astype(str)
            .str.strip()
        )

    return df


# -------------------------------------------------------
# VALIDATE COLUMNS
# -------------------------------------------------------

def validate_columns(df: pd.DataFrame, required: list, file_name: str):

    missing = [c for c in required if c not in df.columns]

    if missing:

        raise ValueError(
            f"{file_name} is missing columns:\n\n{missing}"
        )


# -------------------------------------------------------
# MASTER FILE
# -------------------------------------------------------

def load_master(uploaded_file):

    df = pd.read_excel(uploaded_file)

    df = clean_dataframe(df)

    validate_columns(
        df,
        MASTER_REQUIRED_COLUMNS,
        "Master Report"
    )

    # Numeric Columns

    df["Grid"] = pd.to_numeric(df["Grid"], errors="coerce").fillna(0)

    df["Available"] = pd.to_numeric(
        df["Available"],
        errors="coerce"
    ).fillna(0)

    # Calculate Requirement

    df["Required"] = (
        df["Grid"] - df["Available"]
    )

    df.loc[df["Required"] < 0, "Required"] = 0

    return df


# -------------------------------------------------------
# PARTY FILE
# -------------------------------------------------------

def load_party(uploaded_file):

    df = pd.read_excel(uploaded_file)

    df = clean_dataframe(df)

    validate_columns(
        df,
        PARTY_REQUIRED_COLUMNS,
        "Party File"
    )

    df["Ratio"] = (
    pd.to_numeric(
        df["Ratio"],
        errors="coerce"
    )
    .round(2)
)

    df["Ratio"] = (
    pd.to_numeric(
        df["Ratio"],
        errors="coerce"
    )
    .round(2)
)
    return df


# -------------------------------------------------------
# FILE SUMMARY
# -------------------------------------------------------

def get_summary(df):

    return {

        "Rows": len(df),

        "Columns": len(df.columns),

        "Null Values": int(df.isna().sum().sum()),

        "Duplicate Rows": int(df.duplicated().sum()),

    }