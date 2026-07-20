import re
import os
import html
import pickle
import email
import socket
import ipaddress
from email import policy
from email.parser import BytesParser
from datetime import datetime
from urllib.parse import urlparse

import numpy as np
import pandas as pd
import requests
import streamlit as st
from scipy.sparse import hstack, csr_matrix

from style import inject_css, hero, card, verdict, risk_meter, icon_html

MODEL_ARTIFACTS_PATH = "phishing_artifacts.pkl"
HISTORY_FILE = "history.csv"
INCIDENT_LOG_FILE = "incident_log.csv"

SHORTENER_DOMAINS = {
    "bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "is.gd", "buff.ly",
    "adf.ly", "shorte.st", "rebrand.ly", "cutt.ly", "tiny.cc"
}
SUSPICIOUS_TLDS = {".xyz", ".top", ".club", ".work", ".support", ".click",
                   ".link", ".tk", ".gq", ".ml", ".cf", ".ga", ".loan", ".win"}
HIGH_RISK_EXT = {".exe", ".scr", ".bat", ".cmd", ".com",
                 ".pif", ".vbs", ".js", ".jar", ".ps1", ".msi"}
MEDIUM_RISK_EXT = {".zip", ".rar", ".7z", ".docm", ".xlsm", ".pptm", ".iso"}


# =====================================================
# Preprocessing — MUST mirror train_model.py exactly
# =====================================================
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"<.*?>", " ", text)
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_features(text, urgency_words):
    url_pattern = re.compile(r"http\S+|www\.\S+")
    text = str(text)
    lower = text.lower()

    matched_urls = url_pattern.findall(text)
    matched_urgency = [w for w in urgency_words if w in lower]

    return {
        "url_count": len(matched_urls),
        "exclaim_count": text.count("!"),
        "digit_count": sum(c.isdigit() for c in text),
        "upper_words": sum(1 for w in text.split() if w.isupper() and len(w) > 1),
        "length": len(text),
        "urgency_count": sum(lower.count(w) for w in urgency_words),
        "matched_urls": matched_urls,
        "matched_urgency": matched_urgency,
    }


def parse_eml_with_attachments(file_bytes):
    """Returns (email_text, list of attachment dicts)."""
    msg = BytesParser(policy=policy.default).parsebytes(file_bytes)
    subject = msg.get("subject", "")
    body = ""
    attachments = []

    if msg.is_multipart():
        for part in msg.walk():
            filename = part.get_filename()
            if filename:
                ext = "." + \
                    filename.rsplit(
                        ".", 1)[-1].lower() if "." in filename else ""
                attachments.append(
                    {"filename": filename, "ext": ext, "risk": rate_attachment(ext)})
                continue
            if part.get_content_type() == "text/plain" and not body:
                body = part.get_content()
        if not body:
            for part in msg.walk():
                if part.get_content_type() == "text/html":
                    body = re.sub(r"<[^<]+?>", " ", part.get_content())
                    break
    else:
        body = msg.get_content()

    return f"Subject: {subject}\n\n{body}", attachments


def rate_attachment(ext):
    if ext in HIGH_RISK_EXT:
        return "High"
    elif ext in MEDIUM_RISK_EXT:
        return "Medium"
    return "Low"


