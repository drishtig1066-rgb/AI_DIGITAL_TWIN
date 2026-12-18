
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor


def predict_occupancy(df, target_hour=14):
    """
    Demo occupancy prediction model.
    Training records are simulated, not actual historical campus data.
    """

    np.random.seed(42)

    training_data = []

    # Create illustrative training records
    for _, area in df.iterrows():
        capacity = int(area["capacity"])
        current = int(area["current_occupancy"])

        base_ratio = current / capacity if capacity else 0

        for day in range(30):
            for hour in range(8, 21):
                time_factor = 0.45 + 0.55 * np.sin(
                    np.pi * (hour - 8) / 13
                )

                ratio = base_ratio * time_factor
                ratio += np.random.normal(0, 0.04)

                people = max(
                    0,
                    min(capacity, int(capacity * ratio))
                )

                training_data.append([
                    capacity,
                    current,
                    hour,
                    day % 7,
                    people
                ])

    history = pd.DataFrame(
        training_data,
        columns=[
            "capacity",
            "current_occupancy",
            "hour",
            "day",
            "people"
        ]
    )

    X = history[
        ["capacity", "current_occupancy", "hour", "day"]
    ]
    y = history["people"]

    # Train machine learning model
    model = RandomForestRegressor(
        n_estimators=100,
        random_state=42
    )

    model.fit(X, y)

    # Predict occupancy for each campus area
    result = df.copy()

    predictions = []

    for _, area in result.iterrows():
        features = pd.DataFrame([{
            "capacity": area["capacity"],
            "current_occupancy": area["current_occupancy"],
            "hour": target_hour,
            "day": 1
        }])

        prediction = model.predict(features)[0]

        prediction = max(
            0,
            min(int(area["capacity"]), round(prediction))
        )

        predictions.append(prediction)

    result["predicted_occupancy"] = predictions

    return result
