import streamlit as st
import requests
import pandas as pd
import time
import random

# Configure the page
st.set_page_config(page_title="Log Anomaly Monitor", page_icon="🛡️", layout="wide")

st.title("🛡️ Intelligent Log Anomaly Detection")
st.markdown("Real-time monitoring system powered by Machine Learning.")

# --- SIDEBAR: Log Simulator ---
st.sidebar.header("🔧 System Controls")
st.sidebar.write("Simulate server traffic to test the AI.")

# Sliders to act as our "Live Server Data"
st.sidebar.subheader("Current Minute Metrics")
info_logs = st.sidebar.slider("INFO Logs", 10, 200, 50)
warn_logs = st.sidebar.slider("WARN Logs", 0, 50, 5)
error_logs = st.sidebar.slider("ERROR Logs", 0, 100, 2)

# Calculate total rate
total_rate = info_logs + warn_logs + error_logs

st.sidebar.write(f"**Total Logs/Min:** {total_rate}")

if st.sidebar.button("🔍 Analyze Current Traffic"):
    with st.spinner("Analyzing server logs..."):
        # We send these metrics to your FastAPI backend
        api_url = "http://localhost:8000/predict"
        payload = {
            "error_count": error_logs,
            "warn_count": warn_logs,
            "info_count": info_logs,
            "log_rate": total_rate
        }
        
        try:
            response = requests.post(api_url, json=payload)
            if response.status_code == 200:
                result = response.json()
                
                # --- MAIN DASHBOARD AREA ---
                st.markdown("---")
                
                # 1. System Health Metrics
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Log Rate", f"{total_rate}/min")
                col2.metric("INFO", info_logs)
                col3.metric("WARN", warn_logs)
                col4.metric("ERROR", error_logs, delta_color="inverse")
                
                st.markdown("---")
                
                # 2. AI Prediction Results
                if result["is_anomaly"]:
                    st.error(f"### {result['server_status']}")
                    
                    # Root Cause Panel
                    st.warning("#### 🔍 Root Cause Analysis")
                    st.write(f"**Likely Cause:** {result.get('root_cause', 'Unknown')}")
                    st.success(f"**Suggested Fix:** {result.get('suggested_fix', 'Check logs manually.')}")
                    
                else:
                    st.success(f"### {result['server_status']}")
                    st.info("System is operating within normal parameters. No unusual patterns detected.")
                    
            else:
                st.error("API returned an error. Check if FastAPI is running.")
        except requests.exceptions.ConnectionError:
            st.error("🚨 Could not connect to the Backend API. Make sure `python app.py` is running in another terminal!")