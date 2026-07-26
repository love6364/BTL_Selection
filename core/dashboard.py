"""
dashboard.py
-----------------------------------------
Dashboard Functions

Author : ChatGPT
"""

import streamlit as st
import plotly.express as px


# ---------------------------------------------------
# Metrics
# ---------------------------------------------------

def show_metrics(summary_df,
                 selected_df,
                 rejected_df):

    total_required = int(summary_df["Required"].sum())

    total_selected = len(selected_df)

    total_rejected = len(rejected_df)

    total_remaining = int(summary_df["Remaining"].sum())

    if total_required == 0:
        percent = 0
    else:
        percent = round(
            (total_selected / total_required) * 100,
            2
        )

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric(
        "Required",
        total_required
    )

    c2.metric(
        "Selected",
        total_selected
    )

    c3.metric(
        "Rejected",
        total_rejected
    )

    c4.metric(
        "Remaining",
        total_remaining
    )

    c5.metric(
        "Selection %",
        f"{percent}%"
    )


# ---------------------------------------------------
# Summary Chart
# ---------------------------------------------------

def summary_chart(summary_df):

    if summary_df.empty:
        return

    chart = summary_df.copy()

    chart = chart.sort_values(
        "Selected",
        ascending=False
    )

    fig = px.bar(

        chart,

        x="KEY",

        y="Selected",

        color="Remaining",

        title="Selection Summary By KEY"

    )

    fig.update_layout(

        height=550,

        xaxis_title="KEY",

        yaxis_title="Selected Stones"

    )

    st.plotly_chart(

        fig,

        use_container_width=True

    )


# ---------------------------------------------------
# Growth Distribution
# ---------------------------------------------------

def growth_chart(selected_df):

    if selected_df.empty:
        return

    if "Growth Type" not in selected_df.columns:
        return

    growth = (

        selected_df

        .groupby("Growth Type")

        .size()

        .reset_index(name="Count")

    )

    fig = px.pie(

        growth,

        names="Growth Type",

        values="Count",

        title="Growth Type Distribution"

    )

    fig.update_layout(

        height=450

    )

    st.plotly_chart(

        fig,

        use_container_width=True

    )


# ---------------------------------------------------
# Shape Distribution
# ---------------------------------------------------

def shape_chart(selected_df):

    if selected_df.empty:
        return

    shape = (

        selected_df

        .groupby("Shape")

        .size()

        .reset_index(name="Count")

    )

    fig = px.bar(

        shape,

        x="Shape",

        y="Count",

        color="Shape",

        title="Selected Shape Distribution"

    )

    fig.update_layout(

        height=500

    )

    st.plotly_chart(

        fig,

        use_container_width=True

    )


# ---------------------------------------------------
# Color Distribution
# ---------------------------------------------------

def color_chart(selected_df):

    if selected_df.empty:
        return

    color = (

        selected_df

        .groupby("Color")

        .size()

        .reset_index(name="Count")

    )

    fig = px.bar(

        color,

        x="Color",

        y="Count",

        color="Color",

        title="Selected Color Distribution"

    )

    fig.update_layout(

        height=450

    )

    st.plotly_chart(

        fig,

        use_container_width=True

    )


# ---------------------------------------------------
# Dashboard
# ---------------------------------------------------

def show_dashboard(summary_df,
                   selected_df,
                   rejected_df):

    st.divider()

    st.subheader("📊 Dashboard")

    show_metrics(

        summary_df,

        selected_df,

        rejected_df

    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        summary_chart(summary_df)

    with col2:

        growth_chart(selected_df)

    st.divider()

    col3, col4 = st.columns(2)

    with col3:

        shape_chart(selected_df)

    with col4:

        color_chart(selected_df)