import streamlit as st

st.set_page_config(
    page_title="Car Sharing Analytics",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f1a 0%, #1a1a2e 100%);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🚗 Car Sharing Analytics Platform")
st.markdown("---")

st.markdown(
    """
    Welcome to the **Car Sharing Analytics Platform** — a professional dashboard to explore
    trip data, revenue trends, and vehicle performance across cities.

    ### How to navigate
    Use the **sidebar** on the left to open the **Car Sharing Dashboard** page, where you can:
    - Filter data by car brand and date range
    - View key business metrics
    - Explore interactive visualizations
    """
)

col1, col2, col3 = st.columns(3)
with col1:
    st.info("**Trips** — Explore trip patterns over time and by car model.")
with col2:
    st.info("**Revenue** — Analyse revenue per model, city, and cumulative growth.")
with col3:
    st.info("**Geography** — Map trips and explore city-level performance.")

st.markdown("---")
st.caption("Built with Streamlit · Data: Car Sharing Dataset")
