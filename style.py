"""
Shared UI styling for the Fake News Detector app.

Usage in any page (app.py or pages/*.py), near the top:

    from style import inject_css, hero, icon_html

    inject_css()
    hero("Detector", "Check a news article's credibility in seconds.", icon="search")

For headers inside a page, use icon_html() with st.markdown(..., unsafe_allow_html=True):

    st.markdown(f"### {icon_html('target')} Project Objective", unsafe_allow_html=True)
"""

import streamlit as st

# =====================================================
# Icon set — thin-stroke SVGs (Feather-style), single color via currentColor
# =====================================================
_ICONS = {
    "info": '<circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line>',
    "target": '<circle cx="12" cy="12" r="10"></circle><circle cx="12" cy="12" r="6"></circle><circle cx="12" cy="12" r="2"></circle>',
    "cpu": '<rect x="4" y="4" width="16" height="16" rx="2" ry="2"></rect><rect x="9" y="9" width="6" height="6"></rect><line x1="9" y1="1" x2="9" y2="4"></line><line x1="15" y1="1" x2="15" y2="4"></line><line x1="9" y1="20" x2="9" y2="23"></line><line x1="15" y1="20" x2="15" y2="23"></line><line x1="20" y1="9" x2="23" y2="9"></line><line x1="20" y1="14" x2="23" y2="14"></line><line x1="1" y1="9" x2="4" y2="9"></line><line x1="1" y1="14" x2="4" y2="14"></line>',
    "book": '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"></path><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"></path>',
    "settings": '<circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"></path>',
    "check-circle": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline>',
    "x-circle": '<circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line>',
    "trending-up": '<polyline points="23 6 13.5 15.5 8.5 10.5 1 18"></polyline><polyline points="17 6 23 6 23 12"></polyline>',
    "user": '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle>',
    "bar-chart": '<line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line>',
    "download": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line>',
    "link": '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"></path><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"></path>',
    "file-text": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line>',
    "search": '<circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>',
    "alert-triangle": '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line>',
    "award": '<circle cx="12" cy="8" r="7"></circle><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"></polyline>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"></ellipse><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"></path><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"></path>',
    "globe": '<circle cx="12" cy="12" r="10"></circle><line x1="2" y1="12" x2="22" y2="12"></line><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path>',
    "list": '<line x1="8" y1="6" x2="21" y2="6"></line><line x1="8" y1="12" x2="21" y2="12"></line><line x1="8" y1="18" x2="21" y2="18"></line><line x1="3" y1="6" x2="3.01" y2="6"></line><line x1="3" y1="12" x2="3.01" y2="12"></line><line x1="3" y1="18" x2="3.01" y2="18"></line>',
    "upload": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="17 8 12 3 7 8"></polyline><line x1="12" y1="3" x2="12" y2="15"></line>',
    "newspaper": '<path d="M4 22h16a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2H8a2 2 0 0 0-2 2v16a2 2 0 0 1-2 2Zm0 0a2 2 0 0 1-2-2v-9c0-1.1.9-2 2-2h2"></path><path d="M18 14h-8"></path><path d="M15 18h-5"></path><path d="M10 6h8v4h-8V6Z"></path>',
}


