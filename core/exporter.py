"""
exporter.py
------------------------------------------
Export Excel File

Creates

1. Dashboard
2. Summary
3. Selected Stones
4. Rejected Stones

Author : ChatGPT
"""

from io import BytesIO
import pandas as pd

from core.formatter import (
    format_sheet,
    format_summary,
    format_dashboard
)


# ----------------------------------------------------
# Dashboard Data
# ----------------------------------------------------

def create_dashboard(selected_df,
                     rejected_df,
                     summary_df):

    total_selected = len(selected_df)

    total_rejected = len(rejected_df)

    total_required = summary_df["Required"].sum()

    total_remaining = summary_df["Remaining"].sum()

    selection_percent = 0

    if total_required != 0:

        selection_percent = round(
            (total_selected / total_required) * 100,
            2
        )

    dashboard = pd.DataFrame({

        "Metric": [

            "Total Required",

            "Total Selected",

            "Total Rejected",

            "Remaining Requirement",

            "Selection %"

        ],

        "Value": [

            total_required,

            total_selected,

            total_rejected,

            total_remaining,

            f"{selection_percent}%"

        ]

    })

    return dashboard


# ----------------------------------------------------
# Excel Export
# ----------------------------------------------------

def export_excel(selected_df,
                 rejected_df,
                 summary_df):

    dashboard_df = create_dashboard(

        selected_df,

        rejected_df,

        summary_df

    )

    output = BytesIO()

    with pd.ExcelWriter(

        output,

        engine="openpyxl"

    ) as writer:

        dashboard_df.to_excel(

            writer,

            sheet_name="Dashboard",

            index=False

        )

        summary_df.to_excel(

            writer,

            sheet_name="Summary",

            index=False

        )

        selected_df.to_excel(

            writer,

            sheet_name="Selected Stones",

            index=False

        )

        rejected_df.to_excel(

            writer,

            sheet_name="Rejected Stones",

            index=False

        )

        workbook = writer.book

        dashboard_ws = workbook["Dashboard"]

        summary_ws = workbook["Summary"]

        selected_ws = workbook["Selected Stones"]

        rejected_ws = workbook["Rejected Stones"]

        format_dashboard(

            dashboard_ws

        )

        format_summary(

            summary_ws

        )

        format_sheet(

            selected_ws

        )

        format_sheet(

            rejected_ws

        )

    output.seek(0)

    return output


# ----------------------------------------------------
# Streamlit Download
# ----------------------------------------------------

def get_download_button(st,
                        excel_file):

    st.download_button(

        label="📥 Download Selection Report",

        data=excel_file,

        file_name="Auto_Stone_Selection_Output.xlsx",

        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",

        use_container_width=True

    )