def analyze_url(url):
    """Lexical/structural red-flag analysis — no network access."""
    parsed = urlparse(url if "://" in url else "http://" + url)
    domain = parsed.netloc.lower()
    flags = []

    ip_pattern = re.compile(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$")
    host_only = domain.split(":")[0]
    if ip_pattern.match(host_only):
        flags.append("Uses a raw IP address instead of a domain name")

    if "@" in url:
        flags.append("Contains '@' — can hide the real destination")

    if domain.count(".") > 3:
        flags.append(f"Unusually many subdomains ({domain.count('.')})")

    parts = domain.split(".")
    base_domain = ".".join(parts[-2:]) if len(parts) >= 2 else domain
    if base_domain in SHORTENER_DOMAINS or domain in SHORTENER_DOMAINS:
        flags.append("Known URL shortener — real destination is hidden")

    for tld in SUSPICIOUS_TLDS:
        if domain.endswith(tld):
            flags.append(f"Uses a TLD commonly abused for phishing ({tld})")
            break

    if parsed.scheme == "http":
        flags.append("Not using HTTPS")

    if len(url) > 75:
        flags.append("Unusually long URL")

    risk = "High" if len(flags) >= 3 else "Medium" if len(
        flags) >= 1 else "Low"
    return {"url": url, "domain": domain, "flags": flags, "risk": risk}


def is_safe_to_fetch(hostname):
    """SSRF guard — refuse to fetch anything resolving to a private/internal address."""
    try:
        ip = socket.gethostbyname(hostname)
        addr = ipaddress.ip_address(ip)
        return not (addr.is_private or addr.is_loopback or addr.is_link_local
                    or addr.is_reserved or addr.is_multicast)
    except Exception:
        return False


def resolve_url(url, timeout=5):
    """Follow redirects to the final landing page — fetches headers only, never runs any content."""
    target = url if "://" in url else "http://" + url
    parsed = urlparse(target)
    if parsed.scheme not in ("http", "https"):
        return {"success": False, "error": "Unsupported URL scheme"}
    if not parsed.hostname or not is_safe_to_fetch(parsed.hostname):
        return {"success": False, "error": "Blocked — target resolves to a private/internal address"}
    try:
        resp = requests.head(
            target, allow_redirects=True, timeout=timeout,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; PhishingDetector/1.0)"}
        )
        return {"success": True, "final_url": resp.url, "status_code": resp.status_code}
    except requests.exceptions.RequestException as e:
        return {"success": False, "error": str(e)}


def highlight_text(text, urgency_words):
    """Wraps URLs and urgency phrases in colored <mark> tags for display."""
    escaped = html.escape(text)

    url_pattern = re.compile(r"http\S+|www\.\S+")
    escaped = url_pattern.sub(
        lambda m: f'<mark style="background:#FEE2E2;color:#B91C1C;padding:1px 4px;border-radius:4px;">{m.group()}</mark>',
        escaped
    )

    for word in sorted(urgency_words, key=len, reverse=True):
        pattern = re.compile(re.escape(word), re.IGNORECASE)
        escaped = pattern.sub(
            lambda m: f'<mark style="background:#FEF3C7;color:#B45309;padding:1px 4px;border-radius:4px;">{m.group()}</mark>',
            escaped
        )

    return escaped


@st.cache_resource
def load_artifacts():
    with open(MODEL_ARTIFACTS_PATH, "rb") as f:
        return pickle.load(f)


def predict_all(email_text, artifacts):
    required_keys = ["vectorizer", "logistic", "random_forest", "naive_bayes", "neural_network",
                     "feature_names", "urgency_words", "max_chars", "log_min", "log_max"]
    missing = [k for k in required_keys if k not in artifacts]
    if missing:
        st.error(
            f"phishing_artifacts.pkl is missing expected key(s): {missing}. "
            f"Keys found: {list(artifacts.keys())}. Re-run train_model.py."
        )
        st.stop()

    max_chars = artifacts["max_chars"]
    urgency_words = artifacts["urgency_words"]
    feature_names = artifacts["feature_names"]
    log_min = artifacts["log_min"]
    log_max = artifacts["log_max"]

    raw_text = str(email_text)[:max_chars]
    cleaned = clean_text(raw_text)

    raw_features = extract_features(raw_text, urgency_words)
    feature_vec = np.array([raw_features[name]
                           for name in feature_names], dtype=np.float64)

    log_vec = np.log1p(feature_vec)
    scaled_vec = (log_vec - log_min) / (log_max - log_min + 1e-9)
    scaled_vec = np.clip(scaled_vec, 0, 1)

    X_tfidf = artifacts["vectorizer"].transform([cleaned])
    X_handcrafted = csr_matrix(scaled_vec.reshape(1, -1).astype(np.float32))
    X = hstack([X_tfidf, X_handcrafted]).tocsr()

    model_map = {
        "Logistic Regression": artifacts["logistic"],
        "Random Forest": artifacts["random_forest"],
        "Naive Bayes": artifacts["naive_bayes"],
        "Neural Network": artifacts["neural_network"],
    }

    results = {}
    probabilities = {}
    for name, model in model_map.items():
        pred = int(model.predict(X)[0])
        results[name] = pred
        if hasattr(model, "predict_proba"):
            probabilities[name] = float(model.predict_proba(X)[0][1])
        else:
            probabilities[name] = float(pred)

    return results, probabilities, raw_features, X_tfidf, cleaned


