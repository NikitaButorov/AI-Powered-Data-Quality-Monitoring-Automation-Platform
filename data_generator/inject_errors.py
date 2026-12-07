import random

import numpy as np
import pandas as pd
import json
from data_generator.config import (
    DATA_DIR,
    CORRUPTED_DATA_DIR,
    RANDOM_SEED,
)

random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

def inject_missing_values(
    df: pd.DataFrame,
    column: str,
    id_column: str,
    rate: float,
) -> tuple[pd.DataFrame, dict]:

    df = df.copy()

    number_of_errors = int(len(df) * rate)

    indexes = np.random.choice(
        df.index,
        size=number_of_errors,
        replace=False,
    )

    row_ids = df.loc[indexes, id_column].tolist()

    df.loc[indexes, column] = np.nan

    metadata = {
        "error_type": "missing_values",
        "column": column,
        "row_ids": row_ids,
        "requested_rate": rate,
        "affected_rows": len(row_ids),
    }

    return df, metadata

def inject_invalid_emails(
    df: pd.DataFrame,
    id_column: str,
    rate: float,
) -> tuple[pd.DataFrame, dict]:

    df = df.copy()

    invalid_emails = [
        "invalid-email",
        "user@@gmail.com",
        "missing-domain@",
        "@missing-user.com",
        "not-an-email",
        "john.gmail.com",
    ]

    number_of_errors = int(len(df) * rate)

    indexes = np.random.choice(
        df.index,
        size=number_of_errors,
        replace=False,
    )

    row_ids = df.loc[indexes, id_column].tolist()

    for index in indexes:
        df.loc[index, "email"] = random.choice(
            invalid_emails
        )

    metadata = {
        "error_type": "invalid_email",
        "column": "email",
        "row_ids": row_ids,
        "requested_rate": rate,
        "affected_rows": len(row_ids),
    }

    return df, metadata

def inject_duplicates(
    df: pd.DataFrame,
    id_column: str,
    rate: float,
) -> tuple[pd.DataFrame, dict]:

    df = df.copy()

    number_of_duplicates = int(len(df) * rate)

    duplicate_rows = df.sample(
        n=number_of_duplicates,
        random_state=RANDOM_SEED,
    )

    duplicated_ids = duplicate_rows[id_column].tolist()

    df = pd.concat(
        [df, duplicate_rows],
        ignore_index=True,
    )

    metadata = {
        "error_type": "duplicate_rows",
        "column": None,
        "row_ids": duplicated_ids,
        "requested_rate": rate,
        "affected_rows": len(duplicated_ids),
    }

    return df, metadata

def inject_negative_quantities(
    df: pd.DataFrame,
    id_column: str,
    rate: float,
) -> tuple[pd.DataFrame, dict]:

    df = df.copy()

    number_of_errors = int(len(df) * rate)

    indexes = np.random.choice(
        df.index,
        size=number_of_errors,
        replace=False,
    )

    row_ids = df.loc[indexes, id_column].tolist()

    df.loc[indexes, "quantity"] *= -1

    metadata = {
        "error_type": "negative_quantity",
        "column": "quantity",
        "row_ids": row_ids,
        "requested_rate": rate,
        "affected_rows": len(row_ids),
    }

    return df, metadata

def inject_incorrect_totals(
    df: pd.DataFrame,
    id_column: str,
    rate: float,
) -> tuple[pd.DataFrame, dict]:

    df = df.copy()

    number_of_errors = int(len(df) * rate)

    indexes = np.random.choice(
        df.index,
        size=number_of_errors,
        replace=False,
    )

    row_ids = df.loc[indexes, id_column].tolist()

    for index in indexes:

        correct_total = (
            df.loc[index, "quantity"]
            * df.loc[index, "unit_price"]
        )

        df.loc[index, "total_amount"] = round(
            correct_total * random.uniform(0.1, 0.9),
            2,
        )

    metadata = {
        "error_type": "incorrect_order_total",
        "column": "total_amount",
        "row_ids": row_ids,
        "requested_rate": rate,
        "affected_rows": len(row_ids),
    }

    return df, metadata

