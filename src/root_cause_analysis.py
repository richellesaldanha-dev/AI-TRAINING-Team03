
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(exist_ok=True)

orders = pd.read_csv(DATA_DIR / "orders.csv")
deliveries = pd.read_csv(DATA_DIR / "deliveries.csv")
cancellations = pd.read_csv(DATA_DIR / "cancellations.csv")

# Cancellation rate by city
# Normalize status values to lowercase
orders["order_status"] = orders["order_status"].str.strip().str.lower()

city_analysis = orders.groupby("city").agg(
    total_orders=("order_id", "count"),
    cancelled_orders=("order_status", lambda x: (x == "cancelled").sum())
).reset_index()

city_analysis["cancellation_rate_pct"] = (
    city_analysis["cancelled_orders"] /
    city_analysis["total_orders"] * 100
)

city_analysis["cancellation_rate_pct"] = (
    city_analysis["cancelled_orders"] /
    city_analysis["total_orders"] * 100
)

# Cancellation reasons by city
cancel_details = cancellations.merge(
    orders[["order_id", "city"]],
    on="order_id",
    how="left"
)

reason_analysis = cancel_details.groupby(
    ["city", "cancellation_reason"]
).size().reset_index(name="cancellation_count")

# Delivery time analysis by city
delivery_data = deliveries.merge(
    orders[["order_id", "city", "order_time"]],
    on="order_id",
    how="left"
)

for col in ["order_time", "delivered_at", "prep_start",
            "ready_at", "pickup_time"]:
    if col in delivery_data.columns:
        delivery_data[col] = pd.to_datetime(delivery_data[col])

delivery_data["total_delivery_minutes"] = (
    delivery_data["delivered_at"] -
    delivery_data["order_time"]
).dt.total_seconds() / 60

delivery_data["prep_minutes"] = (
    delivery_data["ready_at"] -
    delivery_data["prep_start"]
).dt.total_seconds() / 60

delivery_summary = delivery_data.groupby("city").agg(
    completed_deliveries=("order_id", "count"),
    avg_delivery_minutes=("total_delivery_minutes", "mean"),
    avg_prep_minutes=("prep_minutes", "mean")
).reset_index()

# Save reports
city_analysis.to_csv(
    REPORT_DIR / "root_cause_city_summary.csv", index=False
)

reason_analysis.to_csv(
    REPORT_DIR / "root_cause_cancellation_reasons.csv", index=False
)

delivery_summary.to_csv(
    REPORT_DIR / "root_cause_delivery_summary.csv", index=False
)

print("\n--- CANCELLATION RATE BY CITY ---")
print(city_analysis.to_string(index=False))

print("\n--- CANCELLATION REASONS BY CITY ---")
print(reason_analysis.to_string(index=False))

print("\n--- DELIVERY TIME BY CITY ---")
print(delivery_summary.to_string(index=False))

print("\nRoot cause analysis reports created successfully!")
