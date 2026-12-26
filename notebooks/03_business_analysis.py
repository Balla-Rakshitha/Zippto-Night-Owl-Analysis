
import pandas as pd
import json

# ==========================================
# 1. LOAD DATA
# ==========================================

orders = pd.read_csv("data/cleaned/cleaned_delivered_orders.csv")
refunds = pd.read_csv("data/cleaned/cleaned_refunds.csv")
stores = pd.read_csv("data/stores.csv")
experiment = pd.read_csv("data/experiment_assignment.csv")
rider_cost = pd.read_csv("data/cost_rider_by_hour.csv")

with open("data/cost_sheet.json", "r") as f:
    costs = json.load(f)

LAUNCH_DATE = pd.Timestamp("2026-09-28")

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
refunds["created_at_ist"] = pd.to_datetime(refunds["created_at_ist"])

# ==========================================
# 2. LINK REFUNDS TO ORIGINAL ORDERS
# ==========================================

refunds["original_order_id"] = (
    refunds["order_id"].str.replace(r"-R$", "", regex=True)
)

refund_linked = refunds.merge(
    orders[["order_id", "city", "created_at_ist", "time_period"]],
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original"),
    validate="one_to_one"
)

# ==========================================
# 3. FILTER SINCE LAUNCH
# ==========================================

since = orders[orders["created_at_ist"] >= LAUNCH_DATE].copy()

refund_since = refund_linked[
    refund_linked["created_at_ist_original"] >= LAUNCH_DATE
].copy()

# Refund amount is negative, so summing it reduces GMV.
refund_by_order = (
    refund_since.groupby("original_order_id")["gmv"]
    .sum()
)

since["refund_gmv"] = (
    since["order_id"].map(refund_by_order).fillna(0)
)

# ==========================================
# QUESTION 1
# Total cleaned delivered orders
# ==========================================

print("\nQ1. TOTAL CLEANED DELIVERED ORDERS")
print(len(orders))

# ==========================================
# QUESTION 2
# Net GMV by city since launch
# ==========================================

city_gmv = (
    since.groupby("city")
    .agg(
        delivered_gmv=("gmv", "sum"),
        refunds=("refund_gmv", "sum")
    )
)

city_gmv["net_gmv"] = (
    city_gmv["delivered_gmv"] + city_gmv["refunds"]
)

print("\nQ2. NET GMV BY CITY")
print(city_gmv.sort_values("net_gmv", ascending=False))

# ==========================================
# QUESTION 3
# Share of night orders
# ==========================================

night_count = (since["time_period"] == "Night").sum()
total_count = len(since)

print("\nQ3. NIGHT ORDER SHARE (%)")
print(round(night_count / total_count * 100, 2))

# ==========================================
# QUESTION 4
# AOV night vs day
# ==========================================

aov = since.groupby("time_period")["gmv"].mean()

print("\nQ4. AVERAGE ORDER VALUE")
print(aov.round(2))

# ==========================================
# QUESTION 5
# On-time delivery percentage
# ==========================================

since["on_time"] = (
    since["delivered_minutes"] <= since["promised_minutes"]
)

on_time = since.groupby("time_period")["on_time"].mean() * 100

print("\nQ5. ON-TIME DELIVERY (%)")
print(on_time.round(2))

# ==========================================
# QUESTION 6
# Contribution margin per order
# ==========================================

since = since.merge(
    rider_cost,
    on="hour",
    how="left",
    validate="many_to_one"
)

gross_margin = costs["gross_margin_on_goods"]
packaging_cost = costs["packaging_cost_per_order"]
night_store_cost = costs[
    "night_store_cost_per_store_per_night_inr"
]

# Refunds reduce the goods value on the original order.
since["net_revenue"] = (
    gross_margin
    * (since["gmv"] + since["refund_gmv"] - since["discount"])
    + since["delivery_fee"]
)

since["contribution_before_store_cost"] = (
    since["net_revenue"]
    - since["rider_cost_per_order"]
    - packaging_cost
)

# Number of calendar nights from launch through last data date.
last_date = orders["created_at_ist"].max().normalize()
number_of_nights = (last_date - LAUNCH_DATE).days + 1

night_stores = stores[stores["night_enabled"] == True]

store_cost_by_city = (
    night_stores.groupby("city").size()
    * number_of_nights
    * night_store_cost
)

# Day contribution margin: no night store cost.
day_orders = since[since["time_period"] == "Day"]

day_cm = (
    day_orders["contribution_before_store_cost"].sum()
    / len(day_orders)
)

# Night contribution margin includes all night-enabled
# store-night costs, including store-nights with zero orders.
night_orders = since[since["time_period"] == "Night"]

night_total_store_cost = store_cost_by_city.sum()

night_cm = (
    night_orders["contribution_before_store_cost"].sum()
    - night_total_store_cost
) / len(night_orders)

print("\nQ6. CONTRIBUTION MARGIN PER ORDER")
print("Day:", round(day_cm, 2))
print("Night:", round(night_cm, 2))
print("Calendar nights counted:", number_of_nights)
print("Total night store cost:", round(night_total_store_cost, 2))

# ==========================================
# QUESTION 7
# City with worst night contribution margin
# ==========================================

night_city = (
    night_orders.groupby("city")
    .agg(
        contribution=("contribution_before_store_cost", "sum"),
        night_orders=("order_id", "count")
    )
)

night_city["store_cost"] = (
    store_cost_by_city.reindex(night_city.index).fillna(0)
)

