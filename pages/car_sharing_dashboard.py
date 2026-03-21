import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Car Sharing Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ──────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    .stApp { background-color: #0d0d1a; color: #e0e0ff; }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f1a 0%, #1a1a2e 100%);
        border-right: 1px solid rgba(100, 120, 255, 0.15);
    }

    [data-testid="metric-container"] {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(100, 120, 255, 0.25);
        border-radius: 12px;
        padding: 16px;
    }

    h1, h2, h3 { color: #a0b4ff; }
    hr { border-color: rgba(100, 120, 255, 0.2); }

    .stAlert > div {
        background: rgba(100, 120, 255, 0.07);
        border-left: 3px solid rgba(100, 120, 255, 0.55);
        border-radius: 0 8px 8px 0;
    }

    .section-title {
        font-size: 1.5rem;
        font-weight: 700;
        color: #a0b4ff;
        margin-top: 1.5rem;
        margin-bottom: 0.25rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ── Data Loading ────────────────────────────────────────────────────────────────
@st.cache_data
def load_raw_data():
    base = Path(__file__).parent.parent / "datasets"
    trips = pd.read_csv(base / "trips.csv")
    cars = pd.read_csv(base / "cars.csv")
    cities = pd.read_csv(base / "cities.csv")
    customers = pd.read_csv(base / "customers.csv")
    ratings = pd.read_csv(base / "ratings.csv")
    return trips, cars, cities, customers, ratings


@st.cache_data
def prepare_data(trips, cars, cities, customers, ratings):
    df = trips.copy()

    # Parse datetimes and filter invalid durations
    df["pickup_time"] = pd.to_datetime(df["pickup_time"])
    df["dropoff_time"] = pd.to_datetime(df["dropoff_time"])
    df["dur_seconds"] = (df["dropoff_time"] - df["pickup_time"]).dt.total_seconds()
    df = df[df["dur_seconds"] > 0].copy()

    # Temporal features
    df["pickup_date"] = df["pickup_time"].dt.date
    df["pickup_month"] = df["pickup_time"].dt.to_period("M")
    df["day_of_week"] = df["pickup_time"].dt.day_name()
    df["dur_hours"] = df["dur_seconds"] / 3600
    df["dur_days"] = (df["dur_seconds"] / 86400).round(0).astype(int).clip(lower=1)

    # Merge cars
    cars_clean = cars.rename(columns={"id": "car_id_ref"})
    df = df.merge(cars_clean, left_on="car_id", right_on="car_id_ref", how="left")

    # Merge cities (cars carry city_id)
    df = df.merge(cities, on="city_id", how="left")

    # Merge ratings (left join — only ~2% of trips have ratings)
    ratings_agg = (
        ratings.groupby("trip_id")["rating"]
        .mean()
        .reset_index()
        .rename(columns={"rating": "trip_rating"})
    )
    df = df.merge(ratings_agg, left_on="id", right_on="trip_id", how="left")

    # Derived metrics
    df["rev_per_day"] = (df["revenue"] / df["dur_days"]).round(2)

    # Normalise lon column name
    if "city_long" in df.columns:
        df = df.rename(columns={"city_long": "city_lon"})

    # Drop helper columns
    drop_cols = [c for c in ["car_id_ref", "trip_id", "customer_id_ref"] if c in df.columns]
    df = df.drop(columns=drop_cols)

    return df


def get_kpis(df):
    if df.empty:
        return {
            "total_trips": 0,
            "total_revenue": 0.0,
            "avg_duration_h": 0.0,
            "best_model": "N/A",
            "active_customers": 0,
            "avg_rating": None,
        }
    rated = df.dropna(subset=["trip_rating"])
    best_model = df.groupby("model")["revenue"].sum().idxmax() if not df.empty else "N/A"
    return {
        "total_trips": len(df),
        "total_revenue": df["revenue"].sum(),
        "avg_duration_h": df["dur_hours"].mean(),
        "best_model": best_model,
        "active_customers": int(df["customer_id"].nunique()),
        "avg_rating": rated["trip_rating"].mean() if len(rated) >= 1 else None,
    }


# ── Load data ───────────────────────────────────────────────────────────────────
with st.spinner("Loading data…"):
    trips_raw, cars_raw, cities_raw, customers_raw, ratings_raw = load_raw_data()
    df_full = prepare_data(trips_raw, cars_raw, cities_raw, customers_raw, ratings_raw)


# ── Sidebar Filters ─────────────────────────────────────────────────────────────
st.sidebar.header("Filters")

all_brands = sorted(df_full["brand"].dropna().unique().tolist())
selected_brands = st.sidebar.multiselect(
    "Car Brand",
    options=all_brands,
    default=all_brands,
    help="Filter by vehicle brand",
)

all_cities = sorted(df_full["city_name"].dropna().unique().tolist())
selected_cities = st.sidebar.multiselect(
    "City",
    options=all_cities,
    default=all_cities,
    help="Filter by pickup city",
)

min_date = df_full["pickup_date"].min()
max_date = df_full["pickup_date"].max()
date_range = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

# Apply filters
df = df_full.copy()
if selected_brands:
    df = df[df["brand"].isin(selected_brands)]
if selected_cities:
    df = df[df["city_name"].isin(selected_cities)]
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    df = df[(df["pickup_date"] >= date_range[0]) & (df["pickup_date"] <= date_range[1])]

st.sidebar.markdown("---")
st.sidebar.metric("Trips selected", f"{len(df):,}")
st.sidebar.metric("Revenue (EUR)", f"{df['revenue'].sum():,.0f}")


# ── Page Header ─────────────────────────────────────────────────────────────────
st.title("Car Sharing Dashboard")

city_label = (
    ", ".join(selected_cities)
    if len(selected_cities) <= 3
    else f"{len(selected_cities)} cities"
)
st.markdown(
    f"Analysing **{len(df):,} trips** across **{city_label}** · "
    f"EUR **{df['revenue'].sum():,.0f}** total revenue · "
    f"Fleet of **{df['car_id'].nunique():,}** vehicles"
)
st.markdown("---")


# ── KPI Row ─────────────────────────────────────────────────────────────────────
kpis = get_kpis(df)
pct_of_total = 100 * len(df) / len(df_full) if len(df_full) > 0 else 0
avg_rev_per_trip = df["revenue"].mean() if not df.empty else 0

col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric(
        "Total Trips",
        f"{kpis['total_trips']:,}",
        delta=f"{pct_of_total:.0f}% of fleet" if len(df) < len(df_full) else None,
    )
with col2:
    st.metric(
        "Total Revenue",
        f"€{kpis['total_revenue']:,.0f}",
        delta=f"€{avg_rev_per_trip:.0f} avg/trip",
    )
with col3:
    st.metric("Avg Trip Duration", f"{kpis['avg_duration_h']:.0f} hrs")
with col4:
    st.metric("Top Model", kpis["best_model"])
with col5:
    rating_display = (
        f"{kpis['avg_rating']:.2f} / 5" if kpis["avg_rating"] is not None else "N/A"
    )
    st.metric("Avg Customer Rating", rating_display)

st.markdown("---")


# ── Data Preview ────────────────────────────────────────────────────────────────
with st.expander("Raw Data Preview", expanded=False):
    display_cols = [
        "pickup_time", "dropoff_time", "dur_days", "brand", "model",
        "city_name", "revenue", "rev_per_day", "trip_rating",
    ]
    available_cols = [c for c in display_cols if c in df.columns]
    st.dataframe(df[available_cols].head(100), use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
# SECTION 1: USAGE TRENDS
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-title">Usage Trends</div>', unsafe_allow_html=True)

st.info(
    "Trip volume grew from under 200 trips/month in early 2022 to over 17,000 by December 2023 — "
    "roughly a 90x increase in 24 months. The acceleration steepened in Q3 2023, suggesting fleet "
    "expansion or a demand inflection point. Use the date filter to isolate specific growth phases."
)

col_trends1, col_trends2 = st.columns([1.3, 0.7])

with col_trends1:
    st.markdown("#### Monthly Trip Volume")
    if not df.empty:
        monthly_trips = (
            df.groupby("pickup_month")
            .size()
            .reset_index(name="Trips")
        )
        monthly_trips["pickup_month"] = monthly_trips["pickup_month"].astype(str)
        monthly_trips["Month"] = pd.to_datetime(monthly_trips["pickup_month"])
        st.line_chart(monthly_trips.set_index("Month")[["Trips"]], use_container_width=True)
    else:
        st.info("No data for current selection.")

with col_trends2:
    st.markdown("#### Trips by Day of Week")
    if not df.empty:
        dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        dow_counts = (
            df.groupby("day_of_week")
            .size()
            .reindex(dow_order)
            .reset_index(name="Trips")
            .rename(columns={"day_of_week": "Day"})
        )
        fig_dow = px.bar(
            dow_counts,
            x="Day",
            y="Trips",
            color="Trips",
            color_continuous_scale="Blues",
            labels={"Day": "Day of Week"},
        )
        fig_dow.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(255,255,255,0.02)",
            font_color="#a0b4ff",
            showlegend=False,
            coloraxis_showscale=False,
            margin={"t": 10, "b": 0},
            height=320,
        )
        st.plotly_chart(fig_dow, use_container_width=True)

st.caption(
    "Trip distribution across weekdays is remarkably even (within 7% variance), meaning demand is not "
    "weekend-skewed. This rules out weekend-only pricing premiums as a lever and points toward "
    "duration-based pricing instead."
)

st.markdown("#### Trips by City Over Time")
if not df.empty and len(selected_cities) > 1:
    monthly_city = (
        df.groupby(["pickup_month", "city_name"])
        .size()
        .reset_index(name="Trips")
    )
    monthly_city["pickup_month"] = monthly_city["pickup_month"].astype(str)
    monthly_city["Month"] = pd.to_datetime(monthly_city["pickup_month"])
    fig_city_trend = px.bar(
        monthly_city,
        x="Month",
        y="Trips",
        color="city_name",
        color_discrete_sequence=px.colors.qualitative.Bold,
        labels={"city_name": "City", "Month": ""},
        barmode="stack",
    )
    fig_city_trend.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,0.02)",
        font_color="#a0b4ff",
        legend_title_text="City",
        height=340,
        margin={"t": 10},
    )
    st.plotly_chart(fig_city_trend, use_container_width=True)
