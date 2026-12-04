import streamlit as st





st.set_page_config(page_title="ABN Oracle", page_icon="assets/ABNOracleLogo.png", layout="wide")

if "host_id" not in st.session_state:
    login = st.Page("views/login.py", title="Login")
    pg = st.navigation([login])
else:
    dashboard = st.Page(
        "views/dashboard.py",
        title="Dashboard",
        icon=":material/dashboard:",
        default=True,
    )

    predict = st.Page(
        "views/predict.py",
        title="Predict",
        icon=":material/model_training:",
    )

    pg = st.navigation([dashboard, predict])

    logoutTxt = "Sign out"
    if st.session_state["host_id"] == "000000":
        logoutTxt = "Sign in"
    if st.sidebar.button(logoutTxt):
        del st.session_state["host_id"]
        st.rerun()

pg.run()