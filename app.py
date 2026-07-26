
import streamlit as st
from styles import CSS
from core.loader import load_master, load_party
from core.filters import run_filters
from core.selection_engine import run_selection
from core.dashboard import show_dashboard
from core.exporter import export_excel, get_download_button

st.set_page_config(page_title="Auto Stone Selection", page_icon="💎", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)
st.title("💎 Auto Stone Selection System")

col1, col2 = st.columns(2)
with col1:
    master_file = st.file_uploader("Upload Master Report", type=["xlsx"])
with col2:
    party_file = st.file_uploader("Upload Party File", type=["xlsx"])

run = st.button("🚀 Start Selection", use_container_width=True)

if run:
    if master_file is None or party_file is None:
        st.error("Please upload both files.")
        st.stop()

    progress = st.progress(0, text="Loading files...")

    try:
        master_df = load_master(master_file)
        progress.progress(20, text="Master loaded")

        party_df = load_party(party_file)
        progress.progress(40, text="Party loaded")

        filtered_df, rejected_filter = run_filters(party_df)
        progress.progress(60, text="Filtering completed")

        selected_df, rejected_select, summary_df = run_selection(master_df, filtered_df)
        progress.progress(80, text="Selection completed")

        if not rejected_filter.empty:
            rejected_df = rejected_filter.copy()
            if not rejected_select.empty:
                import pandas as pd
                rejected_df = pd.concat([rejected_df, rejected_select], ignore_index=True)
        else:
            rejected_df = rejected_select

        progress.progress(100, text="Done")

        show_dashboard(summary_df, selected_df, rejected_df)

        t1, t2, t3 = st.tabs(["Selected Stones", "Rejected Stones", "Summary"])

        with t1:
            st.dataframe(selected_df, use_container_width=True, height=500)

        with t2:
            st.dataframe(rejected_df, use_container_width=True, height=500)

        with t3:
            st.dataframe(summary_df, use_container_width=True)

        excel = export_excel(selected_df, rejected_df, summary_df)
        get_download_button(st, excel)

        st.success("Auto Selection Completed Successfully!")

    except Exception as e:
        st.exception(e)
