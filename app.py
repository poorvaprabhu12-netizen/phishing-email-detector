import os

import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

from style import inject_css, hero, stat_tile

st.set_page_config(
    page_title="AI Phishing Email Detector",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


def dashboard():
    inject_css()

    hero(
        "AI Phishing Email Detector",
        "A cyber-security student project that combines TF-IDF text analysis with "
        "structural signals (URLs, urgency language, formatting) across four models "
        "— Logistic Regression, Random Forest, Naive Bayes, and a Neural Network.",
        icon="shield"
    )

    if os.path.exists("history.csv"):
        history_df = pd.read_csv("history.csv")
    else:
        history_df = pd.DataFrame(columns=["Date", "Input", "Prediction"])

    phishing_count = int((history_df["Prediction"] == "PHISHING").sum()) if len(
        history_df) else 0
    safe_count = int(len(history_df) - phishing_count)

    st.markdown("### Overview")
    s1, s2, s3 = st.columns(3)
    stat_tile(s1, len(history_df), "Emails Scanned")
    stat_tile(s2, phishing_count, "Flagged Phishing")
    stat_tile(s3, safe_count, "Flagged Safe")

    st.markdown("")

    st.markdown("### Scan History")
    if len(history_df) == 0:
        st.info("No scans yet. Head to the Detector page to analyze your first email.")
    else:
        with st.container(border=True):
            fig, ax = plt.subplots(figsize=(10, 3.8))
            colors = ["#E29FF2", "#650A67"]
            bars = ax.barh(["Safe", "Phishing"], [
                           safe_count, phishing_count], color=colors, height=0.5, zorder=3)
            for bar, val in zip(bars, [safe_count, phishing_count]):
                ax.text(bar.get_width() + max(1, max(safe_count, phishing_count)) * 0.02,
                        bar.get_y() + bar.get_height() / 2, str(val),
                        va="center", fontsize=10, fontweight="bold", color="#111827")
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.spines["left"].set_color("#0A0B0B")
            ax.spines["bottom"].set_color("#101212")
            ax.tick_params(colors="#374151", labelsize=10)
            ax.grid(axis="x", color="#0B0B0C", zorder=0)
            fig.patch.set_alpha(0.0)
            ax.set_facecolor("none")
            st.pyplot(fig, use_container_width=True)


# =====================================================
# Central navigation — simplified to 3 pages
# =====================================================
pages = {
    "dashboard": st.Page(dashboard, title="Dashboard", icon=":material/dashboard:", default=True),
    "detector": st.Page("pages/1_Detector.py", title="Detector", icon=":material/shield:"),
    "history": st.Page("pages/2_History.py", title="History", icon=":material/history:"),
    "awareness": st.Page("pages/3_Awareness.py", title="Awareness", icon=":material/emergency_home:"),
}

pg = st.navigation(list(pages.values()))
pg.run()