elif not df.empty:
    st.caption("Select multiple cities to see city-level trip trends.")


# ══════════════════════════════════════════════════════════════════════════════
# SECTION 2: REVENUE ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("---")
st.markdown('<div class="section-title">Revenue Analysis</div>', unsafe_allow_html=True)

st.info(
    "Total revenue reached €23.9M across two years, but growth was not linear. "
    "Tesla's Model X alone generated ~€3.4M — 14% of total revenue from a single model. "
    "Understanding which brands drive disproportionate yield is the first step toward smarter "
    "fleet allocation: premium expansion outperforms volume growth on a per-day basis."
)

col_rev1, col_rev2 = st.columns([1, 1])

with col_rev1:
    st.markdown("#### Revenue by Brand")
    if not df.empty:
        rev_brand = (
            df.groupby("brand")
            .agg(total_revenue=("revenue", "sum"), avg_rev_per_trip=("revenue", "mean"), trips=("id", "count"))
            .reset_index()
            .sort_values("total_revenue", ascending=True)
        )
        rev_brand["Revenue (EUR M)"] = rev_brand["total_revenue"] / 1_000_000
        fig_brand = px.bar(
            rev_brand,
            x="Revenue (EUR M)",
            y="brand",
            orientation="h",
            color="avg_rev_per_trip",
            color_continuous_scale="Blues",
            hover_data={
                "trips": True,
                "avg_rev_per_trip": ":.0f",
                "Revenue (EUR M)": ":.2f",
            },
            labels={
                "brand": "Brand",
                "avg_rev_per_trip": "Avg €/Trip",
                "trips": "Trips",
            },
        )
        fig_brand.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(255,255,255,0.02)",
            font_color="#a0b4ff",
            coloraxis_colorbar=dict(title="Avg €/Trip"),
            margin={"t": 10},
            height=420,
        )
        st.plotly_chart(fig_brand, use_container_width=True)
    else:
        st.info("No data for current selection.")

