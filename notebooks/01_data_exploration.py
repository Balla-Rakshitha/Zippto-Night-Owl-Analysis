
import pandas as pd
import json
from pathlib import Path

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"

print("=" * 60)
print("       ZIPPTO NIGHT OWL - DATA EXPLORATION")
print("=" * 60)

# Load datasets
orders = pd.read_csv(DATA_DIR / "orders.csv")
customers = pd.read_csv(DATA_DIR / "customers.csv")
stores = pd.read_csv(DATA_DIR / "stores.csv")
riders = pd.read_csv(DATA_DIR / "riders.csv")
experiment = pd.read_csv(DATA_DIR / "experiment_assignment.csv")

# Load cost information
with open(DATA_DIR / "cost_sheet.json", "r") as file:
    costs = json.load(file)

datasets = {
    "Orders": orders,
    "Customers": customers,
    "Stores": stores,
    "Riders": riders,
    "Experiment Assignment": experiment
}

# 1. Dataset dimensions
print("\n1. DATASET DIMENSIONS")

for name, df in datasets.items():
    print(f"{name}: {df.shape[0]:,} rows, {df.shape[1]} columns")

# 2. Orders column information
print("\n2. ORDERS COLUMN INFORMATION")
print(orders.dtypes)

# 3. Missing values
print("\n3. MISSING VALUES IN ORDERS")
print(orders.isnull().sum())

# 4. Duplicate checks
print("\n4. DUPLICATE CHECKS")
print("Exact duplicate rows:", orders.duplicated().sum())
print("Duplicate order IDs:", orders["order_id"].duplicated().sum())

# 5. Order status distribution
print("\n5. ORDER STATUS DISTRIBUTION")
print(orders["status"].value_counts(dropna=False))

# 6. City distribution
print("\n6. CITY DISTRIBUTION")
print(orders["city"].value_counts(dropna=False))

# 7. Timestamp source distribution
print("\n7. TIMESTAMP SOURCE SYSTEM")
print(orders["source_system"].value_counts(dropna=False))

# 8. Timestamp examples
print("\n8. TIMESTAMP EXAMPLES")
print(orders[["created_at", "source_system"]].head(10).to_string(index=False))

# 9. Test orders
print("\n9. TEST ORDER DISTRIBUTION")
print(orders["is_test"].value_counts(dropna=False))

# 10. Cost information
print("\n10. COST SHEET")
print(json.dumps(costs, indent=4))

# 11. Other dataset samples
for name, df in datasets.items():
    if name != "Orders":
        print(f"\n{name.upper()} - FIRST 5 ROWS")
        print(df.head().to_string(index=False))

print("\n" + "=" * 60)
print("DATA EXPLORATION COMPLETED")
print("=" * 60)
