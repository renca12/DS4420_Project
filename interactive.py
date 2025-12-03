import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


#### SAME AS CODE IN TIMESERIES.IPYNB EXCEPT ADJUSTMENTS MADE FOR INTERACTIVE FEATURES + STREAMLIT

def forecast_next(consumption_history, weather_next, dow_next, beta_series,
                  weather_var="TAVG", trend_next=None):
    x = {}
    x['intercept'] = 1.0

    for i in range(len(consumption_history)):
        x[f'lag{i+1}'] = consumption_history[i]

    x[weather_var] = weather_next
    x[f"{weather_var}_sq"] = weather_next ** 2

    if trend_next is not None:
        x['trend'] = trend_next

    for i in range(7):
        key = f"dow_{i}"
        x[key] = 1.0 if dow_next == i else 0.0

    x_vec = np.array([x[col] for col in beta_series.index])
    return float(np.dot(x_vec, beta_series.values))

# my beautiful acf plot
def manual_acf(series, max_lag):
    series = np.array(series)
    n = len(series)
    mean = np.mean(series)
    var = np.var(series)
    
    acf_vals = []
    for lag in range(max_lag + 1):
        if lag == 0:
            acf_vals.append(1.0)  # autocorr at 0 always 1
        else:
            cov = np.sum((series[:-lag] - mean) * (series[lag:] - mean)) / n
            acf_vals.append(cov / var)
    return np.array(acf_vals)


# --------------------

energy = pd.read_csv("data/energy_neu.csv")
weather = pd.read_csv("data/avg_ne_weather.csv")

# renaming for consistency
energy = energy.rename(columns={
    'period': 'DATE',
    'Value': 'consumption',
    'Date': 'DATE'
})

# converting DATE to datetime
energy['DATE'] = pd.to_datetime(energy['DATE'], format='%Y-%m-%d')
weather['DATE'] = pd.to_datetime(weather['DATE'], format='%Y-%m-%d')

# cleaning the weather data
weather = weather[weather.isna().sum(axis=1) <= 4]
weather = weather.ffill().bfill()
weather.drop(columns=['SNWD'], errors='ignore', inplace=True)

# adding avg temp column
weather['TAVG'] = (weather['TMIN'] + weather['TMAX']) / 2

# merge
combined = pd.merge(weather, energy, on='DATE', how='inner')
combined = combined.sort_values('DATE')
combined['trend'] = np.arange(len(combined))

# -----------------

def run_forecast_pipeline(combined, numlags=60, weather_var="TAVG"):
    df = combined.copy()


    for i in range(1, numlags+1):
        df[f'lag{i}'] = df['consumption'].shift(i)

    df['day_of_week'] = df['DATE'].dt.weekday
    df = df.dropna()

    lag_cols = [f'lag{i}' for i in range(1, numlags+1)]

    # splitting the. data here
    split_idx = int(0.8 * len(df))
    train = df.iloc[:split_idx].copy()
    test  = df.iloc[split_idx:].copy()

    # DOW encoding
    dow_train = pd.get_dummies(train['day_of_week'], prefix='dow')

    X_train = pd.concat([
        pd.Series(1, index=train.index, name='intercept'),
        train[lag_cols],
        train[[weather_var]],
        (train[weather_var]**2).rename(f"{weather_var}_sq"),
        dow_train,
        train[['trend']]
    ], axis=1).astype(float)

    y_train = train['consumption'].astype(float)

    XtX = X_train.T @ X_train
    XtY = X_train.T @ y_train
    beta = np.linalg.solve(XtX, XtY)
    beta_series = pd.Series(beta, index=X_train.columns)

    # -- forecasting loop here
    lag_buffer = df['consumption'].iloc[-numlags:].tolist()
    last_trend = df['trend'].iloc[-1]

    preds = []

    for i, row in test.iterrows():
        pred = forecast_next(
            consumption_history=lag_buffer[::-1],
            weather_next=row[weather_var],
            dow_next=row['day_of_week'],
            beta_series=beta_series,
            weather_var=weather_var,
            trend_next=last_trend + 1
        )

        preds.append(pred)
        lag_buffer.pop(0)
        lag_buffer.append(pred)
        last_trend += 1

    preds_series = pd.Series(preds, index=test.index)
    return preds_series, test, beta_series