with col_rev2:
    st.markdown("#### Cumulative Revenue Growth")
    if not df.empty:
        daily_rev = (
            df.groupby("pickup_date")["revenue"]
            .sum()
            .sort_index()
            .cumsum()
            .reset_index()
        )
        daily_rev.columns = ["Date", "Cumulative Revenue (EUR)"]
        daily_rev["Date"] = pd.to_datetime(daily_rev["Date"])
        st.area_chart(
            daily_rev.set_index("Date")[["Cumulative Revenue (EUR)"]],
            use_container_width=True,
            height=420,
        )
    else:
        st.info("No data for current selection.")

st.caption(
    "The cumulative curve shows a clear inflection in mid-2023. Revenue that took 12 months to reach "
    "€1M was surpassed by €5M in December 2023 alone. Brands like Tesla and Land Rover generate "
    "3–4× the revenue per trip vs Volkswagen or Honda — making premium fleet expansion a stronger "
    "growth lever than volume."
)


# ══════════════════════════════════════════════════════════════════════════════
# SECTION 3: OPERATIONAL INSIGHTS
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("---")
st.markdown('<div class="section-title">Operational Insights</div>', unsafe_allow_html=True)

st.info(
    "Three dimensions matter most: how cities compare on revenue per trip, how rental duration "
    "affects yield, and what customer ratings reveal about service quality. "
    "These metrics feed directly into pricing, fleet deployment, and retention decisions."
)