def majority_vote(results):
    votes = list(results.values())
    phishing_votes = sum(votes)
    safe_votes = len(votes) - phishing_votes
    if phishing_votes > safe_votes:
        return 1
    elif safe_votes > phishing_votes:
        return 0
    else:
        return results.get("Logistic Regression", 0)


def get_top_contributors(X_tfidf, vectorizer, logistic_model, top_n=6):
    """Which specific TF-IDF words in THIS email pushed the prediction toward phishing/safe."""
    coefs = logistic_model.coef_[0]
    feature_names = vectorizer.get_feature_names_out()

    row = X_tfidf.tocoo()
    contributions = [(feature_names[col], row.data[i] * coefs[col])
                     for i, col in enumerate(row.col)]

    contributions.sort(key=lambda x: x[1], reverse=True)
    top_phishing = [w for w, c in contributions if c > 0][:top_n]
    top_safe = [w for w, c in contributions[::-1] if c < 0][:top_n]
    return top_phishing, top_safe


def save_history_entry(email_text, prediction_text):
    new_entry = pd.DataFrame({
        "Date": [datetime.now().strftime("%d-%m-%Y %H:%M:%S")],
        "Input": [email_text[:100]],
        "Prediction": [prediction_text]
    })
    if os.path.exists(HISTORY_FILE):
        history = pd.read_csv(HISTORY_FILE)
        history = pd.concat([history, new_entry], ignore_index=True)
    else:
        history = new_entry
    history.to_csv(HISTORY_FILE, index=False)


def simulate_incident_response(email_text, risk_label):
    """
    SIMULATION ONLY. Logs what a real incident-response system would do,
    without making any real API calls or touching any real account, session,
    or mailbox. A production version would call Microsoft Graph API /
    Google Workspace Admin SDK here instead.
    """
    actions = [
        {"action": "Isolate sender account",
            "status": "Simulated — no real account affected"},
        {"action": "Revoke active access sessions",
            "status": "Simulated — no real sessions affected"},
        {"action": "Quarantine identical messages org-wide",
            "status": "Simulated — no real mailbox affected"},
    ]

    log_entry = pd.DataFrame({
        "Date": [datetime.now().strftime("%d-%m-%Y %H:%M:%S")],
        "Email Preview": [email_text[:80]],
        "Risk Level": [risk_label],
        "Actions Simulated": ["; ".join(a["action"] for a in actions)],
    })
    if os.path.exists(INCIDENT_LOG_FILE):
        log = pd.read_csv(INCIDENT_LOG_FILE)
        log = pd.concat([log, log_entry], ignore_index=True)
    else:
        log = log_entry
    log.to_csv(INCIDENT_LOG_FILE, index=False)

    return actions


# =====================================================
# Page
# =====================================================
inject_css()

hero(
    "Phishing Email Detector",
    "Paste text or upload a file — get a risk score, an explanation, and a full breakdown "
    "from four models running under the hood.",
    icon="shield"
)

artifacts = load_artifacts()

input_mode = st.radio("Input method", [
                      "Paste Text", "Upload File"], horizontal=True, label_visibility="collapsed")

email_text = ""
attachments = []

if input_mode == "Paste Text":
    email_text = st.text_area(
        "Email content",
        placeholder="Paste the full email text here (subject + body)...",
        height=220,
        label_visibility="collapsed"
    )