def inject_revenue_outliers(
    df: pd.DataFrame,
    id_column: str,
    rate: float,
) -> tuple[pd.DataFrame, dict]:

    df = df.copy()

    number_of_errors = int(len(df) * rate)

    indexes = np.random.choice(
        df.index,
        size=number_of_errors,
        replace=False,
    )

    row_ids = df.loc[indexes, id_column].tolist()

    for index in indexes:

        df.loc[index, "total_amount"] *= random.randint(
            50,
            200,
        )

    metadata = {
        "error_type": "revenue_outlier",
        "column": "total_amount",
        "row_ids": row_ids,
        "requested_rate": rate,
        "affected_rows": len(row_ids),
    }

    return df, metadata

def inject_future_dates(
    df: pd.DataFrame,
    id_column: str,
    rate: float,
) -> tuple[pd.DataFrame, dict]:

    df = df.copy()

    number_of_errors = int(len(df) * rate)

    indexes = np.random.choice(
        df.index,
        size=number_of_errors,
        replace=False,
    )

    row_ids = df.loc[indexes, id_column].tolist()

    future_date = (
        pd.Timestamp.today()
        + pd.Timedelta(days=365)
    ).strftime("%Y-%m-%d")

    df.loc[indexes, "order_date"] = future_date

    metadata = {
        "error_type": "future_date",
        "column": "order_date",
        "row_ids": row_ids,
        "requested_rate": rate,
        "affected_rows": len(row_ids),
    }

    return df, metadata

def inject_invalid_countries(
    df: pd.DataFrame,
    id_column: str,
    rate: float,
) -> tuple[pd.DataFrame, dict]:

    df = df.copy()

    invalid_countries = [
        "Atlantis",
        "Moon",
        "12345",
        "UnknownCountry",
    ]

    number_of_errors = int(len(df) * rate)

    indexes = np.random.choice(
        df.index,
        size=number_of_errors,
        replace=False,
    )

    row_ids = df.loc[indexes, id_column].tolist()

    for index in indexes:
        df.loc[index, "country"] = random.choice(
            invalid_countries
        )

    metadata = {
        "error_type": "invalid_country",
        "column": "country",
        "row_ids": row_ids,
        "requested_rate": rate,
        "affected_rows": len(row_ids),
    }

    return df, metadata

def main():

    CORRUPTED_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    customers = pd.read_csv(
        DATA_DIR / "customers.csv"
    )

    products = pd.read_csv(
        DATA_DIR / "products.csv"
    )

    suppliers = pd.read_csv(
        DATA_DIR / "suppliers.csv"
    )

    orders = pd.read_csv(
        DATA_DIR / "orders.csv"
    )

    manifest = {
        "customers": [],
        "products": [],
        "suppliers": [],
        "orders": [],
    }
    customers, error = inject_missing_values(
        customers,
        column="email",
        id_column="customer_id",
        rate=0.02,
    )
    manifest["customers"].append(error)


    customers, error = inject_invalid_emails(
        customers,
        id_column="customer_id",
        rate=0.01,
    )
    manifest["customers"].append(error)


    customers, error = inject_duplicates(
        customers,
        id_column="customer_id",
        rate=0.01,
    )
    manifest["customers"].append(error)


    customers, error = inject_invalid_countries(
        customers,
        id_column="customer_id",
        rate=0.005,
    )
    manifest["customers"].append(error)
    orders, error = inject_negative_quantities(
        orders,
        id_column="order_id",
        rate=0.005,
    )
    manifest["orders"].append(error)


    orders, error = inject_incorrect_totals(
        orders,
        id_column="order_id",
        rate=0.01,
    )
    manifest["orders"].append(error)


    orders, error = inject_revenue_outliers(
        orders,
        id_column="order_id",
        rate=0.001,
    )
    manifest["orders"].append(error)


    orders, error = inject_future_dates(
        orders,
        id_column="order_id",
        rate=0.002,
    )
    manifest["orders"].append(error)
    customers.to_csv(
        CORRUPTED_DATA_DIR / "customers_corrupted.csv",
        index=False,
    )

    products.to_csv(
        CORRUPTED_DATA_DIR / "products_corrupted.csv",
        index=False,
    )

    suppliers.to_csv(
        CORRUPTED_DATA_DIR / "suppliers_corrupted.csv",
        index=False,
    )

    orders.to_csv(
        CORRUPTED_DATA_DIR / "orders_corrupted.csv",
        index=False,
    )
    manifest_path = (
        CORRUPTED_DATA_DIR / "error_manifest.json"
    )

    with open(
        manifest_path,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            manifest,
            file,
            indent=4,
        )
    print(
        f"Error manifest saved to: {manifest_path}"
    )

if __name__ == "__main__":
    main()
