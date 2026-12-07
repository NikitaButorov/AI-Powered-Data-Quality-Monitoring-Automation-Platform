import random
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

from data_generator.config import (
    DATA_DIR,
    NUM_CUSTOMERS,
    NUM_PRODUCTS,
    NUM_SUPPLIERS,
    NUM_ORDERS,
    RANDOM_SEED,
)

random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

fake = Faker()
fake.seed_instance(RANDOM_SEED)

def generate_suppliers() -> pd.DataFrame:
    countries = [
        "Estonia",
        "Finland",
        "Latvia",
        "Lithuania",
        "Germany",
        "Sweden",
        "Poland",
    ]

    suppliers = []

    for supplier_id in range(1, NUM_SUPPLIERS + 1):
        suppliers.append({
            "supplier_id": supplier_id,
            "supplier_name": fake.company(),
            "country": random.choice(countries),
            "lead_time_days": random.randint(1, 14),
        })

    return pd.DataFrame(suppliers)

def generate_products() -> pd.DataFrame:
    categories = [
        "Electronics",
        "Home",
        "Clothing",
        "Sports",
        "Beauty",
        "Books",
        "Toys",
    ]

    products = []

    for product_id in range(1, NUM_PRODUCTS + 1):
        products.append({
            "product_id": product_id,
            "product_name": fake.catch_phrase(),
            "category": random.choice(categories),
            "price": round(random.uniform(5, 500), 2),
            "supplier_id": random.randint(1, NUM_SUPPLIERS),
        })

    return pd.DataFrame(products)

def generate_customers() -> pd.DataFrame:
    countries = [
        "Estonia",
        "Finland",
        "Latvia",
        "Lithuania",
        "Germany",
        "Sweden",
        "Poland",
    ]

    customers = []

    for customer_id in range(1, NUM_CUSTOMERS + 1):
        first_name = fake.first_name()
        last_name = fake.last_name()

        customers.append({
            "customer_id": customer_id,
            "first_name": first_name,
            "last_name": last_name,
            "email": fake.email(),
            "country": random.choice(countries),
            "registration_date": fake.date_between(
                start_date="-3y",
                end_date="today"
            ),
        })

    return pd.DataFrame(customers)

def generate_orders(
    customers: pd.DataFrame,
    products: pd.DataFrame,
) -> pd.DataFrame:

    orders = []

    for order_id in range(1, NUM_ORDERS + 1):

        customer_id = random.randint(
            1,
            len(customers)
        )

        product_id = random.randint(
            1,
            len(products)
        )

        product = products.loc[
            products["product_id"] == product_id
        ].iloc[0]

        quantity = random.randint(1, 5)

        unit_price = product["price"]

        total_amount = round(
            quantity * unit_price,
            2
        )

        orders.append({
            "order_id": order_id,
            "customer_id": customer_id,
            "product_id": product_id,
            "order_date": fake.date_between(
                start_date="-1y",
                end_date="today"
            ),
            "quantity": quantity,
            "unit_price": unit_price,
            "total_amount": total_amount,
            "status": random.choice([
                "completed",
                "pending",
                "cancelled",
                "refunded",
            ]),
        })

    return pd.DataFrame(orders)

def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    print("Generating suppliers...")
    suppliers = generate_suppliers()

    print("Generating products...")
    products = generate_products()

    print("Generating customers...")
    customers = generate_customers()

    print("Generating orders...")
    orders = generate_orders(
        customers,
        products,
    )

    suppliers.to_csv(
        DATA_DIR / "suppliers.csv",
        index=False,
    )

    products.to_csv(
        DATA_DIR / "products.csv",
        index=False,
    )

    customers.to_csv(
        DATA_DIR / "customers.csv",
        index=False,
    )

    orders.to_csv(
        DATA_DIR / "orders.csv",
        index=False,
    )

    print("Dataset generation completed.")

if __name__ == "__main__":
    main()