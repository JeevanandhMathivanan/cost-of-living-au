import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


@st.cache_data
def load_data():
    cpi_df       = pd.read_csv("data/cpi_data.csv")
    inflation_df = pd.read_csv("data/inflation_history.csv")

    # Add severity labels
    def label_severity(pct):
        if pct >= 10:   return "Critical"
        elif pct >= 5:  return "High"
        elif pct >= 3:  return "Moderate"
        else:           return "Low"

    cpi_df["severity"] = cpi_df["annual_change_pct"].apply(label_severity)
    cpi_df = cpi_df.sort_values("annual_change_pct", ascending=False)

    # Add food vs overall difference
    inflation_df["food_vs_overall"] = (
        inflation_df["food_inflation"] - inflation_df["overall_cpi"]
    ).round(2)

    return cpi_df, inflation_df


# ── Page config ──────────────────────────────────────────
st.set_page_config(
    page_title="Australian Cost of Living Tracker",
    page_icon="🛒",
    layout="wide"
)

# ── Header ───────────────────────────────────────────────
st.title("🛒 Australian Cost of Living Tracker")
st.markdown(
    "**Real ABS data tracking how much more Australians are paying "
    "— updated with official government figures.**"
)
st.divider()

# ── Load data ────────────────────────────────────────────
cpi_df, inflation_df = load_data()

# ── KPI Metric Cards ─────────────────────────────────────
st.subheader("Key Numbers Right Now")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="Overall CPI (Dec 2025)",
        value="3.8%",
        delta="+0.4% from Nov"
    )
with col2:
    st.metric(
        label="Food Inflation (Dec 2025)",
        value="3.4%",
        delta="+0.1% from Nov"
    )
with col3:
    worst = cpi_df.iloc[0]
    st.metric(
        label="Worst Category",
        value=f"{worst['annual_change_pct']}%",
        delta=worst["category"]
    )
with col4:
    avg_food = inflation_df["food_inflation"].mean().round(2)
    st.metric(
        label="Avg Food Inflation (2yr)",
        value=f"{avg_food}%",
        delta="Since 2023"
    )

st.divider()

# ── Row 1: Two charts ────────────────────────────────────
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Inflation by Category")
    st.caption("Official ABS data — Dec 2025")

    colors = {
        "Critical": "#E63946",
        "High":     "#F4A261",
        "Moderate": "#2A9D8F",
        "Low":      "#457B9D"
    }

    fig1 = px.bar(
        cpi_df,
        x="annual_change_pct",
        y="category",
        orientation="h",
        color="severity",
        color_discrete_map=colors,
        labels={
            "annual_change_pct": "Annual Change (%)",
            "category": ""
        },
        text="annual_change_pct"
    )
    fig1.update_traces(
        texttemplate="%{text}%",
        textposition="outside"
    )
    fig1.update_layout(
        height=400,
        showlegend=True,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=True, gridcolor="rgba(0,0,0,0.1)"),
        legend_title="Severity"
    )
    st.plotly_chart(fig1, use_container_width=True)

with col_right:
    st.subheader("Food vs Overall CPI Over Time")
    st.caption("Quarterly trend — 2023 to 2025")

    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(
        x=inflation_df["period"],
        y=inflation_df["food_inflation"],
        name="Food Inflation",
        line=dict(color="#E63946", width=3),
        mode="lines+markers",
        marker=dict(size=8)
    ))
    fig2.add_trace(go.Scatter(
        x=inflation_df["period"],
        y=inflation_df["overall_cpi"],
        name="Overall CPI",
        line=dict(color="#457B9D", width=3, dash="dash"),
        mode="lines+markers",
        marker=dict(size=8)
    ))
    fig2.update_layout(
        height=400,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            showgrid=True,
            gridcolor="rgba(0,0,0,0.1)",
            tickangle=45
        ),
        yaxis=dict(
            title="Annual Change (%)",
            showgrid=True,
            gridcolor="rgba(0,0,0,0.1)"
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.02)
    )
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ── Row 2: Severity breakdown + filter ───────────────────
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Severity Breakdown")
    severity_counts = cpi_df["severity"].value_counts().reset_index()
    severity_counts.columns = ["severity", "count"]

    fig3 = px.pie(
        severity_counts,
        names="severity",
        values="count",
        color="severity",
        color_discrete_map={
            "Critical": "#E63946",
            "High":     "#F4A261",
            "Moderate": "#2A9D8F",
            "Low":      "#457B9D"
        },
        hole=0.4
    )
    fig3.update_layout(
        height=350,
        paper_bgcolor="rgba(0,0,0,0)"
    )
    st.plotly_chart(fig3, use_container_width=True)

with col_b:
    st.subheader("Filter by Severity")
    severity_filter = st.multiselect(
        "Select severity levels to display:",
        options=["Critical", "High", "Moderate", "Low"],
        default=["Critical", "High"]
    )
    filtered_df = cpi_df[cpi_df["severity"].isin(severity_filter)]

    if len(filtered_df) > 0:
        st.dataframe(
            filtered_df[["category", "annual_change_pct", "severity"]].rename(
                columns={
                    "category":          "Category",
                    "annual_change_pct": "Annual Change (%)",
                    "severity":          "Severity"
                }
            ),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No categories match selected filters.")

st.divider()

# ── Row 3: Year on year ───────────────────────────────────
st.subheader("Year-on-Year Average Inflation")

yearly_df          = inflation_df.copy()
yearly_df["year"]  = yearly_df["period"].str[:4]
yearly_avg         = yearly_df.groupby("year").agg(
    avg_food=("food_inflation", "mean"),
    avg_cpi=("overall_cpi",    "mean")
).reset_index().round(2)

fig4 = go.Figure()
fig4.add_trace(go.Bar(
    x=yearly_avg["year"],
    y=yearly_avg["avg_food"],
    name="Avg Food Inflation",
    marker_color="#E63946"
))
fig4.add_trace(go.Bar(
    x=yearly_avg["year"],
    y=yearly_avg["avg_cpi"],
    name="Avg Overall CPI",
    marker_color="#457B9D"
))
fig4.update_layout(
    barmode="group",
    height=350,
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    yaxis=dict(
        title="Average Annual Change (%)",
        showgrid=True,
        gridcolor="rgba(0,0,0,0.1)"
    ),
    legend=dict(orientation="h", yanchor="bottom", y=1.02)
)
st.plotly_chart(fig4, use_container_width=True)

st.divider()

# ── Footer ────────────────────────────────────────────────
st.caption(
    "Data source: Australian Bureau of Statistics (ABS) "
    "— Consumer Price Index, December 2025"
)
st.caption("Built with Python · Streamlit · Plotly")