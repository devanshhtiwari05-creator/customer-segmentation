import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Customer Retention", layout="wide")
st.title("Customer Segmentation and Retention")

customers = pd.read_csv("data/processed/customers.csv")
retention = pd.read_csv("data/processed/retention.csv")

segments = sorted(customers["segment"].unique())
chosen = st.multiselect("Segments", segments, default=segments)
view = customers[customers["segment"].isin(chosen)]

a, b, c = st.columns(3)
a.metric("Customers", f"{len(view):,}")
b.metric("Revenue", f"£{view['monetary'].sum():,.0f}")
c.metric("Avg churn risk", f"{view['churn_probability'].mean():.0%}")

by_seg = view.groupby("segment", as_index=False)["monetary"].sum()
st.plotly_chart(px.bar(by_seg, x="segment", y="monetary", title="Revenue by segment"))

grid = retention.pivot(index="cohort_month", columns="month_index",
                       values="retention_rate")
st.plotly_chart(px.imshow(grid, aspect="auto", zmin=0, zmax=0.5,
                          title="Cohort retention"))

st.subheader("Who to contact first")
targets = view[view["churn_probability"] >= 0.7].sort_values("monetary", ascending=False)
st.dataframe(targets.head(100))
st.download_button("Download list", targets.to_csv(index=False), "targets.csv")