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
    .stApp {
        background-color: #0d0d1a;
        color: #e0e0ff;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f1a 0%, #1a1a2e 100%);
        border-right: 1px solid rgba(100, 120, 255, 0.15);
    }
    .hero-title {
        font-size: 2.4rem;
        font-weight: 700;
        background: linear-gradient(90deg, #6478ff, #a0b4ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.4rem;
    }
    .hero-sub {
        font-size: 1.05rem;
        color: #8898cc;
        margin-bottom: 2rem;
    }
    .card {
        background: rgba(100, 120, 255, 0.06);
        border: 1px solid rgba(100, 120, 255, 0.18);
        border-radius: 12px;
        padding: 1.4rem 1.6rem;
        height: 100%;
    }
    .card h4 {
        color: #a0b4ff;
        margin-bottom: 0.5rem;
        font-size: 1rem;
    }
    .card p {
        color: #7080a0;
        font-size: 0.88rem;
        line-height: 1.5;
        margin: 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="hero-title">Car Sharing Analytics Platform</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Operational intelligence across <strong>78,000+ trips</strong>, '
    '<strong>18 brands</strong>, and <strong>8 European cities</strong> — Jan 2022 to Dec 2023.</div>',
    unsafe_allow_html=True,
)

st.markdown("---")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        """
        <div class="card">
        <h4>📈 Usage Trends</h4>
        <p>How trip volume grew from 200 to 17,000 trips/month over two years — and what's driving the acceleration.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        """
        <div class="card">
        <h4>💶 Revenue Analysis</h4>
        <p>€24M generated across brands and cities. Tesla's Model X alone represents 14% of total revenue from a single model.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col3:
    st.markdown(
        """
        <div class="card">
        <h4>⚙️ Operational Insights</h4>
        <p>Fleet yield efficiency, city performance gaps, and customer satisfaction scores across 18 brands.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("---")
st.markdown("### Get Started")
st.markdown(
    "Open **Car Sharing Dashboard** in the sidebar to explore the full analysis with interactive filters."
)
st.caption("Built with Streamlit · Plotly · Dataset: European Car Sharing Fleet 2022–2023")
