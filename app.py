import streamlit as st
from interactive import run_forecast_pipeline
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

st.title('DS4420 Forecasting Energy Demand')

@st.cache_data
def load_data():
    energy = pd.read_csv("data/energy_neu.csv")
    weather = pd.read_csv("data/avg_ne_weather.csv")
    energy = energy.rename(columns={'period':'DATE', 'Value':'consumption', 'Date':'DATE'})
    energy['DATE'] = pd.to_datetime(energy['DATE'])
    weather['DATE'] = pd.to_datetime(weather['DATE'])
    weather['TAVG'] = (weather['TMIN'] + weather['TMAX']) / 2

    combined = pd.merge(weather, energy, on='DATE', how='inner')
    combined = combined.sort_values('DATE')
    combined['trend'] = np.arange(len(combined))

    return combined

combined = load_data()

homepage, timeseries, bayesian, credits = st.tabs(["Home Page", "Interactive Time Series", "Bayesian Models", "Credits"])


# ----------------- TAB 1
with homepage:
    st.write("The project aims to tackle the issues currently faced by short-term energy forecasting. " \
    "Short-term energy forecasting is crucial for enhancing grid reliability and planning, particularly"
    " in regions like the U.S. Northeast, where consumption is significantly influenced by daily weather " \
    "fluctuations. In this project, we investigate two complementary approaches for short-term energy" \
    " forecasting: a lag-based time series regression model and a Bayesian lognormal regression model. " \
    " By comparing the performance, interpretability, and predictive behavior of both methods, we aim " \
    "to highlight the strengths and limitations of traditional and probabilistic modeling approaches. " \
    "We will be extracting the data from an API: the U.S. Energy Information Administration open data " \
    "API, and a publicly available dataset: the National Centers for Environmental Information site from " \
    "the National Oceanic and Atomospheric Administration. These are public resources that will allow us" \
     "to take very current data to make our predictions. ")

    st.image("assets/eia.png")
    st.image("assets/NOAA.png")
# ----------------- TAB 2
with timeseries:
    st.header("Interactive Time Series Plots")
    st.subheader("Try adjusting these settings and see what happens! ")

    numlags = st.slider(
        "Number of Lags (recommended to sit around 51)",
        min_value=3,
        max_value=90,
        value=51,
        step=1
    )

    weather_var = st.selectbox(
        "Select Weather Variable",
        ["TAVG", "PRCP", "TMIN", "TMAX"], 
        index=0
    )

    st.write("Building a interactive model with ", numlags, "lags and ",weather_var," weather type")
    with st.spinner(f"Running model using '{weather_var}'..."):
        preds, test, beta = run_forecast_pipeline(
            combined,
            numlags=numlags,
            weather_var=weather_var
        )

    fig, ax = plt.subplots(figsize=(14,6))

    ax.plot(test['DATE'], test['consumption'], label="Actual", linewidth=2)
    ax.plot(test['DATE'], preds.values, label="Predicted", linestyle="--")

    ax.set_title(f"Forecast with {numlags} Lags — Weather: {weather_var}")
    ax.set_xlabel("Date")
    ax.set_ylabel("Consumption")
    ax.legend()
    ax.grid(True)

    st.pyplot(fig)

    actuals = test['consumption'].values
    rmse = np.sqrt(np.mean((actuals - preds.values)**2))
    mae = np.mean(np.abs(actuals - preds.values))
    mape = np.mean(np.abs((actuals - preds.values) / actuals)) * 100

    st.subheader("Model Performance")
    st.write(f"**RMSE:** {rmse:.2f}")
    st.write(f"**MAE:**  {mae:.2f}")
    st.write(f"**MAPE:** {mape:.2f} %")

# ---------------- TAB 3

with bayesian:
    pp_check, comp = st.tabs(['PP Check', 'Comparison'])
    with pp_check:
        st.image("plots/pp_check.png")
        st.text("Distribution of actual test values (black) vs posterior predictions of test values (light blue)")
    with comp:
        st.image("plots/pred_vs_actual.png")
        st.text("Posterior prediction test means with 95% Confidence Interval vs actual test values")

# ---------------- TAB 4

with credits:
    st.write("This deployment was created by Renee Cai and Brendan Ferguson for their DS4420 Final Project Fall 2025. Happy Holidays to all viewing the project! ")