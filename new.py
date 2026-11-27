import streamlit as st

if "page" not in st.session_state:
    st.session_state.page = "menu"

if st.session_state.page == "menu":
    if st.button("Go to Predict"):
        st.session_state.page = "predict"
    st.write("Menu page")
elif st.session_state.page == "predict":
    with st.form("predict_form"):
        x = st.text_input("Type anything")
        submitted = st.form_submit_button("Predict")
    if submitted:
        st.write("Prediction result for:", x)
    if st.button("Back"):
        st.session_state.page = "menu"