import streamlit as st
import pandas as pd
import plotly.express as px

# Page Config
st.set_page_config(page_title="Sales Dashboard", layout="wide")

st.title("📊 Sales & Revenue Analysis Dashboard")

# Upload File
uploaded_file = st.file_uploader(
    "Upload Excel or CSV File",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:

    # Read File
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    st.subheader("Dataset Preview")
    st.dataframe(df.head())

    # Create Sales Amount Column
    if "Sales Amount" not in df.columns:
        df["Sales Amount"] = df["Quantity"] * df["Unit Price"]

    # KPIs
    total_sales = df["Sales Amount"].sum()
    total_orders = len(df)
    total_quantity = df["Quantity"].sum()
    avg_order_value = total_sales / total_orders

    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Revenue", f"₹{total_sales:,.0f}")
    col2.metric("Total Orders", total_orders)
    col3.metric("Quantity Sold", total_quantity)
    col4.metric("Avg Order Value", f"₹{avg_order_value:,.0f}")

    # Sidebar Filters
    st.sidebar.header("Filters")

    if "Region" in df.columns:
        region = st.sidebar.multiselect(
            "Select Region",
            df["Region"].unique(),
            default=df["Region"].unique()
        )
        df = df[df["Region"].isin(region)]

    # Revenue Trend
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"])

        monthly = (
            df.groupby(df["Date"].dt.to_period("M"))
            ["Sales Amount"]
            .sum()
            .reset_index()
        )

        monthly["Date"] = monthly["Date"].astype(str)

        fig1 = px.line(
            monthly,
            x="Date",
            y="Sales Amount",
            title="Monthly Revenue Trend"
        )

        st.plotly_chart(fig1, use_container_width=True)

    # Top Products
    if "Product" in df.columns:
        top_products = (
            df.groupby("Product")["Sales Amount"]
            .sum()
            .reset_index()
            .sort_values(
                by="Sales Amount",
                ascending=False
            )
            .head(10)
        )

        fig2 = px.bar(
            top_products,
            x="Product",
            y="Sales Amount",
            title="Top Performing Products"
        )

        st.plotly_chart(fig2, use_container_width=True)

    # Region Wise Sales
    if "Region" in df.columns:
        region_sales = (
            df.groupby("Region")["Sales Amount"]
            .sum()
            .reset_index()
        )

        fig3 = px.pie(
            region_sales,
            names="Region",
            values="Sales Amount",
            title="Region-wise Sales"
        )

        st.plotly_chart(fig3, use_container_width=True)

else:
    st.info("Upload a CSV or Excel file to start analysis.")
