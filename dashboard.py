import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
from datetime import datetime

# --- Page Configuration ---
st.set_page_config(
    page_title="AuditLog AI | Premium Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS for Premium Look ---
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stMetric {
        background-color: #1e2130;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    .stExpander {
        border: 1px solid #30363d;
        border-radius: 8px;
        background-color: #161b22;
        margin-bottom: 10px;
    }
    .severity-high { color: #ff4b4b; font-weight: bold; }
    .severity-med { color: #ffa500; font-weight: bold; }
    .severity-low { color: #00ff00; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

def load_data():
    try:
        conn = sqlite3.connect('logs_analysis.db')
        df = pd.read_sql_query("SELECT * FROM issues ORDER BY timestamp DESC", conn)
        conn.close()
        return df
    except Exception:
        return pd.DataFrame()

# --- Sidebar ---
with st.sidebar:
    st.image("https://laravel.com/img/logomark.min.svg", width=50)
    st.title("Settings")
    st.info("Monitoring Laravel logs in real-time with AI analysis.")
    
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.rerun()
    
    st.divider()
    st.subheader("Auto-Refresh")
    refresh_rate = st.slider("Refresh rate (seconds)", 5, 60, 10)
    # Note: In a real app we'd use a timer or streamlit-autorefresh component

# --- Header ---
st.markdown("<h1 style='text-align: center; color: #FF2D20;'>🛡️ AuditLog AI Control Center</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #888;'>Advanced Log Monitoring & AI-Powered Resolution</p>", unsafe_allow_html=True)

df = load_data()

if not df.empty:
    # --- Metrics ---
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Total Issues", len(df))
    with m2:
        critical_count = len(df[df['severity'] >= 8])
        st.metric("Critical Errors", critical_count, delta=f"{critical_count} Urgent", delta_color="inverse")
    with m3:
        unique_sources = df['source_file'].nunique()
        st.metric("Monitored Files", unique_sources)
    with m4:
        top_cat = df['category'].mode()[0] if not df['category'].empty else "N/A"
        st.metric("Top Category", top_cat)

    st.divider()

    # --- Filters ---
    f1, f2, f3 = st.columns([2, 2, 2])
    with f1:
        src_filter = st.multiselect("Filter by Source", options=list(df['source_file'].unique()), default=list(df['source_file'].unique()))
    with f2:
        cat_filter = st.multiselect("Filter by Category", options=list(df['category'].unique()), default=list(df['category'].unique()))
    with f3:
        sev_min, sev_max = st.select_slider("Severity Range", options=range(1, 11), value=(1, 10))

    # Apply Filters
    filtered = df[
        (df['source_file'].isin(src_filter)) & 
        (df['category'].isin(cat_filter)) &
        (df['severity'] >= sev_min) &
        (df['severity'] <= sev_max)
    ]

    # --- Content ---
    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.subheader("Recent Issues")
        if filtered.empty:
            st.warning("No logs match the current filters.")
        for _, row in filtered.iterrows():
            sev_class = "severity-high" if row['severity'] >= 7 else "severity-med" if row['severity'] >= 4 else "severity-low"
            
            with st.expander(f"[{row['timestamp']}] {row['category']} - {row['summary'][:60]}..."):
                c1, c2 = st.columns([3, 1])
                with c1:
                    st.markdown(f"**Source:** `{row['source_file']}`")
                with c2:
                    st.markdown(f"**Severity:** <span class='{sev_class}'>{row['severity']}/10</span>", unsafe_allow_html=True)
                
                st.markdown("### 📝 Raw Log")
                st.code(row['raw_log'], language='text')
                
                st.markdown("### 🤖 AI Suggested Fix")
                st.success(row['suggested_fix'])

    with col_right:
        st.subheader("Analytics")
        # Severity Chart
        fig_sev = px.histogram(df, x="severity", nbins=10, title="Severity Distribution", color_discrete_sequence=['#FF2D20'])
        fig_sev.update_layout(template="plotly_dark", margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig_sev, use_container_width=True)

        # Category Chart
        cat_counts = df['category'].value_counts().reset_index()
        fig_cat = px.pie(cat_counts, values='count', names='category', title="Issues by Category")
        fig_cat.update_layout(template="plotly_dark", margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig_cat, use_container_width=True)

else:
    st.success("✨ Everything is running smoothly. No issues detected in monitored logs.")
    if st.button("Refresh"): st.rerun()