def icon_svg(name, size=18, color="currentColor", stroke_width=2):
    path = _ICONS.get(name, _ICONS["info"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{stroke_width}" '
        f'stroke-linecap="round" stroke-linejoin="round">{path}</svg>'
    )


def icon_html(name, size=18, color="currentColor"):
    """An inline icon, for embedding in markdown/headers."""
    svg = icon_svg(name, size=size, color=color)
    return f'<span style="display:inline-flex;vertical-align:-3px;margin-right:8px;">{svg}</span>'


# =====================================================
# CSS — inject once per page
# =====================================================
_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    #MainMenu, footer {visibility: hidden;}

    /* Soft professional background */
    .stApp {
        background: linear-gradient(180deg, #F8FAFC 0%, #F1F5F9 100%);
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1000px;
    }

    /* Hero header — deep slate/indigo, corporate */
    .hero {
        background: linear-gradient(135deg, #0F172A 0%, #0D9488 55%, #7C3AED 100%);
        padding: 2.2rem 2rem;
        border-radius: 16px;
        margin-bottom: 1.8rem;
        box-shadow: 0 10px 30px rgba(13, 148, 136, 0.18);
    }
    .hero h1 {
        color: white;
        font-size: 2rem;
        font-weight: 800;
        margin: 0;
        display: flex;
        align-items: center;
    }
    .hero p {
        color: rgba(255,255,255,0.82);
        font-size: 0.98rem;
        margin: 0.5rem 0 0 0;
    }

    /* Generic card */
    .card {
        background: #ffffff;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1.3rem 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
    }
    .card h4 {
        margin-top: 0;
        margin-bottom: 0.7rem;
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #64748B;
        font-weight: 700;
        display: flex;
        align-items: center;
    }
    .card-row {
        display: flex;
        justify-content: space-between;
        padding: 0.35rem 0;
        border-bottom: 1px solid #F1F5F9;
        font-size: 0.95rem;
    }
    .card-row:last-child { border-bottom: none; }
    .card-row .label { color: #64748B; font-weight: 500; }
    .card-row .value { color: #0F172A; font-weight: 600; text-align: right; }

    /* Badges */
    .badge {
        display: inline-flex;
        align-items: center;
        padding: 0.35rem 0.9rem;
        border-radius: 8px;
        font-weight: 600;
        font-size: 0.85rem;
    }
    .badge-trusted { background: #ECFDF5; color: #15803D; border: 1px solid #BBF7D0; }
    .badge-unknown { background: #FFFBEB; color: #B45309; border: 1px solid #FDE68A; }
    .badge-none    { background: #F1F5F9; color: #475569; border: 1px solid #E2E8F0; }

    /* Verdict banner */
    .verdict {
        border-radius: 14px;
        padding: 1.6rem 1.8rem;
        text-align: center;
        margin: 0.5rem 0 1.3rem 0;
    }
    .verdict-real { background: #F0FDF4; border: 1px solid #BBF7D0; }
    .verdict-fake { background: #FEF2F2; border: 1px solid #FECACA; }
    .verdict-icon { display: flex; justify-content: center; margin-bottom: 0.3rem; }
    .verdict-title { font-size: 1.3rem; font-weight: 800; margin: 0.2rem 0; }
    .verdict-real .verdict-title { color: #15803D; }
    .verdict-fake .verdict-title { color: #B91C1C; }
    .verdict-sub { color: #475569; font-size: 0.92rem; margin: 0; }

    /* Stat tiles */
    .stat-tile {
        background: #ffffff;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 0.9rem 0.5rem;
        text-align: center;
    }
    .stat-tile .stat-num { font-size: 1.35rem; font-weight: 800; color: #0F172A; }
    .stat-tile .stat-label { font-size: 0.75rem; color: #64748B; text-transform: uppercase; letter-spacing: 0.03em; }

    /* Nav cards on the home page */
    .nav-card {
        background: #ffffff;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1.1rem 1.3rem;
        margin-bottom: 0.9rem;
        box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
        transition: box-shadow 0.15s ease, transform 0.15s ease;
    }
    .nav-card:hover {
        box-shadow: 0 6px 16px rgba(67, 56, 202, 0.12);
        transform: translateY(-2px);
    }
    .nav-card .nav-icon {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 34px;
        height: 34px;
        border-radius: 8px;
        background: #EEF2FF;
        color: #4338CA;
        margin-bottom: 0.5rem;
    }
    .nav-card h5 { margin: 0.2rem 0 0.2rem 0; font-size: 1rem; font-weight: 700; color: #0F172A; }
    .nav-card p { margin: 0; font-size: 0.83rem; color: #64748B; }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #F8FAFC;
        border-right: 1px solid #E2E8F0;
    }

    /* Sidebar navigation links — force explicit colors so they stay
       readable even if the phone's dark mode overrides default text color */
    section[data-testid="stSidebar"] a,
    section[data-testid="stSidebar"] a span,
    section[data-testid="stSidebar"] a p {
        color: #334155 !important;
    }
    section[data-testid="stSidebar"] a svg {
        color: #334155 !important;
        fill: #334155 !important;
    }
    section[data-testid="stSidebar"] a:hover,
    section[data-testid="stSidebar"] a:hover span {
        color: #4338CA !important;
    }
    /* Currently active page — bold and darkest */
    section[data-testid="stSidebar"] a[aria-current="page"],
    section[data-testid="stSidebar"] a[aria-current="page"] span,
    section[data-testid="stSidebar"] a[aria-current="page"] p {
        color: #0F172A !important;
        font-weight: 700 !important;
    }
    section[data-testid="stSidebar"] a[aria-current="page"] svg {
        color: #0F172A !important;
        fill: #0F172A !important;
    }

    div.stButton > button {
        border-radius: 8px;
        font-weight: 600;
        padding: 0.6rem 0;
        background: #ffffff !important;
        color: #0F172A !important;
        border: 1px solid #E2E8F0 !important;
    }
    div.stButton > button:hover {
        border-color: #0D9488 !important;
        color: #0D9488 !important;
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #0D9488, #7C3AED) !important;
        color: #ffffff !important;
        border: none !important;
    }
    div.stButton > button[kind="primary"]:hover {
        color: #ffffff !important;
        filter: brightness(1.08);
    }
    div.stButton > button p {
        color: inherit !important;
    }

    /* =====================================================
       Mobile responsiveness — phones and small tablets.
       Streamlit already stacks st.columns() automatically on
       narrow screens; this tunes spacing/sizing so the stacked
       result doesn't look oversized or cramped.
       ===================================================== */
    @media (max-width: 640px) {
        .block-container {
            padding-top: 1.2rem;
            padding-left: 0.9rem;
            padding-right: 0.9rem;
        }

        .hero {
            padding: 1.4rem 1.2rem;
            border-radius: 12px;
        }
        .hero h1 {
            font-size: 1.35rem;
            flex-wrap: wrap;
            line-height: 1.3;
        }
        .hero h1 svg {
            width: 20px !important;
            height: 20px !important;
        }
        .hero p {
            font-size: 0.85rem;
        }

        .card {
            padding: 1rem 1.1rem;
        }
        .card h4 {
            font-size: 0.78rem;
        }
        .card-row {
            flex-wrap: wrap;
            font-size: 0.88rem;
        }
        .card-row .value {
            text-align: left;
            width: 100%;
            margin-top: 0.1rem;
        }

        .badge {
            font-size: 0.78rem;
            padding: 0.3rem 0.7rem;
        }

        .verdict {
            padding: 1.2rem 1rem;
        }
        .verdict-title {
            font-size: 1.1rem;
        }
        .verdict-sub {
            font-size: 0.85rem;
        }

        .stat-tile {
            padding: 0.7rem 0.3rem;
        }
        .stat-tile .stat-num {
            font-size: 1.1rem;
        }
        .stat-tile .stat-label {
            font-size: 0.68rem;
        }

        .nav-card {
            padding: 0.95rem 1.1rem;
        }
        .nav-card h5 {
            font-size: 0.95rem;
        }
        .nav-card p {
            font-size: 0.8rem;
        }

        div.stButton > button {
            font-size: 0.88rem;
        }
    }
</style>
"""


def inject_css():
    """Call once near the top of every page."""
    st.markdown(_CSS, unsafe_allow_html=True)


def hero(title, subtitle, icon=None):
    icon_part = icon_html(icon, size=26, color="white") if icon else ""
    st.markdown(f"""
    <div class="hero">
        <h1>{icon_part}{title}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def card(title, rows, icon=None):
    """rows: list of (label, value) tuples"""
    icon_part = icon_html(icon, size=15, color="#64748B") if icon else ""
    rows_html = "".join(
        f'<div class="card-row"><span class="label">{label}</span><span class="value">{value}</span></div>'
        for label, value in rows
    )
    st.markdown(f"""
    <div class="card">
        <h4>{icon_part}{title}</h4>
        {rows_html}
    </div>
    """, unsafe_allow_html=True)


def badge(text, kind="unknown", icon=None):
    """kind: 'trusted' | 'unknown' | 'none'"""
    icon_part = icon_html(icon, size=14) if icon else ""
    st.markdown(
        f'<span class="badge badge-{kind}">{icon_part}{text}</span>', unsafe_allow_html=True)


def verdict(title, subtitle, real=True):
    cls = "verdict-real" if real else "verdict-fake"
    icon_name = "check-circle" if real else "x-circle"
    color = "#15803D" if real else "#B91C1C"
    st.markdown(f"""
    <div class="verdict {cls}">
        <div class="verdict-icon">{icon_svg(icon_name, size=34, color=color, stroke_width=2)}</div>
        <div class="verdict-title">{title}</div>
        <p class="verdict-sub">{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def stat_tile(col, value, label):
    col.markdown(f"""
    <div class="stat-tile">
        <div class="stat-num">{value}</div>
        <div class="stat-label">{label}</div>
    </div>
    """, unsafe_allow_html=True)


def performance_bar(label, value, color):
    """value: 0.0-1.0. color: hex string."""
    pct = max(0, min(100, round(value * 100)))
    st.markdown(f"""
    <div style="margin-bottom:1rem;">
        <div style="display:flex;justify-content:space-between;margin-bottom:0.3rem;">
            <span style="font-weight:700;color:#0F172A;font-size:0.92rem;">{label}</span>
            <span style="font-weight:700;color:{color};font-size:0.92rem;">{pct}%</span>
        </div>
        <div style="height:10px;border-radius:6px;background:#F1F5F9;overflow:hidden;">
            <div style="height:100%;width:{pct}%;border-radius:6px;
                        background:{color};"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def nav_card(icon, title, description):
    st.markdown(f"""
    <div class="nav-card">
        <div class="nav-icon">{icon_svg(icon, size=18)}</div>
        <h5>{title}</h5>
        <p>{description}</p>
    </div>
    """, unsafe_allow_html=True)


def risk_meter(score, label):
    """score: 0.0-1.0 phishing probability. label: 'Low' | 'Medium' | 'High'."""
    pct = max(0, min(100, round(score * 100)))
    color = {"Low": "#16A34A", "Medium": "#D97706",
             "High": "#DC2626"}.get(label, "#64748B")
    st.markdown(f"""
    <div style="margin:0.5rem 0 1rem 0;">
        <div style="display:flex;justify-content:space-between;margin-bottom:0.4rem;">
            <span style="font-weight:700;color:{color};font-size:1rem;">{label} Risk</span>
            <span style="color:#64748B;font-size:0.85rem;">{pct}% phishing probability</span>
        </div>
        <div style="position:relative;height:10px;border-radius:6px;
                    background:linear-gradient(90deg,#16A34A 0%,#D97706 50%,#DC2626 100%);">
            <div style="position:absolute;top:-4px;left:{pct}%;transform:translateX(-50%);
                        width:3px;height:18px;background:#0F172A;border-radius:2px;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)
