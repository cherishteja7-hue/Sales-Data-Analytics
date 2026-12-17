import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Smart Sales Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown("""
<style>

.main {
    padding-top: 1rem;
}

[data-testid="stMetric"] {
    background: linear-gradient(135deg, #1f2937, #111827);
    border: 1px solid #374151;
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.25);
}

[data-testid="stMetricLabel"] {
    font-size: 15px;
}

[data-testid="stMetricValue"] {
    font-size: 28px;
    font-weight: 700;
}

.dashboard-title {
    font-size: 42px;
    font-weight: 800;
    margin-bottom: 0;
}

.dashboard-subtitle {
    font-size: 18px;
    color: #9ca3af;
    margin-top: 5px;
}

.section-title {
    font-size: 24px;
    font-weight: 700;
    margin-top: 15px;
    margin-bottom: 10px;
}

</style>
""", unsafe_allow_html=True)

# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "clean_sales_data.csv"
)

SEGMENT_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "customer_segments.csv"
)

# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def load_data():

    sales = pd.read_csv(DATA_PATH)

    if SEGMENT_PATH.exists():
        segments = pd.read_csv(SEGMENT_PATH)
    else:
        segments = pd.DataFrame()

    sales["Date"] = pd.to_datetime(sales["Date"])

    return sales, segments

# ============================================================
# LOAD DATA SAFELY
# ============================================================

try:
    df, segments = load_data()

except Exception as e:

    st.error("❌ Unable to load the sales data.")

    st.write("Expected file:")
    st.code(str(DATA_PATH))

    st.write("Error:")
    st.code(str(e))

    st.stop()

# ============================================================
# MERGE CUSTOMER SEGMENTS
# ============================================================

if not segments.empty and "CustomerID" in segments.columns:

    if "Segment" in segments.columns:

        df = df.merge(
            segments[["CustomerID", "Segment"]].drop_duplicates(
                subset=["CustomerID"]
            ),
            on="CustomerID",
            how="left"
        )

# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="dashboard-title">📊 Smart Sales Analytics</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="dashboard-subtitle">'
    'Data Engineering + Data Science Dashboard'
    '</div>',
    unsafe_allow_html=True
)

st.divider()

# ============================================================
# SIDEBAR FILTERS
# ============================================================

st.sidebar.header("🔎 Filters")

cities = sorted(df["City"].dropna().unique())

selected_cities = st.sidebar.multiselect(
    "🏙️ Select City",
    options=cities,
    default=cities
)

categories = sorted(df["Category"].dropna().unique())

selected_categories = st.sidebar.multiselect(
    "📦 Select Category",
    options=categories,
    default=categories
)

products = sorted(df["Product"].dropna().unique())

selected_products = st.sidebar.multiselect(
    "🛍️ Select Product",
    options=products,
    default=products
)

# ============================================================
# DATE FILTER
# ============================================================

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

