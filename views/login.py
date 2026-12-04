
import streamlit as st
import pandas as pd
from pathlib import Path
import pyarrow.parquet as pq

DATA_PATH = "processed_features.parquet"


def login(identifier, password):

    if identifier.isdecimal():
        filters = [
            ("host_id", "==", int(identifier)),
            ("password", "==", password)
        ]
    else:
        filters = [
            ("host_name", "==", identifier),
            ("password", "==", password)
        ]

    table = pq.read_table(
        DATA_PATH,
        filters=filters
    )

    if table.num_rows == 0:
        return None

    return str(table.column("host_id")[0].as_py())





st.markdown("""
<style>
.st-key-login-container {
    background-color: #FEFDF9 !important;
    padding: 2rem;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)


left, center, right = st.columns([1, 1, 1])

with center:
    with st.container(key="login-container"):

        # Login Page
        st.title("Host Login")

        host_name = st.text_input("Host Name")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            host_id = login(host_name, password)

            if host_id is None:
                st.error("Invalid credentials")
            else:
                st.session_state["host_id"] = host_id
                st.session_state["authenticated"] = True
                st.rerun()

        st.markdown(
            '<a href="?guest=true" target="_self">Continue without an account</a>',
            unsafe_allow_html=True
        )

        if st.query_params.get("guest") == "true":
            st.session_state["host_id"] = "000000"
            st.session_state["authenticated"] = True
            st.query_params.clear()
            st.rerun()