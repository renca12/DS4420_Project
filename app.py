import streamlit as st

st.title('DS4420 Forecasting Energy Demand')
st.write('Heyyyyyy!')

tab1, tab2 = st.tabs(["Landing Page", "Visualizations"])

with tab1: 
    st.write("Forecasting energy demand is a significant challenge in energy research, as accurate predictions" \
    " will enable more effective planning of energy allocation and help homeowners better predict their utilit" \
    "y pricing. The type of energy forecasting demand that we aim to study is also known as STLF, or short-term " \
    "load forecasting. This project aims to combine Time Series forecasting and Bayesian modeling to predict " \
    "energy consumption in the Northeastern region, such as Massachusetts. The goal is not only to forecast the " \
    "demand accurately, but also to estimate the uncertainty in those predictions. We reviewed previous literature " \
    "to examine how other studies have addressed this issue using various machine learning methods.")

with tab2:
    st.write("this is where the interactive visualization will be stored...")

# app name: https://ds4420-project.streamlit.app/
