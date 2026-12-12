import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Business Dashboard",
    layout="wide"
)

st.title("Business Data Visualization Dashboard")
st.subheader("Monthly Business Performance Analysis")

data = {
    "Month": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
    "Sales": [25000, 30000, 28000, 45000, 50000, 60000],
    "Profit": [5000, 7000, 6500, 12000, 15000, 20000],
    "Customers": [120, 150, 140, 200, 240, 300]
}

df = pd.DataFrame(data)

st.write("### Business Data")
st.dataframe(df, use_container_width=True)

col1, col2, col3 = st.columns(3)

col1.metric("Total Sales", "₹2,38,000")
col2.metric("Total Profit", "₹65,500")
col3.metric("Total Customers", "1,150")

fig, ax = plt.subplots()
ax.plot(df["Month"], df["Sales"], marker="o")
ax.set_title("Sales Trend")
ax.set_ylabel("Sales")
st.pyplot(fig)

fig, ax = plt.subplots()
ax.bar(df["Month"], df["Profit"])
ax.set_title("Profit Analysis")
st.pyplot(fig)

fig, ax = plt.subplots()
ax.bar(df["Month"], df["Customers"])
ax.set_title("Customer Growth")
st.pyplot(fig)

fig, ax = plt.subplots()
ax.scatter(df["Sales"], df["Profit"])
ax.set_title("Sales vs Profit")
ax.set_xlabel("Sales")
ax.set_ylabel("Profit")
st.pyplot(fig)

st.success("Business Dashboard Loaded Successfully!")
