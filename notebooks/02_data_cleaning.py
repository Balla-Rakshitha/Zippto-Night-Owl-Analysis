
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "data" / "cleaned"

OUTPUT_DIR.mkdir(exist_ok=True)

# Load raw orders
df = pd.read_csv(DATA_DIR / "orders.csv")

print("RAW DATA:", len(df))

# 1. Count duplicate order IDs
duplicate_rows = df.duplicated(subset="order_id", keep="first").sum()
print("Duplicate order rows to remove:", duplicate_rows)

# 2. Remove duplicate order IDs
df = df.drop_duplicates(subset="order_id", keep="first").copy()

# 3. Standardize city names
city_mapping = {
    "Bengaluru": "Bengaluru",
    "bengaluru": "Bengaluru",
    "Bangalore": "Bengaluru",
    "BLR": "Bengaluru",
    "Mumbai": "Mumbai",
    "mumbai": "Mumbai",
    "Bombay": "Mumbai",
    "Gurugram": "Gurugram",
    "gurugram": "Gurugram",
    "Gurgaon": "Gurugram",
    "Hyderabad": "Hyderabad",
    "hyderabad": "Hyderabad",
    "Hyd": "Hyderabad"
}

# Remove leading/trailing spaces before mapping
df["city"] = df["city"].str.strip()

# Standardize city names
df["city"] = df["city"].map(city_mapping)

# 4. Convert timestamps correctly
# Timestamps ending in Z are UTC.
# Other timestamps are already IST.

utc_mask = df["created_at"].str.endswith("Z", na=False)

df["created_at_ist"] = pd.NaT

df.loc[utc_mask, "created_at_ist"] = (
    pd.to_datetime(df.loc[utc_mask, "created_at"], utc=True)
    .dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

df.loc[~utc_mask, "created_at_ist"] = pd.to_datetime(
    df.loc[~utc_mask, "created_at"],
    errors="coerce"
)

# 5. Count UTC timestamps in raw data
print("Raw UTC timestamp rows:",
      pd.read_csv(DATA_DIR / "orders.csv")["created_at"]
      .str.endswith("Z", na=False).sum())

print("UTC rows remaining after deduplication:", utc_mask.sum())

# 6. Exclude test orders
df = df[df["is_test"] == False].copy()

# 7. Create night/day classification
df["hour"] = df["created_at_ist"].dt.hour

df["time_period"] = df["hour"].apply(
    lambda hour: "Night" if 0 <= hour < 4 else "Day"
)

# 8. Create launch flag
launch_date = pd.Timestamp("2026-09-28 00:00:00")

df["since_launch"] = df["created_at_ist"] >= launch_date

# 9. Separate delivered orders and refund records
delivered = df[df["status"] == "DELIVERED"].copy()
refunds = df[df["status"] == "REFUNDED"].copy()

# 10. Save cleaned datasets
df.to_csv(OUTPUT_DIR / "cleaned_orders_all.csv", index=False)
delivered.to_csv(OUTPUT_DIR / "cleaned_delivered_orders.csv", index=False)
refunds.to_csv(OUTPUT_DIR / "cleaned_refunds.csv", index=False)

# 11. Final summary
print("\n===== CLEANING SUMMARY =====")
print("Rows after duplicate removal:", len(df))
print("Test orders remaining:", df["is_test"].sum())
print("Delivered orders:", len(delivered))
print("Refund records:", len(refunds))
print("Night orders:", (df["time_period"] == "Night").sum())
print("Day orders:", (df["time_period"] == "Day").sum())
print("Invalid timestamps:", df["created_at_ist"].isna().sum())
print("Unmapped cities:", df["city"].isna().sum())

print("\nCleaned files saved successfully!")
