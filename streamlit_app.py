"""Streamlit dashboard for staff.  Run: streamlit run streamlit_app.py"""
import pandas as pd
import streamlit as st

from app.services.risk_model import predict

st.set_page_config(page_title="Silent Dropout Detector", layout="wide")
st.title("🎓 Silent Dropout Detector – Early Warning System")
st.caption("Upload student engagement data to identify disengaged students early.")

file = st.file_uploader("Upload student CSV", type="csv")
if file:
    try:
        res = predict(pd.read_csv(file))
    except FileNotFoundError:
        st.error("Model not trained yet. Run `python -m ml.train` first.")
        st.stop()

    c1, c2, c3 = st.columns(3)
    counts = res["risk_level"].value_counts()
    c1.metric("🔴 High risk", int(counts.get("HIGH", 0)))
    c2.metric("🟠 Medium risk", int(counts.get("MEDIUM", 0)))
    c3.metric("🟢 Low risk", int(counts.get("LOW", 0)))

    level = st.multiselect("Filter by risk", ["HIGH", "MEDIUM", "LOW"], default=["HIGH", "MEDIUM"])
    view = res[res["risk_level"].isin(level)].sort_values("dropout_probability", ascending=False)
    view = view.assign(reasons=view["reasons"].apply("; ".join))
    st.dataframe(view[["student_id", "name", "dropout_probability", "risk_level", "reasons"]],
                 use_container_width=True)
    st.bar_chart(counts)
    st.download_button("Download report", view.to_csv(index=False), "risk_report.csv")