selected_dates = st.sidebar.date_input(
    "📅 Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# ============================================================
# APPLY FILTERS
# ============================================================

filtered_df = df[
    (df["City"].isin(selected_cities))
    & (df["Category"].isin(selected_categories))
    & (df["Product"].isin(selected_products))
]

if len(selected_dates) == 2:

    start_date = pd.to_datetime(selected_dates[0])
    end_date = pd.to_datetime(selected_dates[1])

    filtered_df = filtered_df[
        (filtered_df["Date"] >= start_date)
        & (filtered_df["Date"] <= end_date)
    ]

# ============================================================
# KPI CALCULATIONS
# ============================================================

total_revenue = filtered_df["Revenue"].sum()

total_orders = filtered_df["OrderID"].nunique()

total_customers = filtered_df["CustomerID"].nunique()

average_order_value = (
    total_revenue / total_orders
    if total_orders > 0
    else 0
)

# ============================================================
# KPI CARDS
# ============================================================

st.markdown(
    '<div class="section-title">📌 Key Performance Indicators</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "💰 Total Revenue",
        f"₹{total_revenue:,.0f}"
    )

with col2:
    st.metric(
        "🛒 Total Orders",
        f"{total_orders:,}"
    )

with col3:
    st.metric(
        "👥 Customers",
        f"{total_customers:,}"
    )

with col4:
    st.metric(
        "📦 Avg Order Value",
        f"₹{average_order_value:,.0f}"
    )

st.divider()

# ============================================================
# REVENUE BY PRODUCT
# ============================================================

st.markdown(
    '<div class="section-title">🛍️ Revenue by Product</div>',
    unsafe_allow_html=True
)

product_sales = (
    filtered_df
    .groupby("Product", as_index=False)["Revenue"]
    .sum()
    .sort_values("Revenue", ascending=False)
)

fig_product = px.bar(
    product_sales,
    x="Product",
    y="Revenue",
    text="Revenue",
    title="Revenue by Product",
    template="plotly_dark"
)

fig_product.update_traces(
    texttemplate="₹%{text:,.0f}",
    textposition="outside"
)

fig_product.update_layout(
    height=450,
    xaxis_title="Product",
    yaxis_title="Revenue (₹)",
    showlegend=False
)

st.plotly_chart(
    fig_product,
    width="stretch"
)

# ============================================================
# CITY + CATEGORY
# ============================================================

col1, col2 = st.columns(2)

# ------------------------------------------------------------
# REVENUE BY CITY
# ------------------------------------------------------------

with col1:

    st.markdown(
        '<div class="section-title">🏙️ Revenue by City</div>',
        unsafe_allow_html=True
    )

    city_sales = (
        filtered_df
        .groupby("City", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
    )

    fig_city = px.bar(
        city_sales,
        x="City",
        y="Revenue",
        text="Revenue",
        title="Revenue by City",
        template="plotly_dark"
    )

    fig_city.update_traces(
        texttemplate="₹%{text:,.0f}",
        textposition="outside"
    )

    fig_city.update_layout(
        height=420,
        showlegend=False
    )

    st.plotly_chart(
        fig_city,
        width="stretch"
    )

# ------------------------------------------------------------
# REVENUE BY CATEGORY
# ------------------------------------------------------------

with col2:

    st.markdown(
        '<div class="section-title">📦 Revenue by Category</div>',
        unsafe_allow_html=True
    )

    category_sales = (
        filtered_df
        .groupby("Category", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
    )

    fig_category = px.pie(
        category_sales,
        names="Category",
        values="Revenue",
        title="Revenue Distribution by Category",
        hole=0.45,
        template="plotly_dark"
    )

    fig_category.update_layout(
        height=420
    )

    st.plotly_chart(
        fig_category,
        width="stretch"
    )

# ============================================================
# MONTHLY REVENUE TREND
# ============================================================

st.markdown(
    '<div class="section-title">📈 Monthly Revenue Trend</div>',
    unsafe_allow_html=True
)

monthly_sales = (
    filtered_df
    .assign(Month=filtered_df["Date"].dt.to_period("M").astype(str))
    .groupby("Month", as_index=False)["Revenue"]
    .sum()
)

fig_monthly = px.line(
    monthly_sales,
    x="Month",
    y="Revenue",
    markers=True,
    text="Revenue",
    title="Monthly Revenue Trend",
    template="plotly_dark"
)

fig_monthly.update_traces(
    texttemplate="₹%{text:,.0f}",
    textposition="top center"
)

fig_monthly.update_layout(
    height=450,
    xaxis_title="Month",
    yaxis_title="Revenue (₹)"
)

st.plotly_chart(
    fig_monthly,
    width="stretch"
)

# ============================================================
# CUSTOMER SEGMENTATION
# ============================================================

if "Segment" in filtered_df.columns:

    st.markdown(
        '<div class="section-title">👥 Customer Segmentation</div>',
        unsafe_allow_html=True
    )

    segment_data = (
        filtered_df
        .groupby("Segment", as_index=False)["CustomerID"]
        .nunique()
        .rename(columns={"CustomerID": "Customers"})
    )

    col1, col2 = st.columns(2)

    with col1:

        fig_segment = px.pie(
            segment_data,
            names="Segment",
            values="Customers",
            title="Customer Segments",
            hole=0.45,
            template="plotly_dark"
        )

        fig_segment.update_layout(
            height=400
        )

        st.plotly_chart(
            fig_segment,
            width="stretch"
        )

    with col2:

        segment_revenue = (
            filtered_df
            .groupby("Segment", as_index=False)["Revenue"]
            .sum()
            .sort_values("Revenue", ascending=False)
        )

        fig_segment_revenue = px.bar(
            segment_revenue,
            x="Segment",
            y="Revenue",
            text="Revenue",
            title="Revenue by Customer Segment",
            template="plotly_dark"
        )

        fig_segment_revenue.update_traces(
            texttemplate="₹%{text:,.0f}",
            textposition="outside"
        )

        fig_segment_revenue.update_layout(
            height=400,
            showlegend=False
        )

        st.plotly_chart(
            fig_segment_revenue,
            width="stretch"
        )

# ============================================================
# TOP CUSTOMERS
# ============================================================

st.markdown(
    '<div class="section-title">🏆 Top Customers</div>',
    unsafe_allow_html=True
)

top_customers = (
    filtered_df
    .groupby("CustomerID", as_index=False)
    .agg(
        Orders=("OrderID", "nunique"),
        Revenue=("Revenue", "sum")
    )
    .sort_values("Revenue", ascending=False)
    .head(10)
)

top_customers["Revenue"] = top_customers["Revenue"].apply(
    lambda x: f"₹{x:,.0f}"
)

st.dataframe(
    top_customers,
    width="stretch",
    hide_index=True
)

# ============================================================
# SALES DATA
# ============================================================

st.markdown(
    '<div class="section-title">📋 Sales Data</div>',
    unsafe_allow_html=True
)

display_df = filtered_df.copy()

display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")

st.dataframe(
    display_df,
    width="stretch",
    hide_index=True
)

# ============================================================
# DOWNLOAD BUTTON
# ============================================================

st.markdown(
    '<div class="section-title">📥 Download Report</div>',
    unsafe_allow_html=True
)

csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Sales Data",
    data=csv_data,
    file_name="smart_sales_filtered_report.csv",
    mime="text/csv"
)

# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Smart Sales Analytics • Data Engineering + Data Science"
)

st.success("✅ Dashboard loaded successfully!")