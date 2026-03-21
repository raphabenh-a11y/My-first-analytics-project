import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Car Sharing Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    /* Page background */
    .stApp { background-color: #0d0d1a; color: #e0e0ff; }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f1a 0%, #1a1a2e 100%);
    }

    /* Metric cards */
    [data-testid="metric-container"] {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(100,120,255,0.3);
        border-radius: 12px;
        padding: 16px;
        backdrop-filter: blur(8px);
    }

    /* Headings */
    h1, h2, h3 { color: #a0b4ff; }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        background: rgba(255,255,255,0.05);
        border-radius: 8px 8px 0 0;
        color: #a0b4ff;
        border: 1px solid rgba(100,120,255,0.2);
    }
    .stTabs [aria-selected="true"] {
        background: rgba(100,120,255,0.2);
        border-color: rgba(100,120,255,0.6);
    }

    /* Divider */
    hr { border-color: rgba(100,120,255,0.2); }
    </style>
    """,
    unsafe_allow_html=True,
)


# ── Data Loading ───────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    trips = pd.read_csv("datasets/trips.csv")
    cars = pd.read_csv("datasets/cars.csv")
    cities = pd.read_csv("datasets/cities.csv")
    return trips, cars, cities


@st.cache_data
def prepare_data(trips, cars, cities):
    # Merge trips with cars
    trips_merged = trips.merge(
        cars, left_on="car_id", right_on="id", suffixes=("", "_car")
    )
    # Merge with cities
    trips_merged = trips_merged.merge(cities, on="city_id")

    # Drop id columns
    cols_to_drop = [
        c
        for c in ["id", "id_car", "car_id", "city_id", "customer_id"]
        if c in trips_merged.columns
    ]
    trips_merged = trips_merged.drop(columns=cols_to_drop)

    # Date engineering
    trips_merged["pickup_time"] = pd.to_datetime(trips_merged["pickup_time"])
    trips_merged["dropoff_time"] = pd.to_datetime(trips_merged["dropoff_time"])
    trips_merged["pickup_date"] = trips_merged["pickup_time"].dt.date
    trips_merged["trip_duration_min"] = (
        (trips_merged["dropoff_time"] - trips_merged["pickup_time"]).dt.total_seconds()
        / 60
    ).round(2)

    return trips_merged


# ── Load & prepare ─────────────────────────────────────────────────────────────
with st.spinner("Loading data…"):
    trips_raw, cars_raw, cities_raw = load_data()
    df = prepare_data(trips_raw, cars_raw, cities_raw)


# ── Sidebar Filters ────────────────────────────────────────────────────────────
st.sidebar.header("🔍 Filters")

brands = sorted(df["brand"].unique().tolist())
selected_brands = st.sidebar.multiselect(
    "Select Car Brand",
    options=brands,
    default=brands,
)

min_date = df["pickup_date"].min()
max_date = df["pickup_date"].max()
date_range = st.sidebar.date_input(
    "Date Range",
    value=[min_date, max_date],
    min_value=min_date,
    max_value=max_date,
)

# Apply filters
filtered = df[df["brand"].isin(selected_brands)] if selected_brands else df.copy()
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    filtered = filtered[
        (filtered["pickup_date"] >= date_range[0])
        & (filtered["pickup_date"] <= date_range[1])
    ]

st.sidebar.markdown("---")
st.sidebar.caption(f"**{len(filtered):,}** trips selected")


# ── Page Header ────────────────────────────────────────────────────────────────
st.title("📊 Car Sharing Dashboard")
st.markdown("---")


# ── Business Metrics ───────────────────────────────────────────────────────────
total_trips = len(filtered)
total_distance = filtered["distance"].sum()
total_revenue = filtered["revenue"].sum()
top_car = (
    filtered.groupby("model")["revenue"].sum().idxmax()
    if not filtered.empty
    else "N/A"
)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric(label="Total Trips", value=f"{total_trips:,}")
with col2:
    st.metric(label="Top Car Model by Revenue", value=top_car)
with col3:
    st.metric(label="Total Distance (km)", value=f"{total_distance:,.0f}")
with col4:
    st.metric(label="Total Revenue (€)", value=f"{total_revenue:,.0f}")

st.markdown("---")


# ── Data Preview ───────────────────────────────────────────────────────────────
with st.expander("🗃️ Data Preview", expanded=False):
    st.write(filtered.head(20))


# ── Visualizations ─────────────────────────────────────────────────────────────
st.subheader("📈 Visualizations")

tab1, tab2, tab3 = st.tabs(["Revenue", "Trips", "Geography & Bonus"])


# ─── Tab 1: Revenue ────────────────────────────────────────────────────────────
with tab1:
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("##### Revenue Per Car Model")
        if not filtered.empty:
            revenue_by_model = (
                filtered.groupby("model")["revenue"]
                .sum()
                .sort_values(ascending=False)
                .reset_index()
                .rename(columns={"model": "Car Model", "revenue": "Revenue (€)"})
            )
            st.bar_chart(revenue_by_model.set_index("Car Model"))
        else:
            st.info("No data available for the current selection.")

    with col_b:
        st.markdown("##### Revenue by City")
        if not filtered.empty:
            revenue_by_city = (
                filtered.groupby("city_name")["revenue"]
                .sum()
                .sort_values(ascending=False)
                .reset_index()
                .rename(columns={"city_name": "City", "revenue": "Revenue (€)"})
            )
            st.bar_chart(revenue_by_city.set_index("City"))
        else:
            st.info("No data available for the current selection.")

    st.markdown("##### Cumulative Revenue Growth Over Time")
    if not filtered.empty:
        daily_revenue = (
            filtered.groupby("pickup_date")["revenue"]
            .sum()
            .sort_index()
            .cumsum()
            .reset_index()
            .rename(columns={"pickup_date": "Date", "revenue": "Cumulative Revenue (€)"})
        )
        daily_revenue["Date"] = pd.to_datetime(daily_revenue["Date"])
        st.area_chart(daily_revenue.set_index("Date"))
    else:
        st.info("No data available for the current selection.")


# ─── Tab 2: Trips ─────────────────────────────────────────────────────────────
with tab2:
    st.markdown("##### Trips Over Time")
    if not filtered.empty:
        trips_by_date = (
            filtered.groupby("pickup_date")
            .size()
            .reset_index(name="Number of Trips")
            .rename(columns={"pickup_date": "Date"})
        )
        trips_by_date["Date"] = pd.to_datetime(trips_by_date["Date"])
        st.line_chart(trips_by_date.set_index("Date"))
    else:
        st.info("No data available for the current selection.")

    col_c, col_d = st.columns(2)

    with col_c:
        st.markdown("##### Number of Trips Per Car Model")
        if not filtered.empty:
            trips_by_model = (
                filtered.groupby("model")
                .size()
                .sort_values(ascending=False)
                .reset_index(name="Number of Trips")
                .rename(columns={"model": "Car Model"})
            )
            st.bar_chart(trips_by_model.set_index("Car Model"))
        else:
            st.info("No data available for the current selection.")

    with col_d:
        st.markdown("##### Average Trip Duration by City (minutes)")
        if not filtered.empty:
            avg_duration = (
                filtered.groupby("city_name")["trip_duration_min"]
                .mean()
                .round(1)
                .sort_values(ascending=False)
                .reset_index()
                .rename(
                    columns={
                        "city_name": "City",
                        "trip_duration_min": "Avg Duration (min)",
                    }
                )
            )
            st.bar_chart(avg_duration.set_index("City"))
        else:
            st.info("No data available for the current selection.")


# ─── Tab 3: Geography & Bonus ─────────────────────────────────────────────────
with tab3:
    st.markdown("##### 🗺️ Bonus: Trip Pickup Locations by City")
    st.caption("Sample of up to 2,000 trips plotted on an interactive map.")

    if not filtered.empty:
        sample = filtered.dropna(subset=["pickup_lat", "pickup_lon"]).head(2000)
        fig = px.scatter_mapbox(
            sample,
            lat="pickup_lat",
            lon="pickup_lon",
            color="city_name",
            hover_data={"revenue": True, "distance": True, "brand": True},
            zoom=4,
            height=500,
            title="Trip Pickup Locations",
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        fig.update_layout(
            mapbox_style="carto-darkmatter",
            margin={"r": 0, "t": 40, "l": 0, "b": 0},
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#a0b4ff",
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data available for the current selection.")

    st.markdown("##### Revenue Distribution by Car Brand")
    if not filtered.empty:
        fig2 = px.box(
            filtered,
            x="brand",
            y="revenue",
            color="brand",
            title="Revenue Distribution per Brand",
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        fig2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(255,255,255,0.03)",
            font_color="#a0b4ff",
            showlegend=False,
        )
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("No data available for the current selection.")


st.markdown("---")
st.caption("Car Sharing Analytics Dashboard · Built with Streamlit & Plotly")
