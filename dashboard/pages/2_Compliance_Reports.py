import streamlit as st
import pandas as pd
from dashboard_api import get, post
from datetime import datetime, timedelta

st.set_page_config(page_title="Compliance Reports", page_icon="📊", layout="wide")

st.title("📊 Compliance Reports")
st.markdown("Historical analysis and reporting")

col1, col2 = st.columns(2)
with col1:
    from_date = st.date_input("From", datetime.now() - timedelta(days=30))
with col2:
    to_date = st.date_input("To", datetime.now())

if st.button("Generate Report"):
    try:
        payload = {
            "from_date": from_date.isoformat(),
            "to_date": to_date.isoformat(),
            "format": "csv"
        }
        response = post("/report", json=payload)
        report = response.json()
        st.success(f"Report {report.get('report_id')} status: {report.get('status')}")
    except Exception as e:
        st.error(f"Failed to generate report: {e}")

st.divider()

st.subheader("Export Violations")
if st.button("📥 Download CSV"):
    try:
        params = {
            "from_date": from_date.isoformat(),
            "to_date": to_date.isoformat(),
        }
        response = get("/export", params=params, stream=True)
        st.download_button(
            label="Click to download",
            data=response.content,
            file_name=f"violations_{from_date}_{to_date}.csv",
            mime="text/csv"
        )
    except Exception as e:
        st.error(f"Export failed: {e}")

st.divider()

st.subheader("Compliance Summary")
try:
    params = {"days": (to_date - from_date).days or 1}
    stats = get("/stats", params=params).json()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Violations", stats.get("total_violations_today", 0))
    with col2:
        st.metric("Compliance %", f"{stats.get('compliance_pct', 0):.1f}%")
    with col3:
        st.metric("Violation Types", len(stats.get("by_type", {})))
    
    if stats.get("by_type"):
        st.subheader("Breakdown by Type")
        df = pd.DataFrame([
            {"Type": k, "Count": v}
            for k, v in stats.get("by_type", {}).items()
        ]).sort_values("Count", ascending=False)
        st.bar_chart(df.set_index("Type"))
except Exception as e:
    st.warning(f"Stats not available: {e}")
