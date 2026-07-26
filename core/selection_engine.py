"""
selection_engine.py
------------------------------------
Auto Stone Selection Engine

Part 1
"""

from __future__ import annotations
from core.ratio_rules import sort_by_best_ratio
import pandas as pd
import math


# ---------------------------------------------------------
# Growth Split
# ---------------------------------------------------------

def calculate_growth_split(required_qty: int,
                           cvd_available: int,
                           hpht_available: int):
    """
    Target:
        70% CVD
        30% HPHT

    Returns

    cvd_needed
    hpht_needed
    """

    if required_qty <= 0:
        return 0, 0

    if hpht_available == 0:
        return required_qty, 0

    if cvd_available == 0:
        return 0, required_qty

    cvd_need = math.ceil(required_qty * 0.70)

    hpht_need = required_qty - cvd_need

    if cvd_need > cvd_available:

        diff = cvd_need - cvd_available

        cvd_need = cvd_available

        hpht_need += diff

    if hpht_need > hpht_available:

        diff = hpht_need - hpht_available

        hpht_need = hpht_available

        cvd_need += diff

    return cvd_need, hpht_need


# ---------------------------------------------------------
# Carat Diversity
# ---------------------------------------------------------

def diversify_by_cts(df: pd.DataFrame,
                     qty: int):
    """
    Select different cts first.
    """

    if qty <= 0:

        return df.iloc[:0]

    df = df.sort_values("Cts")

    selected = []

    used = set()

    for _, row in df.iterrows():

        value = round(float(row["Cts"]), 2)

        if value not in used:

            selected.append(row)

            used.add(value)

        if len(selected) == qty:

            break

    if len(selected) < qty:

        remaining = df[
            ~df["Stock ID"].isin(
                [r["Stock ID"] for r in selected]
            )
        ]

        for _, row in remaining.iterrows():

            selected.append(row)

            if len(selected) == qty:

                break

    return pd.DataFrame(selected)


# ---------------------------------------------------------
# Select Group
# ---------------------------------------------------------

# def select_group(df: pd.DataFrame,
#                  qty: int):
#     """
#     Select from one KEY.
#     """

#     if qty <= 0:

#         return (
#             df.iloc[:0].copy(),
#             df.copy()
#         )

#     cvd = df[
#         df["Growth Type"]
#         .str.upper()
#         .eq("CVD")
#     ]

#     hpht = df[
#         df["Growth Type"]
#         .str.upper()
#         .eq("HPHT")
#     ]

#     cvd_need, hpht_need = calculate_growth_split(

#         qty,

#         len(cvd),

#         len(hpht)

#     )

#     selected_cvd = diversify_by_cts(

#         cvd,

#         cvd_need

#     )

#     selected_hpht = diversify_by_cts(

#         hpht,

#         hpht_need

#     )

#     selected = pd.concat(

#         [

#             selected_cvd,

#             selected_hpht

#         ],

#         ignore_index=True

#     )

#     if len(selected) < qty:

#         remain = df[
#             ~df["Stock ID"]
#             .isin(selected["Stock ID"])
#         ]

#         extra = diversify_by_cts(

#             remain,

#             qty - len(selected)

#         )

#         selected = pd.concat(

#             [

#                 selected,

#                 extra

#             ],

#             ignore_index=True

#         )

#     rejected = df[
#         ~df["Stock ID"]
#         .isin(selected["Stock ID"])
#     ].copy()

#     selected = selected.copy()

#     selected["Status"] = "Selected"

#     selected["Reason"] = "Requirement Matched"

#     rejected["Status"] = "Rejected"

#     rejected["Reason"] = "Requirement Fulfilled"

#     return (

#         selected,

#         rejected

#     )



