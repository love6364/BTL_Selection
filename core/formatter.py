"""
formatter.py
-----------------------------------------
Excel Formatting Module

Author : ChatGPT
"""

from openpyxl.styles import PatternFill
from openpyxl.styles import Font
from openpyxl.styles import Border
from openpyxl.styles import Side
from openpyxl.styles import Alignment

from openpyxl.utils import get_column_letter


# ------------------------------------------------------------
# Colors
# ------------------------------------------------------------

HEADER_FILL = PatternFill(
    fill_type="solid",
    start_color="1F4E78",
    end_color="1F4E78"
)

HEADER_FONT = Font(
    color="FFFFFF",
    bold=True,
    size=11
)

HEADER_ALIGN = Alignment(
    horizontal="center",
    vertical="center"
)

GREEN_FILL = PatternFill(
    fill_type="solid",
    start_color="C6EFCE",
    end_color="C6EFCE"
)

RED_FILL = PatternFill(
    fill_type="solid",
    start_color="FFC7CE",
    end_color="FFC7CE"
)

YELLOW_FILL = PatternFill(
    fill_type="solid",
    start_color="FFF2CC",
    end_color="FFF2CC"
)

THIN = Side(
    style="thin",
    color="D9D9D9"
)

BORDER = Border(
    left=THIN,
    right=THIN,
    top=THIN,
    bottom=THIN
)


# ------------------------------------------------------------
# Header
# ------------------------------------------------------------

def format_header(ws):

    for cell in ws[1]:

        cell.fill = HEADER_FILL

        cell.font = HEADER_FONT

        cell.alignment = HEADER_ALIGN

        cell.border = BORDER

    ws.freeze_panes = "A2"


# ------------------------------------------------------------
# Auto Width
# ------------------------------------------------------------

def auto_width(ws):

    for column in ws.columns:

        max_length = 0

        column_letter = get_column_letter(column[0].column)

        for cell in column:

            try:

                if len(str(cell.value)) > max_length:

                    max_length = len(str(cell.value))

            except:

                pass

        adjusted = min(max_length + 3, 40)

        ws.column_dimensions[column_letter].width = adjusted


# ------------------------------------------------------------
# Border
# ------------------------------------------------------------

def apply_border(ws):

    for row in ws.iter_rows():

        for cell in row:

            cell.border = BORDER


# ------------------------------------------------------------
# Highlight Status
# ------------------------------------------------------------

def highlight_status(ws):

    header = {}

    for idx, cell in enumerate(ws[1], start=1):

        header[cell.value] = idx

    if "Status" not in header:

        return

    status_col = header["Status"]

    total_cols = ws.max_column

    for row in range(2, ws.max_row + 1):

        status = str(
            ws.cell(
                row=row,
                column=status_col
            ).value
        ).upper()

        if status == "SELECTED":

            fill = GREEN_FILL

        elif status == "REJECTED":

            fill = RED_FILL

        else:

            fill = YELLOW_FILL

        for col in range(1, total_cols + 1):

            ws.cell(
                row=row,
                column=col
            ).fill = fill


# ------------------------------------------------------------
# Apply All
# ------------------------------------------------------------

def format_sheet(ws):

    format_header(ws)

    apply_border(ws)

    highlight_status(ws)

    auto_width(ws)


# ------------------------------------------------------------
# Summary Sheet
# ------------------------------------------------------------

def format_summary(ws):

    format_header(ws)

    apply_border(ws)

    auto_width(ws)

    if ws.max_row < 2:

        return

    cols = {}

    for c in ws[1]:

        cols[c.value] = c.column

    if "Remaining" in cols:

        col = cols["Remaining"]

        for r in range(2, ws.max_row + 1):

            value = ws.cell(
                r,
                col
            ).value

            if value is None:

                continue

            if value == 0:

                ws.cell(
                    r,
                    col
                ).fill = GREEN_FILL

            else:

                ws.cell(
                    r,
                    col
                ).fill = RED_FILL


# ------------------------------------------------------------
# Dashboard Sheet
# ------------------------------------------------------------

def format_dashboard(ws):

    ws["A1"].font = Font(
        bold=True,
        size=16
    )

    ws["A1"].fill = HEADER_FILL

    ws["A1"].font = Font(
        bold=True,
        color="FFFFFF",
        size=16
    )

    auto_width(ws)