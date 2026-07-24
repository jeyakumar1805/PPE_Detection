import streamlit as st
from datetime import datetime, timedelta
from dashboard_api import get

st.set_page_config(
    page_title="PPE Safety Monitoring",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom dark theme
st.markdown("""
<style>
    [data-testid="stAppViewContainer"] {
        background-color: #0A0D12;
        color: #E5E7EB;
    }
    [data-testid="stSidebar"] {
        background-color: #12161F;
    }
    .metric-card {
        background-color: #1A1F2B;
        border: 1px solid #262C3A;
        border-radius: 14px;
        padding: 20px;
    }
</style>
""", unsafe_allow_html=True)

st.title("🛡️ PPE Safety Monitoring Dashboard")
st.markdown("Real-time compliance monitoring and analytics")

# Sidebar
with st.sidebar:
    st.header("Dashboard Controls")
    
    days_window = st.slider("Analytics window (days)", 1, 90, 7)
    refresh_interval = st.selectbox("Auto-refresh interval", [5, 10, 15, 30])
    
    if st.button("🔄 Refresh Now"):
        st.rerun()

# Main dashboard
col1, col2, col3, col4 = st.columns(4)

try:
    stats = get("/stats", params={"days": days_window}).json()
    
    with col1:
        st.metric("Violations Today", stats.get("total_violations_today", 0), delta="↑ +0" if stats.get("total_violations_today", 0) > 0 else "↓ -0")
    
    with col2:
        st.metric("Compliance Rate", f"{stats.get('compliance_pct', 0):.1f}%")
    
    with col3:
        st.metric("Violation Types", len(stats.get("by_type", {})))
    
    with col4:
        st.metric("Trend Window", f"{stats.get('window_days', 7)}d")
except Exception as e:
    st.error(f"Failed to load stats: {e}")

st.divider()

# Violations by type chart
try:
    if stats and stats.get("by_type"):
        st.subheader("Violations by Type")
        import pandas as pd
        import plotly.graph_objects as go
        
        data = pd.DataFrame([
            {"Type": k, "Count": v}
            for k, v in stats.get("by_type", {}).items()
        ])
        
        fig = go.Figure(data=[
            go.Bar(x=data["Type"], y=data["Count"], marker_color="#5B7FFF")
        ])
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#1A1F2B",
            plot_bgcolor="#0A0D12",
            font={"color": "#E5E7EB"},
            height=350,
        )
        st.plotly_chart(fig, use_container_width=True)
except Exception as e:
    st.warning(f"Chart rendering: {e}")

# Recent violations table
st.subheader("Recent Violations")
try:
    response = get("/violations", params={"page": 1, "page_size": 10})
    violations = response.json().get("items", [])
    
    if violations:
        import pandas as pd
        df = pd.DataFrame([
            {
                "Type": v["violation_type"],
                "Camera": v["camera_id"],
                "Timestamp": v["timestamp"][:19],
                "Severity": v["severity"].upper(),
                "Status": v["status"],
            }
            for v in violations
        ])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No violations recorded.")
except Exception as e:
    st.error(f"Failed to load violations: {e}")

st.divider()

# System health
st.subheader("System Health")
try:
    health = get("/system").json()
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        status_color = "🟢" if health["db_status"] == "healthy" else "🔴"
        st.write(f"{status_color} MongoDB: {health['db_status']}")
    
    with col2:
        st.write(f"📹 Detection Mode: {health['detection_source_mode']}")
    
    with col3:
        st.write(f"💾 Storage: {health['storage_backend']}")
    
    with col4:
        uptime_hours = health["uptime_seconds"] / 3600
        st.write(f"⏱️ Uptime: {uptime_hours:.1f}h")
except Exception as e:
    st.warning(f"System health check: {e}")
