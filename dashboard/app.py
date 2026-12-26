
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Zippto Night Owl Analysis",
    page_icon="🌙",
    layout="wide"
)

DATA_DIR = Path(__file__).parent / "data"

@st.cache_data
def load_data():
    kpi = pd.read_csv(DATA_DIR / "kpi_summary.csv")
    city_gmv = pd.read_csv(DATA_DIR / "city_gmv.csv")
    city_margin = pd.read_csv(DATA_DIR / "city_night_margin.csv")
    period = pd.read_csv(DATA_DIR / "period_summary.csv")
    experiment = pd.read_csv(DATA_DIR / "experiment_results.csv")
    return kpi, city_gmv, city_margin, period, experiment

try:
    kpi, city_gmv, city_margin, period, experiment = load_data()
except Exception as e:
    st.error(f"Could not load dashboard data: {e}")
    st.stop()

st.title("🌙 Zippto Night Owl")
st.subheader("Night Delivery Business Performance Analysis")
st.caption("16-week order analysis | Day vs Night | Since-launch performance")

kpi_dict = dict(zip(kpi.iloc[:, 0], kpi.iloc[:, 1]))

def get_kpi(keyword, default=0):
    for key, value in kpi_dict.items():
        if keyword.lower() in str(key).lower():
            try:
                return float(value)
            except (ValueError, TypeError):
                return default
    return default

page = st.sidebar.radio(
    "Navigation",
    [
        "Executive Overview",
        "Day vs Night",
        "City Performance",
        "Customer & Experiment"
    ]
)

if page == "Executive Overview":
    st.header("Executive Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Delivered Orders", f"{get_kpi('total delivered orders'):,.0f}")
    c2.metric("Night Order Share", f"{get_kpi('night order share'):.2f}%")
    c3.metric("Night Contribution / Order", f"₹{get_kpi('night contribution'):.2f}")
    c4.metric("Night Repeat Rate", f"{get_kpi('night repeat'):.2f}%")

    st.divider()
    st.subheader("Business Insights")

    st.markdown("""
    - Night orders represent a smaller share of total orders.
    - Night delivery has stronger on-time performance than daytime delivery.
    - Night contribution margin is negative, indicating a profitability challenge.
    - Hyderabad has the weakest contribution margin per night order.
    - Night customers show a high repeat-purchase rate.
    """)

    st.subheader("City-wise Net GMV")

    st.plotly_chart(
        px.bar(
            city_gmv,
            x="city",
            y="net_gmv",
            color="city",
            title="Net GMV by City Since Launch"
        ),
        use_container_width=True
    )

elif page == "Day vs Night":
    st.header("Day vs Night Performance")
    st.dataframe(period, use_container_width=True)

    if "period" in period.columns:
        st.plotly_chart(
            px.bar(
                period,
                x="period",
                y="aov",
                color="period",
                title="Average Order Value: Day vs Night"
            ),
            use_container_width=True
        )

        st.plotly_chart(
            px.bar(
                period,
                x="period",
                y="on_time_percentage",
                color="period",
                title="On-time Delivery: Day vs Night"
            ),
            use_container_width=True
        )

elif page == "City Performance":
    st.header("City Performance")

    st.subheader("Net GMV by City")
    st.dataframe(city_gmv, use_container_width=True)

    st.plotly_chart(
        px.bar(
            city_gmv,
            x="city",
            y="net_gmv",
            color="city",
            title="City-wise Net GMV"
        ),
        use_container_width=True
    )

    st.subheader("Night Contribution Margin by City")
    st.dataframe(city_margin, use_container_width=True)

    st.plotly_chart(
        px.bar(
            city_margin,
            x="city",
            y="contribution_margin_per_night_order",
            color="city",
            title="Night Contribution Margin per Order"
        ),
        use_container_width=True
    )

elif page == "Customer & Experiment":
    st.header("Customer & Experiment Analysis")

    st.subheader("Experiment Results")
    st.dataframe(experiment, use_container_width=True)

    st.subheader("Night Orders per Assigned User")

    st.plotly_chart(
        px.bar(
            experiment,
            x="experiment_group",
            y="night_orders_per_user",
            color="experiment_group",
            title="Night Orders per Assigned User"
        ),
        use_container_width=True
    )

    st.info(
        "The experiment comparison shows the observed difference "
        "between free-delivery and control groups. It does not, by "
        "itself, establish statistical significance."
    )

st.divider()
st.caption("Zippto Night Owl | Data Analytics Project | December 2026")
