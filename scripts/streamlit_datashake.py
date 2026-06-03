import streamlit as st
import requests
import httpx
import json
import time
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter
from typing import Any

# ── PAGE CONFIG ──────────────────────────────────────────
st.set_page_config(
    page_title="Bolt Intelligence Dashboard",
    page_icon="💊",
    layout="wide",
)

# ── STYLING ──────────────────────────────────────────────
# Colours extracted from brand slide:
#   Dark forest green  : #1a3a1a  (header blocks)
#   Medium green       : #2d5a2d  (accents)
#   Light green bg     : #e8f5e8  (slide background)
#   Bright green text  : #4caf50  (category labels)
#   Near-black text    : #1a1a1a
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Calibri:wght@400;700&family=Franklin+Gothic+Medium&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;600;700;800&family=Oswald:wght@600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Source Sans 3', 'Calibri', sans-serif;
        background-color: #e8f5e8;
        color: #1a1a1a;
    }
    .stApp { background-color: #e8f5e8; }

    h1, h2, h3 { font-family: 'Oswald', 'Franklin Gothic Medium', sans-serif; color: #1a3a1a; }

    .dashboard-title {
        font-family: 'Oswald', sans-serif;
        font-size: 2.8rem;
        font-weight: 700;
        color: #1a3a1a;
        margin-bottom: 0.2rem;
        letter-spacing: -0.01em;
    }
    .dashboard-sub {
        color: #2d5a2d;
        font-size: 0.9rem;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin-bottom: 2rem;
        font-weight: 600;
    }
    .metric-card {
        background: #ffffff;
        border: 2px solid #1a3a1a;
        border-radius: 8px;
        padding: 1.2rem 1.5rem;
        text-align: center;
    }
    .metric-number {
        font-family: 'Oswald', sans-serif;
        font-size: 2rem;
        font-weight: 700;
        color: #1a3a1a;
    }
    .metric-label {
        font-size: 0.75rem;
        color: #2d5a2d;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        font-weight: 600;
    }
    .stButton > button {
        background-color: #1a3a1a;
        color: #ffffff;
        font-family: 'Source Sans 3', sans-serif;
        font-weight: 700;
        border: none;
        border-radius: 6px;
        padding: 0.6rem 1.5rem;
        width: 100%;
        font-size: 0.95rem;
        letter-spacing: 0.03em;
    }
    .stButton > button:hover { background-color: #2d5a2d; }
    .stTextInput > div > input {
        background: #ffffff !important;
        border: 2px solid #1a3a1a !important;
        color: #1a1a1a !important;
        border-radius: 6px !important;
        font-family: 'Source Sans 3', sans-serif !important;
    }
    .stCheckbox label { color: #1a1a1a !important; font-weight: 600; }
    .stDataFrame { border: 2px solid #1a3a1a; border-radius: 8px; }
    .stTabs [data-baseweb="tab"] {
        font-family: 'Source Sans 3', sans-serif;
        font-weight: 700;
        color: #2d5a2d;
        font-size: 1rem;
    }
    .stTabs [aria-selected="true"] { color: #1a3a1a !important; border-bottom: 3px solid #1a3a1a !important; }
    .status-pill { display: inline-block; padding: 0.25rem 0.8rem; border-radius: 4px; font-size: 0.78rem; font-weight: 700; }
    .status-ok   { background: #c8e6c9; color: #1a3a1a; border: 1px solid #1a3a1a; }
    .status-err  { background: #ffcdd2; color: #b71c1c; border: 1px solid #b71c1c; }
    .status-wait { background: #fff9c4; color: #5a4a00; border: 1px solid #f9a825; }
    div[data-testid="stSidebarContent"] {
        background: #1a3a1a;
        border-right: none;
    }
    div[data-testid="stSidebarContent"] label,
    div[data-testid="stSidebarContent"] p,
    div[data-testid="stSidebarContent"] span { color: #e8f5e8 !important; }
    div[data-testid="stSidebarContent"] .stTextInput > div > input {
        background: #ffffff !important;
        border: 1px solid #4caf50 !important;
        color: #1a1a1a !important;
        font-weight: 600 !important;
    }
    div[data-testid="stSidebarContent"] .stTextInput > div > input::placeholder {
        color: #888888 !important;
    }
    div[data-testid="stSidebarContent"] .stButton > button {
        background: #4caf50 !important;
        color: #1a3a1a !important;
    }
    .stTextInput > div > input::placeholder { color: #888888 !important; }
    .stTextInput > div > input { color: #1a1a1a !important; font-weight: 600 !important; }
    .section-header {
        font-family: 'Oswald', sans-serif;
        font-size: 1.1rem;
        font-weight: 700;
        color: #ffffff;
        background-color: #1a3a1a;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin: 1.5rem 0 0.8rem;
        padding: 0.5rem 0.8rem;
        border-radius: 4px;
    }
    .insight-card {
        background: #ffffff;
        border: 2px solid #1a3a1a;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.8rem;
    }
    .insight-title {
        font-family: 'Oswald', sans-serif;
        font-size: 0.85rem;
        color: #4caf50;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-bottom: 0.3rem;
        font-weight: 700;
    }
    .insight-value { font-size: 1.1rem; color: #1a1a1a; }
</style>
""", unsafe_allow_html=True)

# ── PLOTLY THEME ─────────────────────────────────────────
PLOT_THEME = dict(
    paper_bgcolor="#e8f5e8",
    plot_bgcolor="#ffffff",
    font=dict(family="Source Sans 3, Calibri, sans-serif", color="#1a1a1a"),
    colorway=["#1a3a1a", "#4caf50", "#f9a825", "#81c784", "#fdd835", "#2d5a2d", "#a5d6a7", "#fff176"],
)

def styled_fig(fig):
    fig.update_layout(**PLOT_THEME, margin=dict(l=20, r=20, t=40, b=20))
    fig.update_xaxes(gridcolor="#c8e6c9", zerolinecolor="#a5d6a7", color="#1a1a1a")
    fig.update_yaxes(gridcolor="#c8e6c9", zerolinecolor="#a5d6a7", color="#1a1a1a")
    return fig

# ── SESSION STATE ────────────────────────────────────────
if "df_ecom" not in st.session_state:   st.session_state.df_ecom   = None
if "df_social" not in st.session_state: st.session_state.df_social = None

# ── SIDEBAR ──────────────────────────────────────────────
with st.sidebar:
    st.markdown('''<div style="margin-bottom:1.2rem;padding-bottom:1rem;border-bottom:1px solid #2d5a2d;">
        <img src="https://www.boltinsight.com/figma/logos/bolt-logo.svg" style="height:36px;filter:brightness(0) invert(1);" />
    </div>''', unsafe_allow_html=True)
    st.markdown('<div style="font-family:Oswald,sans-serif;font-size:1.1rem;font-weight:700;color:#e8f5e8;margin-bottom:1rem;letter-spacing:0.08em;">⚙️ CONFIG</div>', unsafe_allow_html=True)
    api_key       = st.text_input("Datashake API Key", type="password", placeholder="your_api_key_here")
    webhook_token = st.text_input("Webhook.site Token", value="f0691d27-aa59-4aed-977f-3606956a4544")
    keyword       = st.text_input("Search Keyword", value="GLP-1 active users")

    st.markdown('<div class="section-header">🛒 Ecommerce Sites</div>', unsafe_allow_html=True)
    use_amazon  = st.checkbox("Amazon",  value=True)
    use_walmart = st.checkbox("Walmart", value=True)
    use_target  = st.checkbox("Target",  value=True)
    use_lowes   = st.checkbox("Lowes",   value=True)
    use_costco  = st.checkbox("Costco",  value=True)

    st.markdown('<div class="section-header">📱 Social Platforms</div>', unsafe_allow_html=True)
    use_reddit    = st.checkbox("Reddit",    value=True)
    use_twitter   = st.checkbox("Twitter/X", value=True)
    use_youtube   = st.checkbox("YouTube",   value=True)
    use_tiktok    = st.checkbox("TikTok",    value=True)
    use_instagram = st.checkbox("Instagram", value=True)
    use_facebook  = st.checkbox("Facebook",  value=True)

# ── HEADER ───────────────────────────────────────────────
st.markdown(f'''
<div style="display:flex;align-items:center;gap:1.2rem;margin-bottom:0.2rem;">
    <img src="https://www.boltinsight.com/figma/logos/bolt-logo.svg" style="height:52px;" />
    <div>
        <div class="dashboard-title" style="margin-bottom:0;">Intelligence Dashboard</div>
        <div class="dashboard-sub" style="margin-bottom:0;">Ecommerce + Social Listening · Powered by Datashake</div>
    </div>
</div>
<hr style="border:none;border-top:2px solid #1a3a1a;margin:0.8rem 0 1.5rem;" />
''', unsafe_allow_html=True)

# ── API HELPERS ──────────────────────────────────────────
SOCIAL_BASE = "https://platform.datashake.com/social-search/api/v2"

def ecom_headers(k):   return {"x-api-key": k, "Content-Type": "application/json"}
def social_headers(k): return {"x-api-key": k, "Accept": "application/json"}

def build_searches(kw, sites):
    k = kw.replace(" ", "+")
    all_sites = {
        "Amazon":  f"https://www.amazon.com/s?k={k}",
        "Walmart": f"https://www.walmart.com/search?q={k}",
        "Target":  f"https://www.target.com/s?searchTerm={k}",
        "Lowes":   f"https://www.lowes.com/search?searchTerm={k}",
        "Costco":  f"https://www.costco.com/CatalogSearch?keyword={k}",
    }
    return [{"site": s, "url": u} for s, u in all_sites.items() if s in sites]

def submit_search(site, url, key, cb):
    r = requests.post("https://ecommerce-api.datashake.com/search",
                      headers=ecom_headers(key),
                      data=json.dumps({"url": url, "callback": cb, "page": 1, "per_page": 100}))
    return r.json()

def fetch_from_webhook(token, expected, max_wait=600, interval=8, prog=None, stxt=None):
    elapsed, seen, payloads = 0, set(), []
    while elapsed < max_wait:
        items = requests.get(f"https://webhook.site/token/{token}/requests",
                             params={"sorting": "newest", "per_page": 20}).json().get("data", [])
        for item in items:
            if item["uuid"] not in seen:
                seen.add(item["uuid"])
                try: payloads.append(json.loads(item["content"]))
                except: pass
        if stxt: stxt.markdown(f'<span class="status-pill status-wait">⏳ {elapsed}s — {len(payloads)}/{expected} received</span>', unsafe_allow_html=True)
        if prog:  prog.progress(min(len(payloads) / expected, 1.0))
        if len(payloads) >= expected: return payloads
        time.sleep(interval); elapsed += interval
    return payloads

def list_social(key):
    with httpx.Client(timeout=60) as c:
        r = c.get(f"{SOCIAL_BASE}/requests/", headers=social_headers(key), params={"page": 1, "per_page": 25})
        r.raise_for_status(); return r.json()

def get_social(key, rid):
    with httpx.Client(timeout=60) as c:
        r = c.get(f"{SOCIAL_BASE}/requests/{rid}", headers=social_headers(key))
        r.raise_for_status(); return r.json()

def download_jsonl(url):
    with httpx.Client(timeout=120, follow_redirects=True) as c:
        r = c.get(url); r.raise_for_status()
    return [json.loads(l) for l in r.text.strip().split("\n") if l.strip()]

def safe_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(dtype=float)

def render_table(df, url_cols):
    """Render a clean scrollable HTML table with hyperlinks in URL columns."""
    def cell(col, val):
        if col in url_cols and not pd.isna(val) and str(val).strip():
            return f'<td><a href="{val}" target="_blank" style="color:#1a3a1a;font-weight:600;text-decoration:underline;word-break:break-all;">{val}</a></td>'
        return f'<td style="white-space:nowrap;">{val}</td>'

    header = "".join(f"<th>{c}</th>" for c in df.columns)
    rows   = "".join(
        "<tr>" + "".join(cell(c, row[c]) for c in df.columns) + "</tr>"
        for _, row in df.iterrows()
    )
    html = f"""
    <div style="overflow-x:auto;overflow-y:auto;max-height:500px;border:2px solid #1a3a1a;border-radius:8px;">
      <table style="border-collapse:collapse;width:100%;font-family:'Source Sans 3',sans-serif;font-size:0.85rem;">
        <thead>
          <tr style="background:#1a3a1a;color:#ffffff;position:sticky;top:0;z-index:1;">
            {header}
          </tr>
        </thead>
        <tbody>
          {rows}
        </tbody>
      </table>
    </div>
    <style>
      table td, table th {{ padding: 0.45rem 0.75rem; border-bottom: 1px solid #c8e6c9; white-space: nowrap; text-align: left; }}
      table tbody tr:hover {{ background: #f1f8f1; }}
      table tbody tr:nth-child(even) {{ background: #f9fdf9; }}
    </style>
    """
    return html

# ── TABS ─────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["🛒  Ecommerce", "📱  Social Listening", "📊  Analysis"])

# ════════════════════════════════════════════════════════
# TAB 1 — ECOMMERCE
# ════════════════════════════════════════════════════════
with tab1:
    selected_sites = [s for s, v in {
        "Amazon": use_amazon, "Walmart": use_walmart,
        "Target": use_target, "Lowes": use_lowes, "Costco": use_costco
    }.items() if v]

    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"**Searching:** `{keyword}` across **{len(selected_sites)} sites** → {', '.join(selected_sites)}")
    with col2:
        run_ecom = st.button("🚀 Run Ecommerce Search")

    if run_ecom:
        if not api_key:
            st.error("⚠️ Enter your Datashake API key in the sidebar.")
        elif not selected_sites:
            st.error("⚠️ Select at least one site.")
        else:
            cb = f"https://webhook.site/{webhook_token}"
            searches = build_searches(keyword, selected_sites)

            st.markdown('<div class="section-header">Submitting Requests</div>', unsafe_allow_html=True)
            cols = st.columns(len(searches))
            for i, s in enumerate(searches):
                with cols[i]:
                    res = submit_search(s["site"], s["url"], api_key, cb)
                    ok  = res.get("status") == "accepted"
                    st.markdown(f"""<div class="metric-card">
                        <div style="font-size:0.8rem;color:#aaa;margin-bottom:0.3rem">{s['site']}</div>
                        <span class="status-pill {'status-ok' if ok else 'status-err'}">{res.get('status','?')}</span>
                    </div>""", unsafe_allow_html=True)

            st.markdown('<div class="section-header">Waiting for Results</div>', unsafe_allow_html=True)
            prog = st.progress(0.0); stxt = st.empty()
            payloads = fetch_from_webhook(webhook_token, len(searches), prog=prog, stxt=stxt)
            stxt.markdown('<span class="status-pill status-ok">✅ All callbacks received!</span>', unsafe_allow_html=True)

            # Combine all results — DO NOT overwrite source, use what API returns
            all_results = []
            for payload in payloads:
                all_results.extend(payload.get("results", []))

            if all_results:
                st.session_state.df_ecom = pd.DataFrame(all_results)
            else:
                st.warning("No results returned.")

    # ── Always render from session state (persists across tab switches) ──
    if st.session_state.df_ecom is not None:
        df_all = st.session_state.df_ecom
        st.markdown('<div class="section-header">Results</div>', unsafe_allow_html=True)
        src_counts = df_all["source"].value_counts().sort_index()
        badges = "".join([
            f'<div style="display:inline-flex;flex-direction:column;align-items:center;background:#ffffff;border:2px solid #1a3a1a;border-radius:8px;padding:0.4rem 1rem;margin-right:0.5rem;">'
            f'<span style="font-family:Oswald,sans-serif;font-size:1.3rem;font-weight:700;color:#1a3a1a;line-height:1;">{count}</span>'
            f'<span style="font-size:0.7rem;color:#2d5a2d;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">{str(site).capitalize()}</span>'
            f'</div>'
            for site, count in src_counts.items()
        ])
        badges += (
            f'<div style="display:inline-flex;flex-direction:column;align-items:center;background:#1a3a1a;border-radius:8px;padding:0.4rem 1rem;">'
            f'<span style="font-family:Oswald,sans-serif;font-size:1.3rem;font-weight:700;color:#ffffff;line-height:1;">{len(df_all)}</span>'
            f'<span style="font-size:0.7rem;color:#a5d6a7;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">Total</span>'
            f'</div>'
        )
        st.markdown(f'<div style="display:flex;flex-wrap:wrap;gap:0.3rem;margin-bottom:1rem;align-items:center;">{badges}</div>', unsafe_allow_html=True)
        st.html(render_table(df_all, ["url", "source_base_url"]))
        st.download_button("⬇️ Download CSV", df_all.to_csv(index=False).encode(), "glp1_ecommerce.csv", "text/csv")

# ════════════════════════════════════════════════════════
# TAB 2 — SOCIAL LISTENING
# ════════════════════════════════════════════════════════
with tab2:
    selected_platforms = [p for p, v in {
        "reddit": use_reddit, "twitter": use_twitter, "youtube": use_youtube,
        "tiktok": use_tiktok, "instagram": use_instagram, "facebook": use_facebook
    }.items() if v]

    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"**Searching:** `{keyword}` across **{len(selected_platforms)} platforms** → {', '.join(selected_platforms)}")
    with col2:
        run_social = st.button("🚀 Run Social Fetch")

    if run_social:
        if not api_key:
            st.error("⚠️ Enter your Datashake API key in the sidebar.")
        elif not selected_platforms:
            st.error("⚠️ Select at least one platform.")
        else:
            try:
                with st.spinner("Fetching social requests..."):
                    listing = list_social(api_key)

                # Find first completed request matching keyword & selected platforms
                matched = None
                for req in listing.get("requests", []):
                    req_platforms = req.get("platform", [])
                    if isinstance(req_platforms, str):
                        req_platforms = [req_platforms]
                    if req.get("status") == "completed":
                        matched = req
                        break

                if not matched:
                    st.warning("⚠️ No completed social requests found. Please run a social search in Datashake first.")
                else:
                    rid = matched["request_id"]
                    detail = get_social(api_key, rid)

                    icols = st.columns(3)
                    with icols[0]:
                        st.markdown(f"""<div class="metric-card"><div class="metric-label">Query</div>
                            <div style="color:#1a1a1a;margin-top:0.3rem;font-weight:600">{detail.get('query','N/A')}</div></div>""", unsafe_allow_html=True)
                    with icols[1]:
                        status = detail.get("status", "unknown")
                        st.markdown(f"""<div class="metric-card"><div class="metric-label">Status</div>
                            <div style="margin-top:0.4rem"><span class="status-pill {'status-ok' if status=='completed' else 'status-wait'}">{status}</span></div></div>""", unsafe_allow_html=True)
                    with icols[2]:
                        plats = detail.get('platform', 'N/A')
                        if isinstance(plats, list): plats = ', '.join(plats)
                        st.markdown(f"""<div class="metric-card"><div class="metric-label">Platforms</div>
                            <div style="color:#1a1a1a;margin-top:0.3rem;font-weight:600">{plats}</div></div>""", unsafe_allow_html=True)

                    json_url = next(e["url"] for e in detail["exports"] if e["type"] == "json")
                    with st.spinner("Downloading results..."):
                        records = download_jsonl(json_url)

                    # Filter by selected platforms if platform column exists
                    df_social = pd.json_normalize(records) if records else pd.DataFrame()
                    if "platform" in df_social.columns and selected_platforms:
                        df_social = df_social[df_social["platform"].str.lower().isin(selected_platforms)]

                    st.session_state.df_social = df_social

            except Exception as e:
                st.error(f"❌ Error: {e}")

    # ── Always render from session state (persists across tab switches) ──
    if st.session_state.df_social is not None:
        df_s = st.session_state.df_social
        st.markdown(f'<div class="section-header">Results — {len(df_s)} posts</div>', unsafe_allow_html=True)
        st.html(render_table(df_s, ["url", "alias_url", "parent_url", "author.url"]))
        st.download_button("⬇️ Download CSV", df_s.to_csv(index=False).encode(), "glp1_social.csv", "text/csv")

# ════════════════════════════════════════════════════════
# TAB 3 — ANALYSIS
# ════════════════════════════════════════════════════════
with tab3:
    df_ecom   = st.session_state.df_ecom
    df_social = st.session_state.df_social

    if df_ecom is None and df_social is None:
        st.info("💡 Run Ecommerce Search and/or Social Fetch first, then come back here for analysis.")
    else:
        # ── ECOMMERCE ANALYSIS ────────────────────────────────
        if df_ecom is not None:
            st.markdown('<div class="section-header">🛒 Ecommerce Analysis</div>', unsafe_allow_html=True)

            df_ecom["full_price_num"]    = safe_numeric(df_ecom, "full_price")
            df_ecom["reduced_price_num"] = safe_numeric(df_ecom, "reduced_price")
            df_ecom["rating_num"]        = safe_numeric(df_ecom, "rating")
            df_ecom["review_count_num"]  = safe_numeric(df_ecom, "review_count")
            df_ecom["ranking_num"]       = safe_numeric(df_ecom, "ranking")

            # KPI row
            k1, k2, k3, k4 = st.columns(4)
            avg_price  = df_ecom["full_price_num"].mean()
            avg_rating = df_ecom["rating_num"].mean()
            total_reviews = df_ecom["review_count_num"].sum()
            pct_sponsored = (df_ecom["sponsored"].astype(str).str.lower() == "true").mean() * 100 if "sponsored" in df_ecom.columns else 0

            for col, val, label in zip(
                [k1, k2, k3, k4],
                [f"${avg_price:.2f}" if not pd.isna(avg_price) else "N/A",
                 f"{avg_rating:.1f} ★"  if not pd.isna(avg_rating) else "N/A",
                 f"{int(total_reviews):,}" if not pd.isna(total_reviews) else "N/A",
                 f"{pct_sponsored:.0f}%"],
                ["Avg Price", "Avg Rating", "Total Reviews", "Sponsored %"]
            ):
                with col:
                    st.markdown(f"""<div class="metric-card">
                        <div class="metric-number">{val}</div>
                        <div class="metric-label">{label}</div>
                    </div>""", unsafe_allow_html=True)

            st.markdown("####")
            c1, c2 = st.columns(2)

            # 1. Avg price by site
            with c1:
                price_by_site = df_ecom.groupby("source")["full_price_num"].mean().reset_index()
                price_by_site.columns = ["Site", "Avg Price"]
                fig = px.bar(price_by_site, x="Site", y="Avg Price", title="💰 Avg Price by Site", text_auto=".2f")
                st.plotly_chart(styled_fig(fig), use_container_width=True)

            # 2. Sponsored vs organic per site
            with c2:
                if "sponsored" in df_ecom.columns:
                    df_ecom["is_sponsored"] = df_ecom["sponsored"].astype(str).str.lower().map({"true": "Sponsored", "false": "Organic"}).fillna("Organic")
                    sp = df_ecom.groupby(["source", "is_sponsored"]).size().reset_index(name="count")
                    fig = px.bar(sp, x="source", y="count", color="is_sponsored", barmode="group",
                                 title="📢 Sponsored vs Organic by Site",
                                 color_discrete_map={"Sponsored": "#f9a825", "Organic": "#1a3a1a"})
                    st.plotly_chart(styled_fig(fig), use_container_width=True)

            c3, c4 = st.columns(2)

            # 3. Rating vs Review count (hidden gems)
            with c3:
                scatter_df = df_ecom.dropna(subset=["rating_num", "review_count_num"])
                if not scatter_df.empty:
                    fig = px.scatter(scatter_df, x="review_count_num", y="rating_num",
                                     color="source", hover_data=["name"] if "name" in scatter_df.columns else None,
                                     title="💎 Rating vs Review Count (Hidden Gems = top-left)",
                                     labels={"review_count_num": "Review Count", "rating_num": "Rating"})
                    st.plotly_chart(styled_fig(fig), use_container_width=True)

            # 4. Top 10 products by review count
            with c4:
                top_reviewed = df_ecom.dropna(subset=["review_count_num"]).nlargest(10, "review_count_num")
                if not top_reviewed.empty and "name" in top_reviewed.columns:
                    top_reviewed["short_name"] = top_reviewed["name"].str[:40]
                    fig = px.bar(top_reviewed, x="review_count_num", y="short_name",
                                 orientation="h", title="🏆 Top 10 Most Reviewed Products",
                                 labels={"review_count_num": "Reviews", "short_name": ""})
                    fig.update_layout(yaxis=dict(autorange="reversed"))
                    st.plotly_chart(styled_fig(fig), use_container_width=True)

            # 5. Bestseller breakdown
            if "bestseller" in df_ecom.columns:
                c5, c6 = st.columns(2)
                with c5:
                    bs = df_ecom.groupby("source")["bestseller"].apply(
                        lambda x: (x.astype(str).str.lower() == "true").sum()
                    ).reset_index()
                    bs.columns = ["Site", "Bestsellers"]
                    fig = px.bar(bs, x="Site", y="Bestsellers", title="⭐ Bestseller Count by Site")
                    st.plotly_chart(styled_fig(fig), use_container_width=True)

                with c6:
                    # Price discount analysis
                    df_ecom["discount_pct"] = ((df_ecom["full_price_num"] - df_ecom["reduced_price_num"]) / df_ecom["full_price_num"] * 100).clip(0)
                    disc = df_ecom.dropna(subset=["discount_pct"])
                    if not disc.empty:
                        fig = px.box(disc, x="source", y="discount_pct",
                                     title="🏷️ Discount % Distribution by Site",
                                     labels={"discount_pct": "Discount %", "source": "Source"})
                        st.plotly_chart(styled_fig(fig), use_container_width=True)

        # ── SOCIAL ANALYSIS ───────────────────────────────────
        if df_social is not None and not df_social.empty:
            st.markdown('<div class="section-header">📱 Social Listening Analysis</div>', unsafe_allow_html=True)

            eng_cols = {c: c.replace("engagement.", "") for c in df_social.columns if c.startswith("engagement.")}
            for orig, short in eng_cols.items():
                df_social[orig] = safe_numeric(df_social, orig)

            # KPI row
            total_posts     = len(df_social)
            total_likes     = df_social.get("engagement.like_count",    pd.Series(dtype=float)).sum()
            total_shares    = df_social.get("engagement.share_count",   pd.Series(dtype=float)).sum()
            total_comments  = df_social.get("engagement.comment_count", pd.Series(dtype=float)).sum()

            k1, k2, k3, k4 = st.columns(4)
            for col, val, label in zip(
                [k1, k2, k3, k4],
                [f"{total_posts:,}", f"{int(total_likes):,}", f"{int(total_shares):,}", f"{int(total_comments):,}"],
                ["Total Posts", "Total Likes", "Total Shares", "Total Comments"]
            ):
                with col:
                    st.markdown(f"""<div class="metric-card">
                        <div class="metric-number">{val}</div>
                        <div class="metric-label">{label}</div>
                    </div>""", unsafe_allow_html=True)

            st.markdown("####")
            c1, c2 = st.columns(2)

            # 1. Posts by platform
            with c1:
                if "platform" in df_social.columns:
                    plat = df_social["platform"].value_counts().reset_index()
                    plat.columns = ["Platform", "Posts"]
                    fig = px.pie(plat, names="Platform", values="Posts", title="📱 Posts by Platform", hole=0.4)
                    st.plotly_chart(styled_fig(fig), use_container_width=True)

            # 2. Engagement breakdown
            with c2:
                eng_totals = {
                    label: df_social[col].sum()
                    for col, label in [
                        ("engagement.like_count",    "Likes"),
                        ("engagement.share_count",   "Shares"),
                        ("engagement.comment_count", "Comments"),
                        ("engagement.repost_count",  "Reposts"),
                        ("engagement.view_count",    "Views"),
                    ] if col in df_social.columns
                }
                if eng_totals:
                    eng_df = pd.DataFrame(list(eng_totals.items()), columns=["Type", "Count"])
                    bar_colors = ["#1a3a1a", "#4caf50", "#f9a825", "#2d5a2d", "#fdd835"]
                    fig = px.bar(eng_df, x="Type", y="Count", title="❤️ Total Engagement Breakdown",
                                 color="Type", color_discrete_sequence=bar_colors)
                    fig.update_layout(showlegend=False)
                    st.plotly_chart(styled_fig(fig), use_container_width=True)

            c3, c4 = st.columns(2)

            # 3. Top authors by engagement
            with c3:
                if "author.username" in df_social.columns and "engagement.like_count" in df_social.columns:
                    top_authors = df_social.groupby("author.username")["engagement.like_count"].sum().nlargest(10).reset_index()
                    top_authors.columns = ["Author", "Total Likes"]
                    fig = px.bar(top_authors, x="Total Likes", y="Author", orientation="h",
                                 title="👤 Top 10 Authors by Likes")
                    fig.update_layout(yaxis=dict(autorange="reversed"))
                    st.plotly_chart(styled_fig(fig), use_container_width=True)

            # 4. Timeline of posts
            with c4:
                if "timestamp" in df_social.columns:
                    df_social["date"] = pd.to_datetime(df_social["timestamp"], errors="coerce").dt.date
                    timeline = df_social.groupby("date").size().reset_index(name="Posts")
                    fig = px.line(timeline, x="date", y="Posts", title="📅 Post Volume Over Time")
                    fig.update_traces(line_color="#4caf50")
                    st.plotly_chart(styled_fig(fig), use_container_width=True)

            # 5. Top hashtags
            if "hashtags" in df_social.columns:
                all_tags = []
                for tags in df_social["hashtags"].dropna():
                    if isinstance(tags, list): all_tags.extend(tags)
                    elif isinstance(tags, str) and tags.startswith("["): 
                        try: all_tags.extend(json.loads(tags))
                        except: pass
                if all_tags:
                    tag_counts = Counter(all_tags).most_common(15)
                    tag_df = pd.DataFrame(tag_counts, columns=["Hashtag", "Count"])
                    fig = px.bar(tag_df, x="Count", y="Hashtag", orientation="h", title="# Top 15 Hashtags")
                    fig.update_layout(yaxis=dict(autorange="reversed"))
                    st.plotly_chart(styled_fig(fig), use_container_width=True)

            # 6. Content type breakdown
            if "content_type" in df_social.columns:
                ct = df_social["content_type"].value_counts().reset_index()
                ct.columns = ["Content Type", "Count"]
                fig = px.pie(ct, names="Content Type", values="Count", title="📝 Content Type Breakdown", hole=0.4)
                st.plotly_chart(styled_fig(fig), use_container_width=True)

            # 7. Verified vs non-verified
            if "author.verified" in df_social.columns:
                c5, c6 = st.columns(2)
                with c5:
                    ver = df_social["author.verified"].value_counts().reset_index()
                    ver.columns = ["Verified", "Count"]
                    ver["Verified"] = ver["Verified"].map({True: "✅ Verified", False: "Regular"})
                    fig = px.pie(ver, names="Verified", values="Count", title="✅ Verified vs Regular Authors", hole=0.4,
                                 color_discrete_map={"✅ Verified": "#1a3a1a", "Regular": "#f9a825"})
                    st.plotly_chart(styled_fig(fig), use_container_width=True)

                # 8. Language breakdown
                with c6:
                    if "lang" in df_social.columns:
                        lang = df_social["lang"].value_counts().head(10).reset_index()
                        lang.columns = ["Language", "Posts"]
                        fig = px.bar(lang, x="Language", y="Posts", title="🌍 Top Languages")
                        st.plotly_chart(styled_fig(fig), use_container_width=True)

        # ── CROSS ANALYSIS ────────────────────────────────────
        if df_ecom is not None and df_social is not None and not df_social.empty:
            st.markdown('<div class="section-header">🔗 Cross Analysis — Ecommerce × Social</div>', unsafe_allow_html=True)

            c1, c2 = st.columns(2)

            with c1:
                # Social platform vs ecommerce site product count
                if "platform" in df_social.columns and "source" in df_ecom.columns:
                    st.markdown('<div class="insight-card"><div class="insight-title">Social Platforms Driving Conversation</div>', unsafe_allow_html=True)
                    top_platform = df_social["platform"].value_counts().idxmax()
                    top_site     = df_ecom["source"].value_counts().idxmax()
                    st.markdown(f'<div class="insight-value">📱 Most active platform: <b>{top_platform}</b></div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="insight-value">🛒 Most products found on: <b>{top_site}</b></div></div>', unsafe_allow_html=True)

            with c2:
                # Avg rating vs social engagement correlation hint
                if "rating_num" in df_ecom.columns and "engagement.like_count" in df_social.columns:
                    avg_rating_all = df_ecom["rating_num"].mean()
                    avg_likes      = df_social["engagement.like_count"].mean()
                    st.markdown(f"""<div class="insight-card">
                        <div class="insight-title">Key Metrics Summary</div>
                        <div class="insight-value">⭐ Avg product rating: <b>{avg_rating_all:.2f}</b></div>
                        <div class="insight-value">❤️ Avg social likes/post: <b>{avg_likes:,.0f}</b></div>
                    </div>""", unsafe_allow_html=True)

            # Side-by-side: ecommerce review count vs social post count by site
            if "source" in df_ecom.columns:
                ecom_counts  = df_ecom.groupby("source").size().reset_index(name="Products Found")
                social_count = len(df_social)

                fig = go.Figure()
                fig.add_trace(go.Bar(name="Products Found", x=ecom_counts["source"], y=ecom_counts["Products Found"], marker_color="#4caf50"))
                fig.add_hline(y=social_count, line_dash="dot", line_color="#f9a825",
                              annotation_text=f"Social Posts: {social_count}", annotation_position="top right")
                fig.update_layout(title="📊 Products per Site vs Total Social Posts", **PLOT_THEME, margin=dict(l=20,r=20,t=40,b=20))
                st.plotly_chart(fig, use_container_width=True)

        # Download both
        if df_ecom is not None or df_social is not None:
            st.markdown('<div class="section-header">⬇️ Downloads</div>', unsafe_allow_html=True)
            dcols = st.columns(2)
            if df_ecom is not None:
                with dcols[0]:
                    st.download_button("⬇️ Ecommerce CSV", df_ecom.to_csv(index=False).encode(), "glp1_ecommerce.csv", "text/csv")
            if df_social is not None:
                with dcols[1]:
                    st.download_button("⬇️ Social CSV", df_social.to_csv(index=False).encode(), "glp1_social.csv", "text/csv")