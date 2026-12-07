
import pandas as pd

from sklearn.ensemble import IsolationForest


def detect_anomalies(
    df: pd.DataFrame,
    id_column: str,
    contamination: float = 0.01,
) -> pd.DataFrame:

    if id_column not in df.columns:
        raise ValueError(
            f"ID column '{id_column}' not found."
        )

    if len(df) < 10:
        raise ValueError(
            "At least 10 rows are required for anomaly detection."
        )

    if not 0 < contamination <= 0.5:
        raise ValueError(
            "Contamination must be between 0 and 0.5."
        )

    # Exclude identifier columns from ML features
    excluded_columns = {
        id_column,
        "customer_id",
        "product_id",
    }

    # Select numeric features
    numeric_columns = [
        column
        for column in df.select_dtypes(include="number").columns
        if column not in excluded_columns
    ]

    features = df[numeric_columns].copy()

    # Feature engineering for order datasets
    if {"quantity", "unit_price", "total_amount"}.issubset(df.columns):

        features["expected_total"] = (
            df["quantity"] * df["unit_price"]
        )

        features["total_difference"] = (
            df["total_amount"] - features["expected_total"]
        )

        features["absolute_total_difference"] = (
            features["total_difference"].abs()
        )

    if features.empty:
        raise ValueError(
            "No numeric features available for anomaly detection."
        )

    # Replace infinite values with NaN
    features = features.replace(
        [float("inf"), float("-inf")],
        float("nan"),
    )

    # Remove columns without useful information
    features = features.dropna(axis=1, how="all")

    features = features.loc[
        :,
        features.nunique(dropna=True) > 1
    ]

    if features.empty:
        raise ValueError(
            "No usable numeric features found."
        )

    # Fill missing values with column medians
    features = features.fillna(
        features.median()
    )

    # Initialize model
    model = IsolationForest(
        n_estimators=100,
        contamination=contamination,
        random_state=42,
    )

    # Train model and predict anomalies
    predictions = model.fit_predict(features)

    # Lower decision_function values mean more unusual
    anomaly_scores = -model.decision_function(features)

    results = df[[id_column]].copy()

    results["anomaly_score"] = anomaly_scores
    results["is_anomaly"] = predictions == -1

    # Include original numeric features
    for column in features.columns:
        if column in df.columns:
            results[column] = df[column]

    # Include engineered features for analysis
    for column in [
        "expected_total",
        "total_difference",
        "absolute_total_difference",
    ]:
        if column in features.columns:
            results[column] = features[column]

    results = results.sort_values(
        by="anomaly_score",
        ascending=False,
    )

    return results
