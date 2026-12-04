import streamlit as st
import pandas as pd
import pyarrow.parquet as pq
from pathlib import Path


left, center, right = st.columns([1, 4, 1])

with center:

    if st.session_state["host_id"] == "000000":
        st.info("Please log in to access the dashboard.")

        if st.button("Sign in"):
            del st.session_state["host_id"]
            st.rerun()

        st.stop()




    DATA_PATH = "processed_features.parquet"





    # Styling
    st.markdown("""
    <style>
    h1, h2, h3 {
        color: #184332 !important;
    }

    .st-key-dashboard-overview,
    .st-key-dashboard-performance,
    .st-key-dashboard-distribution,
    .st-key-dashboard-pricing,
    .st-key-dashboard-listings {
        background-color: #FEFDF9 !important;
        border-radius: 15px !important;
    }

    .st-key-performance-chart,
    .st-key-neighbourhood-chart,
    .st-key-property-chart,
    .st-key-room-chart {
        background-color: #F4EBDC !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 15px !important;
    }

    .st-key-performance-chart [data-testid="stPlotlyChart"],
    .st-key-performance-chart [data-testid="stVegaLiteChart"],
    .st-key-performance-chart [data-testid="stArrowVegaLiteChart"] {
        border: none !important;
        box-shadow: none !important;
    }

    .st-key-performance-chart iframe,
    .st-key-neighbourhood-chart iframe,
    .st-key-property-chart iframe,
    .st-key-room-chart iframe {
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
    }

    .st-key-performance-chart {
        border-radius: 12px !important;
        overflow: hidden !important;
    }

    .st-key-performance-chart [data-testid="stDataFrame"],
    .st-key-performance-chart table {
        border-radius: 12px !important;
        overflow: hidden !important;
        border-collapse: separate !important;
        border-spacing: 0 !important;
    }

    [data-testid="stElementToolbar"] {
        display: none !important;
    }
    
    </style>
    """, unsafe_allow_html=True)




    # Load Host Listings
    try:
        table = pq.read_table(
            DATA_PATH,
            filters=[
                ("host_id", "==", int(st.session_state["host_id"]))
            ]
        )

        df = table.to_pandas()

    except Exception as error:
        st.error(f"Could not load dashboard data: {error}")
        st.stop()


    if df.empty:
        st.warning("No listings found for this host.")
        st.stop()


    # Helper Functions
    def get_numeric(column):
        return pd.to_numeric(
            df[column], errors="coerce"
        ).fillna(0)


    def category_counts(prefix):
        columns = [
            column for column in df.columns
            if column.startswith(prefix)
        ]

        if not columns:
            return pd.DataFrame()

        counts = (
            df[columns]
            .fillna(False)
            .astype(bool)
            .sum()
        )

        counts = counts[counts > 0].sort_values(ascending=False)

        counts.index = counts.index.str.replace(
            prefix, "", regex=False
        )

        return counts.rename_axis("Category").reset_index(
            name="Listings"
        )

    def display_chart(data, key, x=None, y=None, horizontal=False):
        view_mode = st.segmented_control(
            "View",
            options=["Chart", "Table"],
            default="Chart",
            key=f"{key}-view"
        )

        if view_mode == "Chart":
            with st.container(key=f"{key}-chart"):
                st.bar_chart(
                    data,
                    x=x,
                    y=y,
                    horizontal=horizontal
                )
        else:
            st.dataframe(
                data.reset_index() if data.index.name else data,
                use_container_width=True,
                hide_index=True
            )


    # Dashboard Title
    st.title("Host Dashboard")
    st.caption("Overview of your Airbnb listings and performance.")


    # Host Overview
    with st.container(border=True, key="dashboard-overview"):

        st.subheader("Host Overview")

        st.markdown(
            "<hr style='margin: 0 0 10px 0;'>",
            unsafe_allow_html=True
        )

        total_listings = len(df)

        is_superhost = (
            df["host_is_superhost_t"]
            .fillna(False)
            .astype(bool)
            .any()
        )

        total_reviews = get_numeric("hist_review_count").sum()

        average_availability = get_numeric(
            "availability_365"
        ).mean()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Listings", f"{total_listings:,}")

        col2.metric(
            "Host Status",
            "Superhost" if is_superhost else "Regular Host"
        )

        col3.metric(
            "Historical Reviews",
            f"{total_reviews:,.0f}"
        )

        col4.metric(
            "Average Availability",
            f"{average_availability:.0f} days"
        )


    # Listing Performance
    with st.container(border=True, key="dashboard-performance"):

        st.subheader("Listing Performance")

        st.markdown(
            "<hr style='margin: 0 0 10px 0;'>",
            unsafe_allow_html=True
        )

        total_reviews_ltm = get_numeric("hist_reviews_ltm").sum()
        total_reviews_l30d = get_numeric("hist_reviews_l30d").sum()
        average_reviews_month = get_numeric(
            "hist_reviews_per_month"
        ).mean()

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Reviews (Last 12 Months)",
            f"{total_reviews_ltm:,.0f}"
        )

        col2.metric(
            "Reviews (Last 30 Days)",
            f"{total_reviews_l30d:,.0f}"
        )

        col3.metric(
            "Average Reviews per Month",
            f"{average_reviews_month:.2f}"
        )

        st.markdown("**Top 10 Listings by Historical Reviews**")

        performance = df[
            ["name", "hist_review_count"]
        ].copy()

        performance["hist_review_count"] = pd.to_numeric(
            performance["hist_review_count"],
            errors="coerce"
        ).fillna(0)

        performance = (
            performance
            .sort_values("hist_review_count", ascending=False)
            .head(10)
        )

        display_chart(
            performance.set_index("name"),
            key="performance",
            horizontal=True
        )


    # Listing Distribution
    with st.container(border=True, key="dashboard-distribution"):

        st.subheader("Listing Distribution")

        st.markdown(
            "<hr style='margin: 0 0 10px 0;'>",
            unsafe_allow_html=True
        )

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**By Neighbourhood**")

            neighbourhood_counts = category_counts(
                "neighbourhood_cleansed_"
            )

            if not neighbourhood_counts.empty:
                display_chart(
                    neighbourhood_counts.head(10),
                    key="neighbourhood",
                    x="Category",
                    y="Listings",
                    horizontal=True
                )

        with col2:
            st.markdown("**By Property Type**")

            property_counts = category_counts(
                "property_type_"
            )

            if not property_counts.empty:
                display_chart(
                    property_counts.head(10),
                    key="property",
                    x="Category",
                    y="Listings",
                    horizontal=True
                )

        st.markdown("**By Room Type**")

        room_counts = category_counts("room_type_")

        if not room_counts.empty:
            display_chart(
                room_counts,
                key="room",
                x="Category",
                y="Listings"
            )


    # Pricing Overview
    with st.container(border=True, key="dashboard-pricing"):

        st.subheader("Pricing Overview")

        st.markdown(
            "<hr style='margin: 0 0 10px 0;'>",
            unsafe_allow_html=True
        )

        prices = get_numeric("price")
        minimum_nights = get_numeric("minimum_nights")
        accommodates = get_numeric("accommodates")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Average Listing Price",
            f"{prices.mean():,.2f}"
        )

        col2.metric(
            "Median Listing Price",
            f"{prices.median():,.2f}"
        )

        col3.metric(
            "Average Minimum Nights",
            f"{minimum_nights.mean():.1f}"
        )

        col4.metric(
            "Average Guest Capacity",
            f"{accommodates.mean():.1f}"
        )


    # Listing Details
    with st.container(border=True, key="dashboard-listings"):

        st.subheader("Your Listings")

        st.markdown(
            "<hr style='margin: 0 0 10px 0;'>",
            unsafe_allow_html=True
        )

        display_columns = [
            "id",
            "name",
            "price",
            "accommodates",
            "minimum_nights",
            "availability_365",
            "hist_review_count"
        ]

        st.dataframe(
            df[display_columns],
            use_container_width=True,
            hide_index=True
        )
