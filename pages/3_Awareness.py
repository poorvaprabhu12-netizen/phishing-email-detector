import os

import pandas as pd
import streamlit as st

from style import inject_css, hero, nav_card, stat_tile, icon_html

INCIDENT_LOG_FILE = "incident_log.csv"

inject_css()

hero(
    "Awareness & Incident Response",
    "How to recognize phishing yourself, and what happens automatically when this system flags something high-risk.",
    icon="shield"
)

# =====================================================
# Awareness tips
# =====================================================
st.markdown(
    f"### {icon_html('alert-triangle', size=18, color='#0F172A')}Phishing Red Flags to Watch For", unsafe_allow_html=True)

tips = [
    ("Urgency & pressure", "Phrases like \"act now\", \"account suspended\", or \"verify immediately\" are designed to make you act before thinking."),
    ("Mismatched or lookalike links",
     "Hover over a link before clicking. \"paypal.com.verify-account.top\" is not PayPal."),
    ("Requests for credentials",
     "Legitimate organizations rarely ask you to \"confirm your password\" by email."),
    ("Generic greetings",
     "\"Dear user\" or \"Dear customer\" instead of your actual name can be a red flag."),
    ("Unexpected attachments",
     "Be especially cautious of .exe, .scr, .js files, or macro-enabled Office documents (.docm, .xlsm)."),
    ("Too good to be true",
     "Prize winnings, refunds you didn't expect, or unbelievable deals are classic bait."),
]

t_cols = st.columns(2)
for i, (title, desc) in enumerate(tips):
    with t_cols[i % 2]:
        nav_card("alert-triangle", title, desc)

st.markdown("")

# =====================================================
# How the simulated incident response works
# =====================================================
st.markdown(
    f"### {icon_html('shield', size=18, color='#0F172A')}How Incident Response Works", unsafe_allow_html=True)
st.write(
    "When the Detector scores an email as **High risk**, it triggers a simulated incident-response "
    "sequence — the same workflow a real security system would follow, shown here for transparency "
    "and for the awareness of anyone reviewing this project."
)

st.info(
    "**This is a simulation.** No real account, session, or mailbox is ever affected. "
    "In a production deployment, these steps would call Microsoft Graph API or the "
    "Google Workspace Admin SDK to take the actions for real."
)

step_cols = st.columns(3)
steps = [
    ("Isolate sender account",
     "Flags the sending account as compromised, pending investigation."),
    ("Revoke active sessions",
     "Would force sign-out on any active login sessions tied to the account."),
    ("Quarantine org-wide",
     "Would remove identical copies of the message from every mailbox in the organization."),
]
for col, (title, desc) in zip(step_cols, steps):
    with col:
        nav_card("check-circle", title, desc)

st.markdown("")

# =====================================================
# Incident log
# =====================================================
st.markdown(
    f"### {icon_html('list', size=18, color='#0F172A')}Simulated Incident Log", unsafe_allow_html=True)

if not os.path.exists(INCIDENT_LOG_FILE):
    st.info("No high-risk emails have triggered a simulated response yet.")
else:
    log = pd.read_csv(INCIDENT_LOG_FILE)
    if log.empty:
        st.info("No high-risk emails have triggered a simulated response yet.")
    else:
        s1, s2 = st.columns(2)
        stat_tile(s1, len(log), "Total Simulated Incidents")
        stat_tile(s2, log["Risk Level"].iloc[-1] if len(log)
                  else "—", "Most Recent Risk Level")

        st.markdown("")
        st.dataframe(log.iloc[::-1], use_container_width=True, hide_index=True)

        csv = log.to_csv(index=False).encode("utf-8")
        st.download_button("Download Incident Log", csv,
                           "incident_log.csv", "text/csv")
