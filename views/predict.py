import streamlit as st
import pandas as pd
import pyarrow.parquet as pq
from predict import predict_one


# Import Host Listings
table = pq.read_table(
    "processed_features.parquet",
    filters=[("host_id", "==", int(st.session_state["host_id"]))]
)

host_listings = table.select(["id", "name"]).to_pylist()

host_listings = [
    [value["id"], value["name"]]
    for value in host_listings
]

st.markdown("""
<style>
h1, h2, h3 {
    color: #184332 !important;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
.st-key-listing-import,
.st-key-host-information,
.st-key-location,
.st-key-property-information,
.st-key-pricing,
.st-key-booking-rules,
.st-key-availability,
.st-key-host-listing-counts,
.st-key-bathroom-information,
.st-key-historical-reviews {
    background-color: #FEFDF9 !important;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
.stButton > button {
    background-color: #184332 !important;
    color: #FEFDF9 !important;
    border-color: #184332 !important;
}

.stButton > button:hover {
    background-color: #245B45 !important;
    border-color: #245B45 !important;
}
</style>
""", unsafe_allow_html=True)

# Session State
if "imported_data" not in st.session_state:
    st.session_state.imported_data = None


# Host Information
host_numeric_fields = [
    "hosts_time_as_user_months",
    "hosts_time_as_host_months",
    "host_listings_count"
]

host_boolean_fields = {
    "Superhost": "host_is_superhost_t",
    "Has Profile Picture": "host_has_profile_pic_t",
    "Identity Verified": "host_identity_verified_t"
}


# Location
location_numeric_fields = [
    "latitude",
    "longitude"
]

neighbourhood_options = [
    "Embakasi Central",
    "Embakasi East",
    "Embakasi South",
    "Embakasi West",
    "Kamukunji",
    "Kasarani",
    "Kibra",
    "Kilimani",
    "Langata",
    "Makadara",
    "Roysambu",
    "Ruaraka",
    "Starehe",
    "Westlands"
]


# Property Information
property_numeric_fields = [
    "accommodates",
    "bedrooms",
    "beds"
]

property_type_options = [
    "Bus",
    "Earthen home",
    "Entire bungalow",
    "Entire cabin",
    "Entire chalet",
    "Entire condo",
    "Entire cottage",
    "Entire guest suite",
    "Entire guesthouse",
    "Entire home",
    "Entire loft",
    "Entire rental unit",
    "Entire serviced apartment",
    "Entire townhouse",
    "Entire vacation home",
    "Entire villa",
    "Private room",
    "Private room in bed and breakfast",
    "Private room in cabin",
    "Private room in condo",
    "Private room in cottage",
    "Private room in guest suite",
    "Private room in guesthouse",
    "Private room in home",
    "Private room in loft",
    "Private room in nature lodge",
    "Private room in rental unit",
    "Private room in serviced apartment",
    "Private room in tent",
    "Private room in townhouse",
    "Private room in villa",
    "Room in aparthotel",
    "Room in bed and breakfast",
    "Room in boutique hotel",
    "Room in hotel",
    "Room in serviced apartment",
    "Shipping container",
    "Tent",
    "Tiny home",
    "Tower",
    "Treehouse"
]

room_type_options = [
    "Hotel room",
    "Private room"
]


# Pricing
pricing_fields = [
    "price",
    "price_quote_total_price",
    "price_quote_price_per_night"
]


# Booking Rules
booking_fields = [
    "minimum_nights",
    "maximum_nights",
    "minimum_minimum_nights",
    "maximum_minimum_nights",
    "minimum_maximum_nights",
    "maximum_maximum_nights",
    "minimum_nights_avg_ntm",
    "maximum_nights_avg_ntm"
]


# Availability
availability_fields = [
    "availability_30",
    "availability_60",
    "availability_90",
    "availability_365",
    "availability_eoy"
]


# Host Listing Counts
host_listing_count_fields = [
    "calculated_host_listings_count",
    "calculated_host_listings_count_entire_homes",
    "calculated_host_listings_count_private_rooms",
    "calculated_host_listings_count_shared_rooms"
]


# Bathroom Information
bathroom_fields = [
    "private_bath",
    "shared_bath",
    "bath",
    "Private_half_bath",
    "Half_bath",
    "Shared_half_bath"
]


# Historical Reviews
historical_review_fields = [
    "hist_review_count",
    "hist_reviews_ltm",
    "hist_reviews_l30d",
    "hist_reviews_ly",
    "hist_reviews_per_month"
]





