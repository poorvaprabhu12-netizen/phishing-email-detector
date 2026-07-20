import os

import pandas as pd
import streamlit as st

from style import inject_css, hero, stat_tile, icon_html

inject_css()

hero(
    "Prediction History",
    "Every email you've analyzed, with filtering and export.",
    icon="list"
)

history_file = "history.csv"

if not os.path.exists(history_file):
    st.info("No prediction history available yet — analyze an email on the Detector page first.")
    st.stop()

history = pd.read_csv(history_file)

if history.empty:
    st.info("No prediction history available yet — analyze an email on the Detector page first.")
    st.stop()

phishing_count = int((history["Prediction"] == "PHISHING").sum())
safe_count = int((history["Prediction"] == "SAFE").sum())

st.markdown("### Summary")
s1, s2, s3 = st.columns(3)
stat_tile(s1, len(history), "Total Checked")
stat_tile(s2, phishing_count, "Phishing")
stat_tile(s3, safe_count, "Safe")

st.markdown("")

f_col, d_col, c_col = st.columns([1.4, 1, 1])

with f_col:
    filter_choice = st.selectbox(
        "Filter", ["All", "PHISHING", "SAFE"], label_visibility="collapsed")

filtered = history if filter_choice == "All" else history[history["Prediction"] == filter_choice]

with d_col:
    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button("Download", csv, "email_history.csv",
                       "text/csv", use_container_width=True)

with c_col:
    clear_clicked = st.button("Clear History", use_container_width=True)

if clear_clicked:
    pd.DataFrame(columns=["Date", "Input", "Prediction"]
                 ).to_csv(history_file, index=False)
    st.success("History cleared successfully.")
    st.rerun()

st.markdown(
    f"### {icon_html('list', size=18, color='#0F172A')}Records", unsafe_allow_html=True)

if filtered.empty:
    st.info("No records match this filter.")
else:
    st.dataframe(filtered.iloc[::-1],
                 use_container_width=True, hide_index=True)
