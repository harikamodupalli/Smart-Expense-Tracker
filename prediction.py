import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from analytics import monthly_expense_data


def prepare_monthly_series(transactions_df):
    monthly = monthly_expense_data(transactions_df)
    if monthly.empty:
        return monthly

    # Add missing calendar months with zero expenses.
    monthly["Month"] = pd.PeriodIndex(monthly["Month"], freq="M")
    full_months = pd.period_range(
        start=monthly["Month"].min(),
        end=monthly["Month"].max(),
        freq="M"
    )
    monthly = (
        monthly.set_index("Month")
        .reindex(full_months, fill_value=0)
        .rename_axis("Month")
        .reset_index()
    )
    monthly["Month"] = monthly["Month"].astype(str)
    return monthly


def predict_next_month(transactions_df):
    monthly = prepare_monthly_series(transactions_df)

    if len(monthly) < 3:
        return {
            "available": False,
            "message": "At least 3 months of expense history are needed for a basic prediction.",
            "prediction": None,
            "moving_average": None,
            "history": monthly
        }

    y = monthly["Expenses"].astype(float).to_numpy()
    x = np.arange(len(y)).reshape(-1, 1)

    model = LinearRegression()
    model.fit(x, y)
    linear_prediction = float(model.predict([[len(y)]])[0])
    linear_prediction = max(0.0, linear_prediction)

    moving_average = float(np.mean(y[-3:]))

    return {
        "available": True,
        "message": "Prediction generated from your monthly expense history.",
        "prediction": linear_prediction,
        "moving_average": moving_average,
        "history": monthly,
        "model": model
    }


def evaluate_with_mae(transactions_df):
    monthly = prepare_monthly_series(transactions_df)
    if len(monthly) < 4:
        return None

    y = monthly["Expenses"].astype(float).to_numpy()
    errors = []

    # Walk-forward evaluation: train on earlier months, test on the next month.
    for test_index in range(3, len(y)):
        x_train = np.arange(test_index).reshape(-1, 1)
        y_train = y[:test_index]
        model = LinearRegression()
        model.fit(x_train, y_train)
        predicted = max(0.0, float(model.predict([[test_index]])[0]))
        errors.append(abs(y[test_index] - predicted))

    return float(np.mean(errors)) if errors else None
