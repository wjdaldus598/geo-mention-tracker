"""언급률 추이를 보는 대시보드. 실행: streamlit run dashboard.py"""

import os
import sqlite3

import pandas as pd
import plotly.express as px
import streamlit as st

DB_PATH = os.path.join(os.path.dirname(__file__), "results.db")

st.set_page_config(page_title="GEO Mention Tracker", layout="wide")
st.title("AI 답변 속 브랜드 언급률 대시보드")

if not os.path.exists(DB_PATH):
    st.warning("아직 데이터가 없습니다. `python tracker.py`를 먼저 실행하세요.")
    st.stop()

conn = sqlite3.connect(DB_PATH)
df = pd.read_sql("SELECT * FROM results", conn)
conn.close()

if df.empty:
    st.warning("아직 데이터가 없습니다. `python tracker.py`를 먼저 실행하세요.")
    st.stop()

df["run_at"] = pd.to_datetime(df["run_at"])
df["run_week"] = df["run_at"].dt.to_period("W").astype(str)

col1, col2, col3 = st.columns(3)
col1.metric("전체 질문 수", len(df))
col2.metric("브랜드 언급률", f"{df['brand_mentioned'].mean() * 100:.1f}%")
col3.metric("측정 주차 수", df["run_week"].nunique())

st.subheader("주차별 언급률 추이")
weekly = df.groupby("run_week")["brand_mentioned"].mean().reset_index()
weekly["brand_mentioned"] *= 100
fig = px.line(weekly, x="run_week", y="brand_mentioned", markers=True,
              labels={"run_week": "주차", "brand_mentioned": "언급률 (%)"})
st.plotly_chart(fig, use_container_width=True)

st.subheader("Provider별 언급률")
by_provider = df.groupby("provider")["brand_mentioned"].mean().reset_index()
by_provider["brand_mentioned"] *= 100
fig2 = px.bar(by_provider, x="provider", y="brand_mentioned",
              labels={"provider": "Provider", "brand_mentioned": "언급률 (%)"})
st.plotly_chart(fig2, use_container_width=True)

st.subheader("최근 응답 로그")
st.dataframe(
    df.sort_values("run_at", ascending=False)[
        ["run_at", "provider", "question", "brand_mentioned", "competitors_mentioned"]
    ],
    use_container_width=True,
)
