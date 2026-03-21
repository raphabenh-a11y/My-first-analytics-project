# Car Sharing Analytics Dashboard

A professional Streamlit analytics dashboard for a car-sharing dataset, built as part of a cloud analytics lab.

## Features

- **Data Loading**: Loads and merges trips, cars, and cities datasets with caching
- **Filters**: Sidebar filters by car brand and date range
- **KPI Metrics**: Total trips, top car by revenue, total distance, total revenue
- **Visualizations**:
  - Trips Over Time
  - Revenue Per Car Model
  - Cumulative Revenue Growth
  - Number of Trips Per Car Model
  - Average Trip Duration by City
  - Revenue by City
  - Bonus: Interactive trip map

## Project Structure

```
├── datasets/
│   ├── trips.csv
│   ├── cars.csv
│   └── cities.csv
├── pages/
│   └── car_sharing_dashboard.py
├── app.py
├── requirements.txt
└── README.md
```

## Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Cloud

1. Push this repository to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Select this repository and `app.py` as the entry point
4. Click Deploy
