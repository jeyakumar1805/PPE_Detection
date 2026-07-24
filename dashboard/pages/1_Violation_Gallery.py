import streamlit as st
import pandas as pd
from dashboard_api import get
from datetime import datetime, timedelta

st.set_page_config(page_title="Violation Gallery", page_icon="📸", layout="wide")

st.title("📸 Violation Gallery")
st.markdown("Visual inspection of recorded violations")

col1, col2, col3 = st.columns(3)
with col1:
    days = st.number_input("Filter: Last N days", value=7, min_value=1, max_value=90)
with col2:
    severity = st.selectbox("Filter: Severity", ["All", "high", "medium", "low"])
with col3:
    status = st.selectbox("Filter: Status", ["All", "open", "acknowledged", "resolved"])

try:
    params = {
        "page": 1,
        "page_size": 20,
    }
    if severity != "All":
        params["severity"] = severity
    if status != "All":
        params["status"] = status
    
    from_date = (datetime.utcnow() - timedelta(days=days)).isoformat()
    params["from_date"] = from_date
    
    response = get("/violations", params=params)
    data = response.json()
    violations = data.get("items", [])
    
    if violations:
        for v in violations:
            with st.container():
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"**{v['violation_type']}** on {v['camera_id']}")
                    st.caption(v['timestamp'][:19])
                with col2:
                    severity_colors = {"high": "🔴", "medium": "🟡", "low": "🟢"}
                    st.write(f"{severity_colors.get(v['severity'], '⚪')} {v['severity'].upper()}")
                
                if v.get('image_url'):
                    st.image(v['image_url'], use_column_width=True)
                else:
                    st.info("Screenshot not available (mock mode)")
                
                st.write(f"Status: **{v['status']}** | Confidence: {v['confidence']:.2%}")
                st.divider()
    else:
        st.info("No violations match the selected filters.")
except Exception as e:
    st.error(f"Failed to load violations: {e}")
