import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from sklearn.ensemble import IsolationForest

st.set_page_config(layout="wide")
st.title("APAC Flavor Intelligence – Advanced Analytics")

# ---------------------------
# LOAD DATA
# ---------------------------
df = pd.read_csv("flavor_dataset_v2.csv")
df["Date"] = pd.to_datetime(df["Date"])

# ---------------------------
# SIDEBAR FILTERS
# ---------------------------
st.sidebar.header("Filters")

country = st.sidebar.multiselect(
    "Country", df["Country"].unique(),
    default=df["Country"].unique()
)

family = st.sidebar.multiselect(
    "Flavor Family", df["Flavor_Family"].unique(),
    default=df["Flavor_Family"].unique()
)

segment = st.sidebar.multiselect(
    "Application Segment",
    df["Application_Segment"].unique(),
    default=df["Application_Segment"].unique()
)

df_filtered = df[
    (df["Country"].isin(country)) &
    (df["Flavor_Family"].isin(family)) &
    (df["Application_Segment"].isin(segment))
]

# ---------------------------
# KPI SECTION
# ---------------------------
st.subheader("Executive KPIs")

total_volume = df_filtered["Volume_MT"].sum()
total_revenue = df_filtered["Revenue_USD"].sum()
avg_margin = df_filtered["Gross_Margin_%"].mean()
avg_win = df_filtered["Win_Rate_%"].mean()

c1,c2,c3,c4 = st.columns(4)
c1.metric("Total Volume (MT)", f"{total_volume:,.0f}")
c2.metric("Total Revenue (CHF)", f"{total_revenue:,.0f}")
c3.metric("Avg Margin", f"{avg_margin:.2%}")
c4.metric("Avg Win Rate", f"{avg_win:.2%}")

# ---------------------------
# COUNTRY × SEGMENT CAGR HEATMAP
# ---------------------------
st.subheader("Growth Heatmap – Country × Application")

heatmap_data = []

for c in df_filtered["Country"].unique():
    for s in df_filtered["Application_Segment"].unique():
        d = df_filtered[
            (df_filtered["Country"]==c) &
            (df_filtered["Application_Segment"]==s)
        ]
        start = d[d["Date"].dt.year==2021]["Volume_MT"].sum()
        end = d[d["Date"].dt.year==2025]["Volume_MT"].sum()

        if start > 0:
            cagr = (end/start)**(1/4) - 1
        else:
            cagr = 0

        heatmap_data.append([c,s,cagr])

heat_df = pd.DataFrame(heatmap_data,
                       columns=["Country","Segment","CAGR"])

pivot = heat_df.pivot(index="Country",
                      columns="Segment",
                      values="CAGR")

fig_heat = px.imshow(pivot,
                     text_auto=".1%",
                     aspect="auto",
                     color_continuous_scale="RdYlGn")

st.plotly_chart(fig_heat, use_container_width=True)

# ---------------------------
# TREND ANALYSIS
# ---------------------------
st.subheader("Volume Trend")

trend = df_filtered.groupby("Date")["Volume_MT"].sum().reset_index()
fig_trend = px.line(trend,x="Date",y="Volume_MT")
st.plotly_chart(fig_trend,use_container_width=True)

# ---------------------------
# ADVANCED ANOMALY DETECTION
# ---------------------------
st.subheader("Advanced Anomaly Detection – Isolation Forest")

model_data = df_filtered[[
    "Volume_MT","Gross_Margin_%","Win_Rate_%"
]].dropna()

iso = IsolationForest(contamination=0.03, random_state=42)
model_data["Anomaly"] = iso.fit_predict(model_data)

anomalies = model_data[model_data["Anomaly"]==-1]

st.write("Total Advanced Anomalies Detected:", len(anomalies))

fig_anom = px.scatter(
    model_data,
    x="Volume_MT",
    y="Gross_Margin_%",
    color=model_data["Anomaly"].map({1:"Normal",-1:"Anomaly"})
)

st.plotly_chart(fig_anom,use_container_width=True)

# ---------------------------
# SEGMENT PERFORMANCE BREAKDOWN
# ---------------------------
st.subheader("Segment Performance Overview")

segment_perf = df_filtered.groupby("Application_Segment").agg({
    "Volume_MT":"sum",
    "Gross_Margin_%":"mean",
    "Win_Rate_%":"mean"
}).reset_index()

fig_seg = px.bar(segment_perf,
                 x="Application_Segment",
                 y="Volume_MT")

st.plotly_chart(fig_seg,use_container_width=True)