night_city["cm_per_night_order"] = (
    night_city["contribution"] - night_city["store_cost"]
) / night_city["night_orders"]

print("\nQ7. CITY NIGHT CONTRIBUTION MARGIN")
print(night_city.sort_values("cm_per_night_order"))

# ==========================================
# QUESTION 8
# Night repeat rate
# ==========================================

night_customers = night_orders.groupby("customer_id").size()

repeat_customers = (night_customers >= 2).sum()
night_unique_customers = len(night_customers)

repeat_rate = repeat_customers / night_unique_customers * 100

print("\nQ8. NIGHT REPEAT RATE (%)")
print(round(repeat_rate, 2))

# ==========================================
# QUESTION 9
# Refund rate night vs day
# ==========================================

refund_by_period = (
    refund_since.groupby("time_period_original")["gmv"]
    .sum()
    .abs()
)
gmv_by_period = since.groupby("time_period")["gmv"].sum()

refund_rate = (
    refund_by_period / gmv_by_period * 100
)

print("\nQ9. REFUNDED GMV RATE (%)")
print(refund_rate.round(2))

# ==========================================
# QUESTION 10
# Duplicate order rows removed
# ==========================================

raw_orders = pd.read_csv("data/orders.csv")

duplicate_rows_removed = (
    len(raw_orders) - raw_orders["order_id"].nunique()
)

print("\nQ10. DUPLICATE ORDER ROWS REMOVED")
print(duplicate_rows_removed)

# ==========================================
# QUESTION 11
# Raw UTC timestamp rows
# ==========================================

utc_rows = (
    raw_orders["created_at"]
    .astype(str)
    .str.endswith("Z")
    .sum()
)

print("\nQ11. RAW UTC TIMESTAMP ROWS")
print(utc_rows)

# ==========================================
# QUESTION 12
# Experiment night orders per assigned user
# ==========================================

customer_night_orders = (
    night_orders.groupby("customer_id")
    .size()
    .rename("night_orders")
)

experiment_result = experiment.merge(
    customer_night_orders,
    on="customer_id",
    how="left"
)

experiment_result["night_orders"] = (
    experiment_result["night_orders"].fillna(0)
)

experiment_summary = (
    experiment_result.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "nunique"),
        total_night_orders=("night_orders", "sum"),
        night_orders_per_user=("night_orders", "mean")
    )
)

print("\nQ12. EXPERIMENT RESULTS")
print(experiment_summary.round(4))

control_rate = experiment_summary.loc[
    "control", "night_orders_per_user"
]

free_rate = experiment_summary.loc[
    "free_delivery", "night_orders_per_user"
]

lift = (free_rate / control_rate - 1) * 100

print("\nFREE DELIVERY LIFT (%)")
print(round(lift, 2))

print("\n========== ANALYSIS COMPLETE ==========")

print("\n========== FINAL VALIDATION ==========")

print("Total orders since launch:", len(since))
print("Night orders since launch:", len(night_orders))
print("Day orders since launch:", len(day_orders))

print("Unique night customers:", night_unique_customers)
print("Night repeat customers:", repeat_customers)

print("\nExperiment group sizes:")
print(experiment_summary[["assigned_users", "total_night_orders"]])

print("\nNight store cost verification:")
print("Night-enabled stores:", len(night_stores))
print("Calendar nights:", number_of_nights)
print("Expected store cost:", len(night_stores) * number_of_nights * night_store_cost)

import os

# Create dashboard data folder
os.makedirs("dashboard/data", exist_ok=True)

# 1. Main KPI summary
kpi_summary = pd.DataFrame({
    "metric": [
        "Total Delivered Orders",
        "Orders Since Launch",
        "Night Orders",
        "Day Orders",
        "Night Order Share (%)",
        "Day AOV",
        "Night AOV",
        "Day On-Time (%)",
        "Night On-Time (%)",
        "Day Contribution Margin",
        "Night Contribution Margin",
        "Night Repeat Rate (%)",
        "Day Refund Rate (%)",
        "Night Refund Rate (%)",
        "Free Delivery Lift (%)"
    ],
    "value": [
        len(orders),
        len(since),
        len(night_orders),
        len(day_orders),
        night_count / total_count * 100,
        aov["Day"],
        aov["Night"],
        on_time["Day"],
        on_time["Night"],
        day_cm,
        night_cm,
        repeat_rate,
        refund_rate["Day"],
        refund_rate["Night"],
        lift
    ]
})

kpi_summary.to_csv(
    "dashboard/data/kpi_summary.csv", index=False
)

# 2. City-wise GMV
city_gmv.to_csv("dashboard/data/city_gmv.csv")

# 3. Night contribution margin by city
night_city.to_csv("dashboard/data/city_night_margin.csv")

# 4. Day vs Night performance
period_summary = pd.DataFrame({
    "time_period": ["Day", "Night"],
    "orders": [
        len(day_orders),
        len(night_orders)
    ],
    "aov": [
        aov["Day"],
        aov["Night"]
    ],
    "on_time_percentage": [
        on_time["Day"],
        on_time["Night"]
    ],
    "refund_rate": [
        refund_rate["Day"],
        refund_rate["Night"]
    ],
    "contribution_margin": [
        day_cm,
        night_cm
    ]
})

period_summary.to_csv(
    "dashboard/data/period_summary.csv", index=False
)

# 5. Experiment results
experiment_summary.to_csv(
    "dashboard/data/experiment_results.csv"
)

print("\nDashboard data exported successfully!")

print("\nFiles created:")
for filename in os.listdir("dashboard/data"):
    print(filename)