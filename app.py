import streamlit as st

st.set_page_config(page_title="AI adoption: France vs the world", layout="wide")

navigation = st.navigation(
    [
        st.Page("dashboard.py", title="Dashboard", default=True),
        st.Page("pages/1_Organization.py", title="1 · Organization"),
        st.Page("pages/2_Training.py", title="2 · Training"),
        st.Page("pages/3_Delegation.py", title="3 · Delegation"),
        st.Page("pages/4_Barriers.py", title="4 · Barriers"),
        st.Page("pages/5_Attitude_and_Trust.py", title="5 · Attitude and trust"),
    ]
)
navigation.run()