def select_group(df, qty):

    if qty <= 0:
        return df.iloc[:0].copy(), df.copy()

    # Sort by best ratio first
    df = sort_by_best_ratio(df)

    cvd = df[df["Growth Type"].str.upper() == "CVD"]

    hpht = df[df["Growth Type"].str.upper() == "HPHT"]

    cvd_need, hpht_need = calculate_growth_split(
        qty,
        len(cvd),
        len(hpht)
    )

    selected_cvd = diversify_by_cts(
        cvd,
        cvd_need
    )

    selected_hpht = diversify_by_cts(
        hpht,
        hpht_need
    )

    selected = pd.concat(
        [
            selected_cvd,
            selected_hpht
        ],
        ignore_index=True
    )

    if len(selected) < qty:

        remain = df[
            ~df["Stock ID"].isin(
                selected["Stock ID"]
            )
        ]

        remain = sort_by_best_ratio(remain)

        extra = diversify_by_cts(
            remain,
            qty - len(selected)
        )

        selected = pd.concat(
            [
                selected,
                extra
            ],
            ignore_index=True
        )

    rejected = df[
        ~df["Stock ID"].isin(
            selected["Stock ID"]
        )
    ].copy()

    selected = selected.copy()

    selected["Status"] = "Selected"
    selected["Reason"] = "Best Ratio + Growth Balance"

    rejected["Status"] = "Rejected"
    rejected["Reason"] = "Requirement Fulfilled"

    return (
        selected,
        rejected
    )
# ---------------------------------------------------------
# Main Selection Engine
# ---------------------------------------------------------

import pandas as pd


def run_selection(master_df: pd.DataFrame,
                  party_df: pd.DataFrame):
    """
    Main Selection Engine

    Returns

    Selected DataFrame
    Rejected DataFrame
    Summary DataFrame
    """

    selected_all = []

    rejected_all = []

    summary = []

    selected_stock_ids = set()

    # ----------------------------------------
    # Loop Through Every Master KEY
    # ----------------------------------------

    for _, master in master_df.iterrows():

        key = str(master["KEY"]).strip()

        required = int(master["Required"])

        if required <= 0:

            summary.append({

                "KEY": key,

                "Required": 0,

                "Selected": 0,

                "Rejected": 0,

                "Remaining": 0

            })

            continue

        # ----------------------------------------
        # Match Party Stones
        # ----------------------------------------

        stones = party_df[

            (party_df["KEY"] == key)

            &

            (~party_df["Stock ID"].isin(selected_stock_ids))

        ].copy()

        # ----------------------------------------
        # KEY Not Found
        # ----------------------------------------

        if stones.empty:

            summary.append({

                "KEY": key,

                "Required": required,

                "Selected": 0,

                "Rejected": 0,

                "Remaining": required

            })

            continue

        # ----------------------------------------
        # Run Selection
        # ----------------------------------------

        selected, rejected = select_group(

            stones,

            required

        )

        # ----------------------------------------
        # Update Selected IDs
        # ----------------------------------------

        selected_stock_ids.update(

            selected["Stock ID"].tolist()

        )

        selected_all.append(selected)

        rejected_all.append(rejected)

        # ----------------------------------------
        # Summary
        # ----------------------------------------

        summary.append({

            "KEY": key,

            "Required": required,

            "Selected": len(selected),

            "Rejected": len(rejected),

            "Remaining": max(

                required - len(selected),

                0

            )

        })

    # ----------------------------------------------------
    # Remaining Party Stones
    # ----------------------------------------------------

    remaining = party_df[
        ~party_df["Stock ID"].isin(selected_stock_ids)
    ].copy()

    if not remaining.empty:

        remaining["Status"] = "Rejected"

        remaining["Reason"] = "KEY Not Required"

        rejected_all.append(remaining)

    # ----------------------------------------------------
    # Merge Output
    # ----------------------------------------------------

    if len(selected_all):

        selected_df = pd.concat(

            selected_all,

            ignore_index=True

        )

    else:

        selected_df = pd.DataFrame()

    if len(rejected_all):

        rejected_df = pd.concat(

            rejected_all,

            ignore_index=True

        )

    else:

        rejected_df = pd.DataFrame()

    summary_df = pd.DataFrame(summary)

    # ----------------------------------------------------
    # Sort
    # ----------------------------------------------------

    if not selected_df.empty:

        selected_df = selected_df.sort_values(

            ["KEY", "Cts"]

        )

    if not rejected_df.empty:

        rejected_df = rejected_df.sort_values(

            ["Reason", "KEY"]

        )

    summary_df = summary_df.sort_values(

        "KEY"

    )

    return (

        selected_df.reset_index(drop=True),

        rejected_df.reset_index(drop=True),

        summary_df.reset_index(drop=True)

    )