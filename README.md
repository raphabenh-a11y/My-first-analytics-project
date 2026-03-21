# Car Sharing Analytics Dashboard

A decision-oriented analytics dashboard built with Streamlit, covering **78,000+ trips** across **8 European cities** from a car-sharing fleet dataset spanning January 2022 to December 2023.

## Business Goal

This dashboard transforms raw operational data into actionable intelligence for fleet operators and business analysts. Rather than listing metrics, it answers questions that drive decisions: *Which cities generate the highest yield per trip? Which brands should the fleet expand? Where did revenue growth accelerate — and why?*

## Dataset

| File | Description |
|------|-------------|
| `trips.csv` | 78,346 trip records with pickup/dropoff times, coordinates, revenue |
| `cars.csv` | 300 vehicles across 18 brands, mapped to cities |
| `cities.csv` | 9 European cities with geographic coordinates |
| `customers.csv` | 14,026 unique customers with registration dates |
| `ratings.csv` | ~1,550 trip ratings on a 1–5 scale (~2% response rate) |

**Data notes:**
- 197 trips with negative duration are filtered automatically on load
- City ID 9 (Zurich) exists in `cities.csv` but has no associated vehicles — it is safely excluded from all analyses
- Revenue = `daily_price × rental_days × 1.3` (a 30% service markup is baked into the source data)
- The `distance` column reflects straight-line pickup-to-dropoff distance, not actual driven distance — it is not used for yield calculations

## Features

### Sidebar Filters
- **Car Brand** — multiselect across 18 brands
- **City** — multiselect across 8 cities
- **Date Range** — slider from Jan 2022 to Dec 2023
- Live feedback: trips selected + revenue total update in real time

### KPI Row
- Total Trips · Total Revenue · Avg Trip Duration · Top Revenue Model · Avg Customer Rating

### Section 1: Usage Trends
- Monthly trip volume line chart (90× growth over 24 months)
- Trip distribution by day of week (remarkably flat — no weekend skew)
- Stacked monthly trips by city

### Section 2: Revenue Analysis
- Revenue by brand with avg revenue/trip overlay (horizontal bar, color-encoded)
- Cumulative revenue growth area chart (clear 2023 inflection point)

### Section 3: Operational Insights
- City performance bubble chart: volume vs average revenue per trip
- Revenue per rental day by brand (Tesla: €325/day vs Honda: €58/day — 5.5× gap)
- Customer satisfaction by brand (conditional — only shown when enough rated trips are in selection)

### Bonus
- Interactive trip pickup map (up to 3,000 sampled trips, color-coded by city, `carto-darkmatter` style)

## Tech Stack

- Python 3.10+
- [Streamlit](https://streamlit.io) ≥ 1.32.0
- [Pandas](https://pandas.pydata.org) ≥ 2.0.0
- [Plotly](https://plotly.com/python/) ≥ 5.18.0

## Project Structure

```
├── datasets/
│   ├── trips.csv
│   ├── cars.csv
│   ├── cities.csv
│   ├── customers.csv
│   └── ratings.csv
├── pages/
│   └── car_sharing_dashboard.py
├── app.py
├── requirements.txt
└── README.md
```

## Local Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

The app will open at `http://localhost:8501`. Navigate to **Car Sharing Dashboard** in the sidebar.

## Deploy on Streamlit Cloud

1. Push this repository to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub account and select this repository
4. Set **Main file path** to `app.py`
5. Click **Deploy** — no secrets or environment variables required

The app reads only local CSV files from the `datasets/` directory, which is bundled with the repository.
