"""Web app for the incident analyzer.   Run locally: streamlit run app.py"""
import glob
import json
import os

import streamlit as st

from incident_analyzer import analyze_incident, render_markdown

st.set_page_config(page_title="AI Production Incident Analyzer", layout="wide")
st.title("AI Production Incident Analyzer")
st.caption("Cross-checks four sources and separates facts from unconfirmed hypotheses.")

# API key: visitors type their own key. Optionally set GEMINI_API_KEY in Streamlit secrets.
default_key = ""
try:
    default_key = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    default_key = os.environ.get("GEMINI_API_KEY", "")
api_key = st.sidebar.text_input("Gemini API key", value=default_key, type="password")

files = sorted(glob.glob(os.path.join(os.path.dirname(__file__), "data", "incidents", "*.json")))
samples = {"(blank)": {}}
for p in files:
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    samples[f"{d['id']} - {d['machine_id']} ({d['category']})"] = d
choice = st.sidebar.selectbox("Load a sample incident", list(samples))
inc = samples[choice]

machine_id = st.text_input("Machine ID", inc.get("machine_id", ""), key=f"m{choice}")
c1, c2 = st.columns(2)
op = c1.text_area("Operator report", inc.get("operator_report", ""), height=140, key=f"o{choice}")
log = c2.text_area("Machine log", inc.get("machine_log", ""), height=140, key=f"l{choice}")
mnt = c1.text_area("Maintenance history", inc.get("maintenance_history", ""), height=140, key=f"h{choice}")
prod = c2.text_area("Production report", inc.get("production_report", ""), height=140, key=f"p{choice}")

if st.button("Analyze incident", type="primary"):
    if not api_key:
        st.error("Enter your Gemini API key in the sidebar.")
    else:
        payload = {
            "machine_id": machine_id or "Unknown",
            "operator_report": op or "Not provided",
            "machine_log": log or "Not provided",
            "maintenance_history": mnt or "Not provided",
            "production_report": prod or "Not provided",
        }
        with st.spinner("Analyzing... (up to a minute)"):
            try:
                st.markdown(render_markdown(analyze_incident(payload, api_key)))
            except Exception as e:
                st.error(f"Analysis failed: {e}")
