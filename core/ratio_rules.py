# """
# ratio_rules.py
# -----------------------------------------
# Shape Ratio Validation

# Author : ChatGPT
# """

# import pandas as pd

# from config import RATIO_RULES


# # -------------------------------------------------------
# # Validate Single Stone
# # -------------------------------------------------------

# def is_valid_ratio(shape, ratio):
#     """
#     Returns
#     -------
#     True  -> Ratio is valid
#     False -> Ratio is invalid
#     """

#     if pd.isna(ratio):
#         return False

#     shape = str(shape).strip().upper()

#     if shape not in RATIO_RULES:
#         return False

#     minimum, maximum = RATIO_RULES[shape]

#     return minimum <= float(ratio) <= maximum


# # -------------------------------------------------------
# # Get Allowed Ratio
# # -------------------------------------------------------

# def get_ratio_range(shape):

#     shape = str(shape).strip().upper()

#     return RATIO_RULES.get(shape, None)


# # -------------------------------------------------------
# # Validate Complete DataFrame
# # -------------------------------------------------------

# def apply_ratio_filter(df):

#     accepted = []

#     rejected = []

#     for _, row in df.iterrows():

#         shape = row["Shape"]

#         ratio = row["Ratio"]

#         if is_valid_ratio(shape, ratio):

#             accepted.append(row)

#         else:

#             r = row.copy()

#             ratio_range = get_ratio_range(shape)

#             if ratio_range is None:

#                 r["Reason"] = "Shape Ratio Rule Missing"

#             else:

#                 low, high = ratio_range

#                 r["Reason"] = (
#                     f"Ratio {ratio} outside "
#                     f"{low:.2f}-{high:.2f}"
#                 )

#             rejected.append(r)

#     accepted_df = pd.DataFrame(accepted)

#     rejected_df = pd.DataFrame(rejected)

#     return accepted_df, rejected_df


# # -------------------------------------------------------
# # Ratio Score
# # -------------------------------------------------------

# def ratio_score(shape, ratio):
#     """
#     Lower score = Better stone

#     Used later in Selection Engine
#     """

#     if not is_valid_ratio(shape, ratio):
#         return 999

#     low, high = get_ratio_range(shape)

#     ideal = (low + high) / 2

#     return abs(float(ratio) - ideal)


# # -------------------------------------------------------
# # Sort by Best Ratio
# # -------------------------------------------------------

# def sort_by_best_ratio(df):

#     if df.empty:
#         return df

#     df = df.copy()

#     df["Ratio Score"] = df.apply(

#         lambda x: ratio_score(

#             x["Shape"],

#             x["Ratio"]

#         ),

#         axis=1

#     )

#     df = df.sort_values(

#         "Ratio Score",

#         ascending=True

#     )

#     return df.drop(

#         columns=["Ratio Score"]

#     )


"""
ratio_rules.py
-----------------------------------------
Shape Ratio Validation
"""

import pandas as pd
from config import RATIO_RULES


# -------------------------------------------------------
# Validate Single Stone
# -------------------------------------------------------

def is_valid_ratio(shape, ratio):

    if pd.isna(ratio):
        return False

    shape = str(shape).strip().upper()

    if shape not in RATIO_RULES:
        return False

    # Round to 2 decimals because buyers use displayed Excel values
    ratio = round(float(ratio), 2)

    minimum, maximum = RATIO_RULES[shape]

    return minimum <= ratio <= maximum


# -------------------------------------------------------
# Get Allowed Ratio
# -------------------------------------------------------

def get_ratio_range(shape):

    shape = str(shape).strip().upper()

    return RATIO_RULES.get(shape)


# -------------------------------------------------------
# Validate Complete DataFrame
# -------------------------------------------------------

def apply_ratio_filter(df):

    accepted = []
    rejected = []

    for _, row in df.iterrows():

        shape = str(row["Shape"]).strip().upper()

        if pd.isna(row["Ratio"]):

            r = row.copy()
            r["Reason"] = "Ratio Blank"
            rejected.append(r)
            continue

        # Round to 2 decimals
        ratio = round(float(row["Ratio"]), 2)

        if is_valid_ratio(shape, ratio):

            row = row.copy()
            row["Ratio"] = ratio
            accepted.append(row)

        else:

            r = row.copy()
            r["Ratio"] = ratio

            ratio_range = get_ratio_range(shape)

            if ratio_range is None:

                r["Reason"] = "Shape Ratio Rule Missing"

            else:

                low, high = ratio_range

                r["Reason"] = (
                    f"Ratio {ratio:.2f} outside "
                    f"{low:.2f}-{high:.2f}"
                )

            rejected.append(r)

    return pd.DataFrame(accepted), pd.DataFrame(rejected)


# -------------------------------------------------------
# Ratio Score
# -------------------------------------------------------

def ratio_score(shape, ratio):

    if pd.isna(ratio):
        return 999

    ratio = round(float(ratio), 2)

    if not is_valid_ratio(shape, ratio):
        return 999

    low, high = get_ratio_range(shape)

    ideal = (low + high) / 2

    return abs(ratio - ideal)


# -------------------------------------------------------
# Sort by Best Ratio
# -------------------------------------------------------

def sort_by_best_ratio(df):

    if df.empty:
        return df

    df = df.copy()

    df["Ratio"] = (
        pd.to_numeric(df["Ratio"], errors="coerce")
        .round(2)
    )

    df["Ratio Score"] = df.apply(
        lambda x: ratio_score(
            x["Shape"],
            x["Ratio"]
        ),
        axis=1
    )

    df = df.sort_values(
        "Ratio Score",
        ascending=True
    )

    return df.drop(columns=["Ratio Score"])