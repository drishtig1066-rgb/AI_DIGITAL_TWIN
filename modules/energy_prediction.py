import pandas as pd
from sklearn.ensemble import RandomForestRegressor
import numpy as np

def predict_energy(energy_df):

    X = np.arange(len(energy_df)).reshape(-1, 1)

    y = energy_df["electricity_kwh"].values

    model = RandomForestRegressor(
        n_estimators=100,
        random_state=42
    )

    model.fit(X, y)

    future_X = np.arange(
        len(energy_df),
        len(energy_df) + 1
    ).reshape(-1, 1)

    prediction = model.predict(future_X)

    return prediction[0]