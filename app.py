
import streamlit as st
import pandas as pd
import plotly.express as px

from src.dashboard_queries import (
    get_campaigns,
    get_platforms,
    get_campaign_analytics,
    get_platform_analytics,
    get_total_metrics
)


# -------------------------------
# PAGE CONFIGURATION
# -------------------------------

st.set_page_config(
    page_title="AdSync | Campaign Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# -------------------------------
# CUSTOM STYLING
# -------------------------------

st.markdown("""
<style>
    .main {
        background-color: #f8fafc;
    }

    [data-testid="stMetric"] {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }

    h1, h2, h3 {
        color: #0f172a;
    }
</style>
""", unsafe_allow_html=True)


# -------------------------------
# HEADER
# -------------------------------

st.title("📊 AdSync")
st.subheader("Advertising Campaign Analytics Platform")

st.caption(
    "End-to-end advertising ETL, warehouse and "
    "campaign performance monitoring."
)

st.divider()


# -------------------------------
# LOAD FILTER OPTIONS
# -------------------------------

try:
    campaigns = get_campaigns()
    platforms = get_platforms()

    if not campaigns:
        st.warning(
            "No campaign records found. Run your ETL pipeline first."
        )
        st.stop()

except Exception as error:
    st.error(f"Database connection failed: {error}")
    st.stop()


# -------------------------------
# SIDEBAR FILTERS
# -------------------------------

st.sidebar.title("Dashboard Controls")

selected_campaign = st.sidebar.selectbox(
    "Select Campaign",
    ["All"] + campaigns
)

selected_platform = st.sidebar.selectbox(
    "Select Platform",
    ["All"] + platforms
)

st.sidebar.divider()

st.sidebar.info(
    "Data source: SQLite Warehouse\n\n"
    "Database: data/warehouse/adsync.db"
)


# -------------------------------
# FETCH ANALYTICS
# -------------------------------

try:
    campaign_df = get_campaign_analytics(
        selected_campaign,
        selected_platform
    )

    platform_df = get_platform_analytics()

except Exception as error:
    st.error(f"Unable to load analytics: {error}")
    st.stop()


if campaign_df.empty:
    st.warning("No records match the selected filters.")
    st.stop()


metrics = get_total_metrics(campaign_df)


# -------------------------------
# KPI CARDS
# -------------------------------

st.header("Campaign Performance Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Campaigns",
    f"{metrics['campaigns']:,}"
)

col2.metric(
    "Impressions",
    f"{metrics['impressions']:,}"
)

col3.metric(
    "Total Clicks",
    f"{metrics['clicks']:,}"
)

col4.metric(
    "Total Spend",
    f"${metrics['spend']:,.2f}"
)

col5, col6, col7 = st.columns(3)

col5.metric(
    "CTR",
    f"{metrics['ctr']:.2f}%"
)

col6.metric(
    "CPM",
    f"${metrics['cpm']:.2f}"
)

col7.metric(
    "CPC",
    f"${metrics['cpc']:.2f}"
)

st.divider()


# -------------------------------
# CAMPAIGN PERFORMANCE CHARTS
# -------------------------------

st.header("Campaign Analytics")

chart1, chart2 = st.columns(2)

with chart1:
    fig = px.bar(
        campaign_df,
        x="campaign_id",
        y="impressions",
        color="platform",
        barmode="group",
        title="Campaign Impressions",
        labels={
            "campaign_id": "Campaign",
            "impressions": "Impressions",
            "platform": "Platform"
        }
    )

    st.plotly_chart(fig, use_container_width=True)


with chart2:
    fig = px.bar(
        campaign_df,
        x="campaign_id",
        y="clicks",
        color="platform",
        barmode="group",
        title="Campaign Clicks",
        labels={
            "campaign_id": "Campaign",
            "clicks": "Clicks",
            "platform": "Platform"
        }
    )

    st.plotly_chart(fig, use_container_width=True)


# -------------------------------
# SPENDING ANALYSIS
# -------------------------------

st.header("Advertising Spend Analysis")

spend_col, ctr_col = st.columns(2)

with spend_col:
    fig = px.pie(
        campaign_df,
        names="platform",
        values="total_spend",
        title="Spend Distribution by Platform",
        hole=0.45
    )

    st.plotly_chart(fig, use_container_width=True)


with ctr_col:
    fig = px.scatter(
        campaign_df,
        x="CTR",
        y="CPC",
        size="impressions",
        color="platform",
        hover_name="campaign_id",
        title="CTR vs CPC Performance",
        labels={
            "CTR": "CTR (%)",
            "CPC": "CPC ($)"
        }
    )

    st.plotly_chart(fig, use_container_width=True)


# -------------------------------
# PLATFORM COMPARISON
# -------------------------------

st.divider()

st.header("Platform Performance Comparison")

filtered_platforms = platform_df.copy()

if selected_platform != "All":
    filtered_platforms = filtered_platforms[
        filtered_platforms["platform"] == selected_platform
    ]

if not filtered_platforms.empty:

    fig = px.bar(
        filtered_platforms,
        x="platform",
        y="total_spend",
        color="platform",
        title="Total Spend by Platform"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        filtered_platforms.round(2),
        use_container_width=True,
        hide_index=True
    )


# -------------------------------
# CAMPAIGN TABLE
# -------------------------------

st.divider()

st.header("Detailed Campaign Report")

display_df = campaign_df.copy()

display_df = display_df.rename(columns={
    "campaign_id": "Campaign",
    "platform": "Platform",
    "impressions": "Impressions",
    "clicks": "Clicks",
    "total_spend": "Total Spend",
    "CTR": "CTR (%)",
    "CPM": "CPM ($)",
    "CPC": "CPC ($)"
})

st.dataframe(
    display_df.round(2),
    use_container_width=True,
    hide_index=True
)


# -------------------------------
# AUTOMATED INSIGHTS
# -------------------------------

st.divider()

st.header("Performance Insights")

best_ctr = campaign_df.loc[
    campaign_df["CTR"].idxmax()
]

lowest_cpc = campaign_df.loc[
    campaign_df["CPC"].idxmin()
]

highest_spend = campaign_df.loc[
    campaign_df["total_spend"].idxmax()
]

insight1, insight2, insight3 = st.columns(3)

with insight1:
    st.success(
        f"**Highest CTR**\n\n"
        f"{best_ctr['campaign_id']} "
        f"({best_ctr['platform']})\n\n"
        f"{best_ctr['CTR']:.2f}%"
    )

with insight2:
    st.info(
        f"**Lowest CPC**\n\n"
        f"{lowest_cpc['campaign_id']} "
        f"({lowest_cpc['platform']})\n\n"
        f"${lowest_cpc['CPC']:.2f}"
    )

with insight3:
    st.warning(
        f"**Highest Spending**\n\n"
        f"{highest_spend['campaign_id']} "
        f"({highest_spend['platform']})\n\n"
        f"${highest_spend['total_spend']:.2f}"
    )


# -------------------------------
# EXPORT REPORT
# -------------------------------

st.divider()

st.header("Export Campaign Report")

csv_data = campaign_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Campaign Analytics CSV",
    data=csv_data,
    file_name="adsync_campaign_report.csv",
    mime="text/csv"
)


# -------------------------------
# FOOTER
# -------------------------------

st.divider()

st.caption(
    "AdSync | Python • Pandas • SQL • SQLite • "
    "Apache Airflow • Streamlit • Plotly"
)

st.caption(
    "Built as an end-to-end Data Engineering project."
)