left, center, right = st.columns([1, 4, 1])

with center:
    st.title("Predict Review Activity")
    # Listing Import
    with st.container(border=True, key="listing-import"):

        st.subheader("Listing Import")

        st.markdown(
            "<hr style='margin: 0 0 10px 0;'>",
            unsafe_allow_html=True
        )

        def clear_selection():
            st.session_state["selected_listing"] = None
            st.session_state["manual_updated"] = True
            st.session_state["manual_imported"] = True

        if "manual_updated" not in st.session_state:
            st.session_state["manual_updated"] = False
        if "manual_imported" not in st.session_state:
            st.session_state["manual_imported"] = False

        # Host Listings
        if host_listings:
            selected_listing = st.selectbox(
                "Your Listings",
                options=host_listings,
                index=None,
                placeholder="Select a listing...",
                format_func=lambda v: f"{v[1]} (ID: {v[0]})",
                key="selected_listing"
            )

            if selected_listing:
                st.session_state["manual_listing_id"] = str(selected_listing[0])
                st.session_state["manual_updated"] = False

        # Manual Import
        listing_id = st.text_input(
            "Listing ID",
            on_change=clear_selection,
            key="manual_listing_id"
        )
        import_data = st.button("Import Data")

        if import_data or st.session_state["manual_imported"]:

            try:
                listing_data = pd.read_parquet(
                    "processed_features.parquet",
                    filters=[("id", "=", int(listing_id))]
                )

                if listing_data.empty:
                    st.error("Listing ID not found.")

                else:
                    imported_data = listing_data.iloc[0]

                    st.session_state.imported_data = imported_data

                    # Update Numeric Inputs
                    all_numeric_fields = (
                        host_numeric_fields
                        + location_numeric_fields
                        + property_numeric_fields
                        + pricing_fields
                        + booking_fields
                        + availability_fields
                        + host_listing_count_fields
                        + bathroom_fields
                        + historical_review_fields
                    )

                    for column in all_numeric_fields:

                        value = imported_data[column]

                        if pd.isna(value):
                            value = 0

                        st.session_state[f"number_{column}"] = (
                            value.item()
                            if hasattr(value, "item")
                            else value
                        )

                    # Update Boolean Inputs
                    for column in host_boolean_fields.values():

                        value = imported_data[column]

                        st.session_state[f"boolean_{column}"] = (
                            "True" if bool(value) else "False"
                        )

                    # Update Categorical Inputs
                    category_groups = {
                        "neighbourhood_cleansed": neighbourhood_options,
                        "property_type": property_type_options,
                        "room_type": room_type_options
                    }

                    for prefix, options in category_groups.items():

                        selected_category = next(
                            (
                                option
                                for option in options
                                if bool(imported_data[f"{prefix}_{option}"])
                            ),
                            options[0]
                        )

                        st.session_state[f"category_{prefix}"] = (
                            selected_category
                        )

                    st.success("Listing data imported.")

            except ValueError:
                st.error("Please enter a valid Listing ID.")

            except Exception as error:
                st.error(f"Could not import data: {error}")

            st.session_state["manual_imported"] = False


    # Host Information
    with st.container(border=True, key="host-information"):

        st.subheader("Host Information")

        st.markdown(
            "<hr style='margin: 0 0 10px 0;'>",
            unsafe_allow_html=True
        )

        hosts_time_as_user_months = st.number_input(
            "Host Time as User (Months)",
            key="number_hosts_time_as_user_months",
            step=1
        )

        hosts_time_as_host_months = st.number_input(
            "Host Time as Host (Months)",
            key="number_hosts_time_as_host_months",
            step=1
        )

        host_listings_count = st.number_input(
            "Host Listings Count",
            key="number_host_listings_count",
            step=1
        )

        host_is_superhost = st.selectbox(
            "Superhost",
            ["True", "False"],
            key="boolean_host_is_superhost_t"
        )

        host_has_profile_pic = st.selectbox(
            "Has Profile Picture",
            ["True", "False"],
            key="boolean_host_has_profile_pic_t"
        )

        host_identity_verified = st.selectbox(
            "Identity Verified",
            ["True", "False"],
            key="boolean_host_identity_verified_t"
        )


    # Location
    with st.container(border=True, key="location"):

        st.subheader("Location")

        st.markdown(
            "<hr style='margin: 0 0 10px 0;'>",
            unsafe_allow_html=True
        )

        latitude = st.number_input(
            "Latitude",
            key="number_latitude",
            step=0.01,
            format="%.6f"
        )

        longitude = st.number_input(
            "Longitude",
            key="number_longitude",
            step=0.01,
            format="%.6f"
        )

        neighbourhood_cleansed = st.selectbox(
            "Neighbourhood",
            neighbourhood_options,
            key="category_neighbourhood_cleansed"
        )


    # Property Information
    with st.container(border=True, key="property-information"):

        st.subheader("Property Information")

        st.markdown(
            "<hr style='margin: 0 0 10px 0;'>",
            unsafe_allow_html=True
        )

        accommodates = st.number_input(
            "Accommodates",
            key="number_accommodates",
            step=1
        )

        bedrooms = st.number_input(
            "Bedrooms",
            key="number_bedrooms",
            step=0.01
        )

        beds = st.number_input(
            "Beds",
            key="number_beds",
            step=0.01
        )

        property_type = st.selectbox(
            "Property Type",
            property_type_options,
            key="category_property_type"
        )

        room_type = st.selectbox(
            "Room Type",
            room_type_options,
            key="category_room_type"
        )


    # Pricing
    with st.container(border=True, key="pricing"):

        st.subheader("Pricing")

        st.markdown(
            "<hr style='margin: 0 0 10px 0;'>",
            unsafe_allow_html=True
        )

        price = st.number_input(
            "Price",
            key="number_price",
            step=0.01
        )

        price_quote_total_price = st.number_input(
            "Quote Total Price",
            key="number_price_quote_total_price",
            step=0.01
        )

        price_quote_price_per_night = st.number_input(
            "Quote Price Per Night",
            key="number_price_quote_price_per_night",
            step=0.01
        )


    # Booking Rules
    with st.container(border=True, key="booking-rules"):

        st.subheader("Booking Rules")

        st.markdown(
            "<hr style='margin: 0 0 10px 0;'>",
            unsafe_allow_html=True
        )

        minimum_nights = st.number_input(
            "Minimum Nights",
            key="number_minimum_nights",
            step=0.01
        )

        maximum_nights = st.number_input(
            "Maximum Nights",
            key="number_maximum_nights",
            step=0.01
        )

        minimum_minimum_nights = st.number_input(
            "Minimum Minimum Nights",
            key="number_minimum_minimum_nights",
            step=0.01
        )

        maximum_minimum_nights = st.number_input(
            "Maximum Minimum Nights",
            key="number_maximum_minimum_nights",
            step=0.01
        )

        minimum_maximum_nights = st.number_input(
            "Minimum Maximum Nights",
            key="number_minimum_maximum_nights",
            step=0.01
        )

        maximum_maximum_nights = st.number_input(
            "Maximum Maximum Nights",
            key="number_maximum_maximum_nights",
            step=0.01
        )

        minimum_nights_avg_ntm = st.number_input(
            "Minimum Nights Average",
            key="number_minimum_nights_avg_ntm",
            step=0.01
        )

        maximum_nights_avg_ntm = st.number_input(
            "Maximum Nights Average",
            key="number_maximum_nights_avg_ntm",
            step=0.01
        )


    # Availability
    with st.container(border=True, key="availability"):

        st.subheader("Availability")

        st.markdown(
            "<hr style='margin: 0 0 10px 0;'>",
            unsafe_allow_html=True
        )

        availability_30 = st.number_input(
            "Availability (30 Days)",
            key="number_availability_30",
            step=1
        )

        availability_60 = st.number_input(
            "Availability (60 Days)",
            key="number_availability_60",
            step=1
        )

        availability_90 = st.number_input(
            "Availability (90 Days)",
            key="number_availability_90",
            step=1
        )

        availability_365 = st.number_input(
            "Availability (365 Days)",
            key="number_availability_365",
            step=1
        )

        availability_eoy = st.number_input(
            "Availability (End of Year)",
            key="number_availability_eoy",
            step=1
        )


    # Host Listing Counts
    with st.container(border=True, key="host-listing-counts"):

        st.subheader("Host Listing Counts")

        st.markdown(
            "<hr style='margin: 0 0 10px 0;'>",
            unsafe_allow_html=True
        )

        calculated_host_listings_count = st.number_input(
            "Calculated Host Listings Count",
            key="number_calculated_host_listings_count",
            step=1
        )

        calculated_host_listings_count_entire_homes = st.number_input(
            "Entire Homes",
            key="number_calculated_host_listings_count_entire_homes",
            step=1
        )

        calculated_host_listings_count_private_rooms = st.number_input(
            "Private Rooms",
            key="number_calculated_host_listings_count_private_rooms",
            step=1
        )

        calculated_host_listings_count_shared_rooms = st.number_input(
            "Shared Rooms",
            key="number_calculated_host_listings_count_shared_rooms",
            step=1
        )


    # Bathroom Information
    with st.container(border=True, key="bathroom-information"):

        st.subheader("Bathroom Information")

        st.markdown(
            "<hr style='margin: 0 0 10px 0;'>",
            unsafe_allow_html=True
        )

        private_bath = st.number_input(
            "Private Bathrooms",
            key="number_private_bath",
            step=0.1
        )

        shared_bath = st.number_input(
            "Shared Bathrooms",
            key="number_shared_bath",
            step=0.1
        )

        bath = st.number_input(
            "Bathrooms",
            key="number_bath",
            step=0.1
        )

        Private_half_bath = st.number_input(
            "Private Half Bathrooms",
            key="number_Private_half_bath",
            step=0.1
        )

        Half_bath = st.number_input(
            "Half Bathrooms",
            key="number_Half_bath",
            step=0.1
        )

        Shared_half_bath = st.number_input(
            "Shared Half Bathrooms",
            key="number_Shared_half_bath",
            step=0.1
        )


    # Historical Reviews
    with st.container(border=True, key="historical-reviews"):

        st.subheader("Historical Reviews")

        st.markdown(
            "<hr style='margin: 0 0 10px 0;'>",
            unsafe_allow_html=True
        )

        hist_review_count = st.number_input(
            "Historical Review Count",
            key="number_hist_review_count",
            step=0.1
        )

        hist_reviews_ltm = st.number_input(
            "Historical Reviews (Last 12 Months)",
            key="number_hist_reviews_ltm",
            step=0.1
        )

        hist_reviews_l30d = st.number_input(
            "Historical Reviews (Last 30 Days)",
            key="number_hist_reviews_l30d",
            step=0.1
        )

        hist_reviews_ly = st.number_input(
            "Historical Reviews (Last Year)",
            key="number_hist_reviews_ly",
            step=0.1
        )

        hist_reviews_per_month = st.number_input(
            "Historical Reviews Per Month",
            key="number_hist_reviews_per_month",
            step=0.1
        )

    # Prediction
    predict_button = st.button("Predict Review Activity", use_container_width=True)

    if predict_button:

        prediction_values = {}

        # Numeric Features
        all_numeric_fields = (
            host_numeric_fields
            + location_numeric_fields
            + property_numeric_fields
            + pricing_fields
            + booking_fields
            + availability_fields
            + host_listing_count_fields
            + bathroom_fields
            + historical_review_fields
        )

        for column in all_numeric_fields:

            prediction_values[column] = (
                st.session_state[f"number_{column}"]
            )

        # Boolean Features
        for column in host_boolean_fields.values():

            prediction_values[column] = (
                st.session_state[f"boolean_{column}"] == "True"
            )

        # Categorical Features
        category_groups = {
            "neighbourhood_cleansed": neighbourhood_options,
            "property_type": property_type_options,
            "room_type": room_type_options
        }

        for prefix, options in category_groups.items():

            selected_category = st.session_state[
                f"category_{prefix}"
            ]

            for option in options:

                column = f"{prefix}_{option}"

                prediction_values[column] = (
                    selected_category == option
                )

        # Create Prediction Input
        prediction_input = pd.DataFrame(
            [prediction_values]
        )

        # Predict
        label, confidence, predicted_review_count, suggested_price = predict_one(
            prediction_input
        )

        col1, col2 = st.columns(2)

        col1.write("Prediction:")
        col1.write("Confidence:")
        col1.write("Predicted Review Count:")
        if label != "Regular":
            col1.write("Suggested Price")

        col2.markdown(f"**<span style='color: #184332'>{label}</span>**", unsafe_allow_html=True)
        col2.markdown(f"**<span style='color: #184332'>{confidence:.2f}</span>**", unsafe_allow_html=True)
        col2.markdown(f"**<span style='color: #184332'>{predicted_review_count:.2f}</span>**", unsafe_allow_html=True)
        if label != "Regular":
            col2.markdown(f"**<span style='color: #184332'>{suggested_price:.2f}</span>**", unsafe_allow_html=True)