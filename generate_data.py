import pandas as pd
import random
from datetime import datetime, timedelta
from pathlib import Path

# -------------------------------------------------
# SETTINGS
# -------------------------------------------------

NUM_ORDERS = 200
NUM_CUSTOMERS = 50

products = {
    "Laptop": ("Electronics", 55000, 65000),
    "Monitor": ("Electronics", 10000, 15000),
    "Headphones": ("Accessories", 2500, 5000),
    "Keyboard": ("Accessories", 1200, 2500),
    "Mouse": ("Accessories", 500, 1500)
}

cities = [
    "Hyderabad",
    "Delhi",
    "Bangalore",
    "Mumbai",
    "Chennai",
    "Pune"
]

# -------------------------------------------------
# GENERATE DATA
# -------------------------------------------------

random.seed(42)

customers = [
    f"C{i:03d}"
    for i in range(1, NUM_CUSTOMERS + 1)
]

start_date = datetime(2026, 1, 1)
end_date = datetime(2026, 8, 31)

data = []

for i in range(1, NUM_ORDERS + 1):

    order_id = f"O{i:04d}"

    customer_id = random.choice(customers)

    product = random.choice(list(products.keys()))

    category, min_price, max_price = products[product]

    price = random.randrange(
        min_price,
        max_price + 1,
        100
    )

    quantity = random.randint(1, 5)

    random_days = random.randint(
        0,
        (end_date - start_date).days
    )

    date = start_date + timedelta(days=random_days)

    city = random.choice(cities)

    data.append([
        order_id,
        date.strftime("%Y-%m-%d"),
        product,
        category,
        quantity,
        price,
        city,
        customer_id
    ])


# -------------------------------------------------
# CREATE DATAFRAME
# -------------------------------------------------

df = pd.DataFrame(
    data,
    columns=[
        "OrderID",
        "Date",
        "Product",
        "Category",
        "Quantity",
        "Price",
        "City",
        "CustomerID"
    ]
)


# -------------------------------------------------
# SAVE DATA
# -------------------------------------------------

base_dir = Path(__file__).resolve().parent

output_path = (
    base_dir
    / "data"
    / "raw"
    / "sales_data.csv"
)

output_path.parent.mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(
    output_path,
    index=False
)


# -------------------------------------------------
# DISPLAY RESULT
# -------------------------------------------------

print("====================================")
print("     SALES DATA GENERATED")
print("====================================")

print(f"Orders created   : {df['OrderID'].nunique()}")
print(f"Customers created: {df['CustomerID'].nunique()}")
print(f"Rows created     : {len(df)}")
print(f"Saved to         : {output_path}")

print("\nProducts:")
print(df["Product"].value_counts())

print("\nCities:")
print(df["City"].value_counts())

print("\nFirst 10 records:")
print(df.head(10))

print("\nData generation completed successfully!")