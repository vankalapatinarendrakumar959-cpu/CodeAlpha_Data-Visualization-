import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from io import StringIO

# ---------- Page setup ----------
st.set_page_config(
    page_title="Bharat Business Insights",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- Styling ----------
st.markdown("""
<style>
    .block-container {padding-top: 1.4rem; padding-bottom: 2rem;}
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e6eaf0;
        padding: 16px 18px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(20,40,70,0.04);
    }
    [data-testid="stMetricLabel"] {color: #64748b;}
    h1, h2, h3 {color: #12304a;}
    .subtitle {color: #64748b; font-size: 0.95rem;}
    .section-card {
        background: #ffffff;
        border: 1px solid #e6eaf0;
        padding: 16px;
        border-radius: 12px;
    }
    div.stButton > button {border-radius: 8px; font-weight: 600;}
</style>
""", unsafe_allow_html=True)

# ---------- Sample data ----------
DEFAULT_DATA = pd.DataFrame({
    "Month": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
    "Sales": [25000, 30000, 28000, 45000, 50000, 60000],
    "Profit": [5000, 7000, 6500, 12000, 15000, 20000],
    "Customers": [120, 150, 140, 200, 240, 300]
})

if "business_data" not in st.session_state:
    st.session_state.business_data = DEFAULT_DATA.copy()

# ---------- Header ----------
st.title("📊 Bharat Business Insights")
st.markdown(
    '<div class="subtitle">Business performance dashboard | Sales • Profit • Customer growth</div>',
    unsafe_allow_html=True
)
st.divider()

# ---------- Sidebar controls ----------
with st.sidebar:
    st.header("Dashboard Controls")
    st.caption("Manage the data shown in this dashboard.")

    uploaded = st.file_uploader("Import business data (CSV)", type=["csv"])
    if uploaded is not None:
        try:
            incoming = pd.read_csv(uploaded)
            required = {"Month", "Sales", "Profit", "Customers"}
            if required.issubset(incoming.columns):
                st.session_state.business_data = incoming[list(required)].copy()
                # Keep a predictable display column order
                st.session_state.business_data = st.session_state.business_data[
                    ["Month", "Sales", "Profit", "Customers"]
                ]
                st.success("CSV imported for this session.")
            else:
                st.error("CSV needs these columns: Month, Sales, Profit, Customers.")
        except Exception as e:
            st.error(f"Could not read CSV: {e}")

    if st.button("Reset to sample data", use_container_width=True):
        st.session_state.business_data = DEFAULT_DATA.copy()
        st.rerun()

    st.divider()
    st.caption("Tip: Download the current table as CSV to keep a copy of your changes.")

df = st.session_state.business_data.copy()

# Ensure numeric fields are numeric and handle empty/invalid cells
for col in ["Sales", "Profit", "Customers"]:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

# ---------- KPI cards ----------
total_sales = df["Sales"].sum()
total_profit = df["Profit"].sum()
total_customers = df["Customers"].sum()
profit_margin = (total_profit / total_sales * 100) if total_sales else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Sales", f"₹{total_sales:,.0f}")
k2.metric("Total Profit", f"₹{total_profit:,.0f}")
k3.metric("Customers", f"{total_customers:,.0f}")
k4.metric("Profit Margin", f"{profit_margin:.1f}%")

# ---------- Charts ----------
st.subheader("Performance Overview")
chart1, chart2 = st.columns(2)

with chart1:
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.plot(df["Month"], df["Sales"], marker="o", linewidth=2.5, color="#147D92")
    ax.set_title("Monthly Sales", loc="left", fontweight="bold")
    ax.set_ylabel("Sales (₹)")
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

with chart2:
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.bar(df["Month"], df["Profit"], color="#E69F3A", width=0.65)
    ax.set_title("Monthly Profit", loc="left", fontweight="bold")
    ax.set_ylabel("Profit (₹)")
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

chart3, chart4 = st.columns(2)
with chart3:
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.bar(df["Month"], df["Customers"], color="#5576B8", width=0.65)
    ax.set_title("Customer Growth", loc="left", fontweight="bold")
    ax.set_ylabel("Customers")
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

with chart4:
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.scatter(df["Sales"], df["Profit"], s=90, color="#147D92", edgecolor="white")
    ax.set_title("Sales vs Profit", loc="left", fontweight="bold")
    ax.set_xlabel("Sales (₹)")
    ax.set_ylabel("Profit (₹)")
    ax.grid(alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

# ---------- Data management ----------
st.divider()
st.subheader("Manage Business Data")
st.caption("Edit values in the table, add a new month/period, or remove rows. Changes apply to this app session.")

tab_edit, tab_add, tab_export = st.tabs(["✏️ Edit / Delete Records", "➕ Add Record", "⬇️ Export Data"])

with tab_edit:
    edit_df = df.copy()
    edit_df.insert(0, "Delete row", False)
    edited = st.data_editor(
        edit_df,
        use_container_width=True,
        num_rows="dynamic",
        hide_index=True,
        column_config={
            "Delete row": st.column_config.CheckboxColumn(
                "Delete row", help="Tick a row and click Apply changes to remove it."
            ),
            "Month": st.column_config.TextColumn("Month / Period", required=True),
            "Sales": st.column_config.NumberColumn("Sales (₹)", min_value=0, step=1000),
            "Profit": st.column_config.NumberColumn("Profit (₹)", min_value=0, step=500),
            "Customers": st.column_config.NumberColumn("Customers", min_value=0, step=1),
        },
        key="business_editor"
    )
    if st.button("Apply edits and delete selected rows", type="primary"):
        edited = edited[~edited["Delete row"]].drop(columns=["Delete row"])
        edited = edited[["Month", "Sales", "Profit", "Customers"]]
        st.session_state.business_data = edited.reset_index(drop=True)
        st.success("Changes applied.")
        st.rerun()

with tab_add:
    with st.form("add_record_form", clear_on_submit=True):
        month = st.text_input("Month / Period", placeholder="e.g. Jul")
        sales = st.number_input("Sales (₹)", min_value=0, step=1000)
        profit = st.number_input("Profit (₹)", min_value=0, step=500)
        customers = st.number_input("Customers", min_value=0, step=1)
        add_submit = st.form_submit_button("Add record", type="primary")
        if add_submit:
            if not month.strip():
                st.error("Please enter a month or period.")
            else:
                new_row = pd.DataFrame([{
                    "Month": month.strip(),
                    "Sales": sales,
                    "Profit": profit,
                    "Customers": customers
                }])
                st.session_state.business_data = pd.concat(
                    [st.session_state.business_data, new_row], ignore_index=True
                )
                st.success(f"Added {month.strip()}.")
                st.rerun()

with tab_export:
    st.dataframe(st.session_state.business_data, use_container_width=True, hide_index=True)
    csv_data = st.session_state.business_data.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download current data as CSV",
        data=csv_data,
        file_name="business_data_updated.csv",
        mime="text/csv",
        type="primary"
    )

st.divider()
st.markdown(
    '<div class="subtitle">Business Insights Dashboard • Sample data for demonstration. '
    'Replace it with your company dataset to analyze actual performance.</div>',
    unsafe_allow_html=True
)