col_ops1, col_ops2 = st.columns([1.1, 0.9])

with col_ops1:
    st.markdown("#### City Performance: Volume vs Avg Revenue per Trip")
    if not df.empty:
        city_ops = (
            df.groupby("city_name")
            .agg(
                avg_rev=("revenue", "mean"),
                total_trips=("id", "count"),
                avg_duration_h=("dur_hours", "mean"),
            )
            .reset_index()
        )
        city_ops["avg_rev"] = city_ops["avg_rev"].round(1)
        fig_city = px.scatter(
            city_ops,
            x="total_trips",
            y="avg_rev",
            size="total_trips",
            text="city_name",
            color="avg_rev",
            color_continuous_scale="Viridis",
            labels={
                "total_trips": "Total Trips",
                "avg_rev": "Avg Revenue per Trip (EUR)",
                "city_name": "City",
            },
            size_max=60,
        )
        fig_city.update_traces(textposition="top center")
        fig_city.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(255,255,255,0.02)",
            font_color="#a0b4ff",
            showlegend=False,
            coloraxis_showscale=False,
            margin={"t": 10},
            height=380,
        )
        st.plotly_chart(fig_city, use_container_width=True)
    else:
        st.info("No data for current selection.")

with col_ops2:
    st.markdown("#### Revenue per Rental Day by Brand")
    if not df.empty:
        rev_day = (
            df.groupby("brand")["rev_per_day"]
            .mean()
            .round(1)
            .reset_index()
            .sort_values("rev_per_day", ascending=False)
            .rename(columns={"rev_per_day": "Avg Revenue per Day (EUR)"})
        )
        fig_revday = px.bar(
            rev_day,
            x="brand",
            y="Avg Revenue per Day (EUR)",
            color="Avg Revenue per Day (EUR)",
            color_continuous_scale="Plasma",
            labels={"brand": "Brand"},
        )
        fig_revday.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(255,255,255,0.02)",
            font_color="#a0b4ff",
            showlegend=False,
            coloraxis_showscale=False,
            xaxis_tickangle=-45,
            margin={"t": 10},
            height=380,
        )
        st.plotly_chart(fig_revday, use_container_width=True)
    else:
        st.info("No data for current selection.")