else:
    uploaded_file = st.file_uploader("Upload a .txt or .eml file", type=[
                                     "txt", "eml"], label_visibility="collapsed")
    if uploaded_file is not None:
        if uploaded_file.name.lower().endswith(".eml"):
            email_text, attachments = parse_eml_with_attachments(
                uploaded_file.read())
        else:
            email_text = uploaded_file.read().decode("utf-8", errors="ignore")
        with st.expander("Preview loaded content"):
            st.text(email_text[:1000])

if st.button("Analyze Email", use_container_width=True, type="primary"):

    if not email_text.strip():
        st.warning("Please paste some email content or upload a file first.")
        st.stop()

    with st.spinner("Running models..."):
        all_results, probabilities, raw_features, X_tfidf, cleaned = predict_all(
            email_text, artifacts)
        top_phishing, top_safe = get_top_contributors(
            X_tfidf, artifacts["vectorizer"], artifacts["logistic"])

    prediction = majority_vote(all_results)
    prediction_text = "PHISHING" if prediction == 1 else "SAFE"
    save_history_entry(email_text, prediction_text)

    avg_prob = sum(probabilities.values()) / len(probabilities)
    if avg_prob < 0.4:
        risk_label = "Low"
    elif avg_prob < 0.7:
        risk_label = "Medium"
    else:
        risk_label = "High"

    st.markdown("### Results")

    if prediction == 1:
        verdict("PHISHING DETECTED",
                "This email shows patterns consistent with phishing attempts.", real=False)
    else:
        verdict(
            "LOOKS SAFE", "This email does not show strong phishing indicators.", real=True)

    risk_meter(avg_prob, risk_label)

    if risk_label == "High":
        st.markdown(
            f"### {icon_html('alert-triangle', size=18, color='#B91C1C')}Simulated Incident Response", unsafe_allow_html=True)
        st.warning(
            "SIMULATION ONLY — this does not call any real API and does not affect any real "
            "account, session, or mailbox. In a production deployment, this step would call "
            "Microsoft Graph API or the Google Workspace Admin SDK to take these actions for real."
        )
        actions = simulate_incident_response(email_text, risk_label)
        with st.container(border=True):
            for a in actions:
                st.markdown(
                    f'<div style="display:flex;justify-content:space-between;align-items:center;padding:0.5rem 0;'
                    f'border-bottom:1px solid #F1F5F9;">'
                    f'<span style="color:#0F172A;font-weight:600;">{a["action"]}</span>'
                    f'<span style="background:#F1F5F9;color:#475569;padding:3px 10px;border-radius:6px;'
                    f'font-size:0.8rem;font-weight:600;">{a["status"]}</span>'
                    f'</div>', unsafe_allow_html=True
                )

    col1, col2 = st.columns(2)
    with col1:
        card("Structural Signals", [
            ("Links found", raw_features["url_count"]),
            ("Urgency phrases", raw_features["urgency_count"]),
            ("ALL-CAPS words", raw_features["upper_words"]),
            ("Exclamation marks", raw_features["exclaim_count"]),
        ], icon="alert-triangle")
    with col2:
        card("Email Statistics", [
            ("Characters analyzed", raw_features["length"]),
            ("Word count", len(email_text.split())),
            ("Model agreement",
             f"{sum(all_results.values())}/4 flagged phishing"),
        ], icon="file-text")

    st.markdown(
        f"### {icon_html('info', size=18, color='#0F172A')}Why This Prediction", unsafe_allow_html=True)
    exp_col1, exp_col2 = st.columns(2)
    with exp_col1:
        st.markdown("**Words pushing toward PHISHING:**")
        if top_phishing:
            st.markdown(" ".join(
                f'<span style="background:#FEE2E2;color:#B91C1C;padding:2px 8px;border-radius:6px;margin:2px;display:inline-block;font-size:0.85rem;">{w}</span>'
                for w in top_phishing
            ), unsafe_allow_html=True)
        else:
            st.caption("No strong phishing-indicative words found.")
    with exp_col2:
        st.markdown("**Words pushing toward SAFE:**")
        if top_safe:
            st.markdown(" ".join(
                f'<span style="background:#DCFCE7;color:#15803D;padding:2px 8px;border-radius:6px;margin:2px;display:inline-block;font-size:0.85rem;">{w}</span>'
                for w in top_safe
            ), unsafe_allow_html=True)
        else:
            st.caption("No strong safe-indicative words found.")

    if raw_features["matched_urgency"]:
        st.markdown(
            f"**Urgency phrases detected:** {', '.join(sorted(set(raw_features['matched_urgency'])))}")
    if raw_features["matched_urls"]:
        st.markdown(
            f"**Links detected:** {len(raw_features['matched_urls'])} found")

    st.markdown(
        f"### {icon_html('search', size=18, color='#0F172A')}Highlighted Email", unsafe_allow_html=True)
    st.caption("Red = links, Yellow = urgency/pressure language")
    highlighted = highlight_text(email_text[:2000], artifacts["urgency_words"])
    st.markdown(
        f'<div style="background:#F9FAFB;border:1px solid #E2E8F0;border-radius:10px;'
        f'padding:1rem 1.2rem;white-space:pre-wrap;font-size:0.9rem;line-height:1.6;max-height:400px;overflow-y:auto;">{highlighted}</div>',
        unsafe_allow_html=True
    )

    # =====================================================
    # Link Analysis
    # =====================================================
    if raw_features["matched_urls"]:
        st.markdown(
            f"### {icon_html('link', size=18, color='#0F172A')}Link Analysis", unsafe_allow_html=True)
        st.caption(
            "Structural red flags only — no ML domain-age lookup, since reliable free WHOIS access doesn't exist.")

        risk_colors = {"Low": ("#DCFCE7", "#15803D"), "Medium": (
            "#FEF3C7", "#B45309"), "High": ("#FEE2E2", "#B91C1C")}

        # de-duplicate, keep order
        for i, url in enumerate(dict.fromkeys(raw_features["matched_urls"])):
            result = analyze_url(url)
            bg, fg = risk_colors[result["risk"]]

            with st.container(border=True):
                lc1, lc2 = st.columns([3, 1])
                with lc1:
                    st.markdown(f"**{result['url'][:80]}**")
                    if result["flags"]:
                        for flag in result["flags"]:
                            st.markdown(f"- {flag}")
                    else:
                        st.caption("No structural red flags detected.")
                with lc2:
                    st.markdown(
                        f'<span style="background:{bg};color:{fg};padding:4px 12px;border-radius:8px;'
                        f'font-weight:700;font-size:0.85rem;float:right;">{result["risk"]} Risk</span>',
                        unsafe_allow_html=True
                    )
                    if st.button("Resolve final destination", key=f"resolve_{i}", use_container_width=True):
                        with st.spinner("Following redirects..."):
                            resolved = resolve_url(url)
                        if resolved["success"]:
                            st.success(f"Lands at: {resolved['final_url']}")
                        else:
                            st.warning(
                                f"Could not resolve: {resolved['error']}")

    # =====================================================
    # Attachment Analysis
    # =====================================================
    if attachments:
        st.markdown(
            f"### {icon_html('file-text', size=18, color='#0F172A')}Attachment Analysis", unsafe_allow_html=True)
        st.caption(
            "Filename/extension risk flagging only — no execution or content scanning is performed.")

        risk_colors = {"Low": ("#DCFCE7", "#15803D"), "Medium": (
            "#FEF3C7", "#B45309"), "High": ("#FEE2E2", "#B91C1C")}
        for att in attachments:
            bg, fg = risk_colors[att["risk"]]
            st.markdown(
                f'<div style="display:flex;justify-content:space-between;align-items:center;'
                f'background:#F9FAFB;border:1px solid #E2E8F0;border-radius:8px;padding:0.6rem 1rem;margin-bottom:0.5rem;">'
                f'<span style="color:#0F172A;font-weight:600;">{att["filename"]}</span>'
                f'<span style="background:{bg};color:{fg};padding:3px 10px;border-radius:6px;font-weight:700;font-size:0.8rem;">{att["risk"]} Risk</span>'
                f'</div>', unsafe_allow_html=True
            )
