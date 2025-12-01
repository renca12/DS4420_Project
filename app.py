import streamlit as st

st.title('DS4420 Project App Deployment Test')
st.write('Heyyyyyy!')

tab1, tab2, tab3 = st.tabs(["Landing Page", "Visualizations"])

with tab1: 
    st.write("Forecasting energy demand is a significant challenge in energy research, as accurate predictions" \
    " will enable more effective planning of energy allocation and help homeowners better predict their utilit" \
    "y pricing. The type of energy forecasting demand that we aim to study is also known as STLF, or short-term " \
    "load forecasting. This project aims to combine Time Series forecasting and Bayesian modeling to predict " \
    "energy consumption in the Northeastern region, such as Massachusetts. The goal is not only to forecast the " \
    "demand accurately, but also to estimate the uncertainty in those predictions. We reviewed previous literature " \
    "to examine how other studies have addressed this issue using various machine learning methods.")
    name = st.text_input('What\'s your name?')
    if name:
        st.write(f'whaddup, {name}!')

    age = st.slider('How old are you:', 0, 100, 25)
    if age < 18:
        st.write(f'ur small.')
    if age >= 18 and age <= 30:
        st.write(f"wowwwww")
    if age > 30:
        st.write(f"you're maybe slightly older than I expected...")

# app name: https://ds4420-project.streamlit.app/