st.caption(
    "Barcelone and Milan command the highest average revenue per trip (€345+), while Dublin leads "
    "on volume but lags on yield. Tesla at €325/day vs Honda at €58/day represents a 5.5× yield "
    "premium — making fleet composition a critical variable in revenue planning."
)

# Customer satisfaction (conditional on rated trips)
rated_df = df.dropna(subset=["trip_rating"])
if len(rated_df) >= 10:
    st.markdown("#### Customer Satisfaction by Brand")
    st.caption(
        f"Based on {len(rated_df):,} rated trips out of {len(df):,} total "
        f"({100 * len(rated_df) / len(df):.1f}%). "
        "Low response rate — interpret trends directionally, not as definitive scores."
    )
    rating_brand = (
        rated_df.groupby("brand")["trip_rating"]
        .agg(["mean", "count"])
        .reset_index()
        .rename(columns={"mean": "Avg Rating", "count": "Rated Trips"})
        .sort_values("Avg Rating", ascending=False)
    )
    rating_brand["Avg Rating"] = rating_brand["Avg Rating"].round(2)

    fig_rating = px.bar(
        rating_brand,
        x="brand",
        y="Avg Rating",
        color="Avg Rating",
        color_continuous_scale="RdYlGn",
        range_color=[1, 5],
        hover_data={"Rated Trips": True},
        labels={"brand": "Brand"},
    )
    fig_rating.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,0.02)",
        font_color="#a0b4ff",
        yaxis_range=[0, 5],
        xaxis_tickangle=-45,
        showlegend=False,
        coloraxis_showscale=False,
        margin={"t": 10},
        height=340,
    )
    st.plotly_chart(fig_rating, use_container_width=True)
    st.caption(
        "Ratings cluster tightly between 2.8 and 3.3 across all brands — no brand is dramatically "
        "better or worse in the eyes of customers who rated their trip. The low overall rating "
        "(3.04 avg) and 2% response rate suggest either selection bias or genuine satisfaction issues "
        "that warrant deeper investigation."
    )
else:
    st.caption(
        f"Only {len(rated_df)} rated trips in current selection — not enough to show satisfaction analysis. "
        "Broaden filters to see this chart."
    )


# ══════════════════════════════════════════════════════════════════════════════
# BONUS: MAP
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("---")
with st.expander("Trip Pickup Locations Map", expanded=False):
    st.caption(
        "Up to 3,000 trips sampled randomly. Color-coded by city. "
        "Hover for revenue, brand, and rental duration."
    )
    if not df.empty:
        sample = (
            df.dropna(subset=["pickup_lat", "pickup_lon"])
            .sample(min(3000, len(df)), random_state=42)
        )
        fig_map = px.scatter_mapbox(
            sample,
            lat="pickup_lat",
            lon="pickup_lon",
            color="city_name",
            hover_data={"revenue": True, "brand": True, "dur_days": True},
            zoom=4,
            height=520,
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        fig_map.update_layout(
            mapbox_style="carto-darkmatter",
            margin={"r": 0, "t": 0, "l": 0, "b": 0},
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#a0b4ff",
            legend_title_text="City",
        )
        st.plotly_chart(fig_map, use_container_width=True)
    else:
        st.info("No data for current selection.")


# ── Footer ──────────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption(
    "Car Sharing Analytics Dashboard · Built with Streamlit & Plotly · "
    "Dataset: European Car Sharing Fleet 2022–2023"
)
