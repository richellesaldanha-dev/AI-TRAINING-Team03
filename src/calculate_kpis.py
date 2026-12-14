
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "raw"
REPORT_DIR = ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 2. LOAD DATASETS
# --------------------------------------------------

def load_data(filename):
    path = DATA_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    return pd.read_csv(path)


orders = load_data("orders.csv")
deliveries = load_data("deliveries.csv")
cancellations = load_data("cancellations.csv")
merchants = load_data("merchants.csv")
feedback = load_data("customer_feedback.csv")
courier_availability = load_data("courier_availability.csv")
city_performance = load_data("city_performance.csv")

print("=" * 65)
print("DELIVERYIQ - BUSINESS KPI ANALYSIS")
print("=" * 65)

# --------------------------------------------------
# 3. PREPARE TIMESTAMP COLUMNS
# --------------------------------------------------

orders["order_time"] = pd.to_datetime(orders["order_time"])

for column in [
    "prep_start", "ready_at", "pickup_time", "delivered_at"
]:
    deliveries[column] = pd.to_datetime(deliveries[column])

# --------------------------------------------------
# 4. CALCULATE DELIVERY METRICS
# --------------------------------------------------

# Connect delivery records with their corresponding orders
delivery_analysis = deliveries.merge(
    orders[["order_id", "city", "order_time", "order_status"]],
    on="order_id",
    how="left",
    validate="one_to_one"
)

# Time calculations in minutes
delivery_analysis["preparation_minutes"] = (
    delivery_analysis["ready_at"] -
    delivery_analysis["prep_start"]
).dt.total_seconds() / 60

delivery_analysis["pickup_wait_minutes"] = (
    delivery_analysis["pickup_time"] -
    delivery_analysis["ready_at"]
).dt.total_seconds() / 60

delivery_analysis["travel_minutes"] = (
    delivery_analysis["delivered_at"] -
    delivery_analysis["pickup_time"]
).dt.total_seconds() / 60

delivery_analysis["total_delivery_minutes"] = (
    delivery_analysis["delivered_at"] -
    delivery_analysis["order_time"]
).dt.total_seconds() / 60

# --------------------------------------------------
# 5. OVERALL BUSINESS KPIs
# --------------------------------------------------

total_orders = len(orders)

completed_orders = (
    orders["order_status"].str.lower() == "completed"
).sum()

cancelled_orders = (
    orders["order_status"].str.lower() == "cancelled"
).sum()

cancellation_rate = (
    cancelled_orders / total_orders * 100
    if total_orders else 0
)

average_delivery_time = (
    delivery_analysis["total_delivery_minutes"].mean()
)

average_preparation_time = (
    delivery_analysis["preparation_minutes"].mean()
)

average_pickup_wait = (
    delivery_analysis["pickup_wait_minutes"].mean()
)

average_travel_time = (
    delivery_analysis["travel_minutes"].mean()
)

average_rating = feedback["rating"].mean()

print("\nOVERALL BUSINESS KPIs")
print("-" * 45)

print("Total Orders:", total_orders)
print("Completed Orders:", completed_orders)
print("Cancelled Orders:", cancelled_orders)
print("Cancellation Rate:", round(cancellation_rate, 2), "%")
print("Average Delivery Time:", round(average_delivery_time, 2), "minutes")
print("Average Preparation Time:", round(average_preparation_time, 2), "minutes")
print("Average Pickup Waiting Time:", round(average_pickup_wait, 2), "minutes")
print("Average Travel Time:", round(average_travel_time, 2), "minutes")
print("Average Customer Rating:", round(average_rating, 2), "/ 5")

# --------------------------------------------------
# 6. CITY-WISE KPI ANALYSIS
# --------------------------------------------------

city_orders = (
    orders.groupby("city")
    .agg(
        total_orders=("order_id", "count"),
        completed_orders=(
            "order_status",
            lambda x: (x.str.lower() == "completed").sum()
        ),
        cancelled_orders=(
            "order_status",
            lambda x: (x.str.lower() == "cancelled").sum()
        )
    )
    .reset_index()
)

city_orders["cancellation_rate_pct"] = (
    city_orders["cancelled_orders"] /
    city_orders["total_orders"] * 100
)

city_delivery = (
    delivery_analysis.groupby("city")
    .agg(
        avg_delivery_minutes=("total_delivery_minutes", "mean"),
        avg_preparation_minutes=("preparation_minutes", "mean"),
        avg_pickup_wait_minutes=("pickup_wait_minutes", "mean"),
        avg_travel_minutes=("travel_minutes", "mean")
    )
    .reset_index()
)

city_kpis = city_orders.merge(
    city_delivery,
    on="city",
    how="left"
)

city_kpis = city_kpis.round(2)

print("\nCITY-WISE KPI COMPARISON")
print("-" * 65)
print(city_kpis.to_string(index=False))

# --------------------------------------------------
# 7. CANCELLATION REASON ANALYSIS
# --------------------------------------------------

print("\nCANCELLATION REASONS")
print("-" * 45)

cancellation_reasons = (
    cancellations["cancellation_reason"]
    .value_counts()
    .rename_axis("cancellation_reason")
    .reset_index(name="count")
)

cancellation_reasons["percentage"] = (
    cancellation_reasons["count"] /
    cancellation_reasons["count"].sum() * 100
).round(2)

print(cancellation_reasons.to_string(index=False))

# --------------------------------------------------
# 8. MERCHANT PREPARATION ANALYSIS
# --------------------------------------------------

merchant_analysis = (
    delivery_analysis.groupby("city")
    ["preparation_minutes"]
    .mean()
    .reset_index(name="average_prep_minutes")
)

merchant_analysis = merchant_analysis.round(2)

print("\nMERCHANT PREPARATION BY CITY")
print(merchant_analysis.to_string(index=False))

# --------------------------------------------------
# 9. COURIER AVAILABILITY ANALYSIS
# --------------------------------------------------

courier_availability["snapshot_time"] = pd.to_datetime(
    courier_availability["snapshot_time"]
)

courier_availability["hour"] = (
    courier_availability["snapshot_time"].dt.hour
)

courier_availability["period"] = courier_availability[
    "hour"
].apply(
    lambda h: "Peak" if 12 <= h < 14 or 19 <= h < 22
    else "Non-Peak"
)

availability_kpis = (
    courier_availability.groupby(["city", "period"])
    .agg(
        total_snapshots=("snapshot_id", "count"),
        available_snapshots=(
            "availability_status",
            lambda x: (x.str.lower() == "available").sum()
        )
    )
    .reset_index()
)

availability_kpis["availability_rate_pct"] = (
    availability_kpis["available_snapshots"] /
    availability_kpis["total_snapshots"] * 100
).round(2)

print("\nCOURIER AVAILABILITY")
print(availability_kpis.to_string(index=False))

# --------------------------------------------------
# 10. SAVE KPI REPORTS
# --------------------------------------------------

city_kpis.to_csv(
    REPORT_DIR / "city_kpi_summary.csv",
    index=False
)

cancellation_reasons.to_csv(
    REPORT_DIR / "cancellation_reason_summary.csv",
    index=False
)

merchant_analysis.to_csv(
    REPORT_DIR / "merchant_prep_summary.csv",
    index=False
)

availability_kpis.to_csv(
    REPORT_DIR / "courier_availability_summary.csv",
    index=False
)

overall_kpis = pd.DataFrame([{
    "total_orders": total_orders,
    "completed_orders": completed_orders,
    "cancelled_orders": cancelled_orders,
    "cancellation_rate_pct": round(cancellation_rate, 2),
    "average_delivery_minutes": round(average_delivery_time, 2),
    "average_preparation_minutes": round(average_preparation_time, 2),
    "average_pickup_wait_minutes": round(average_pickup_wait, 2),
    "average_travel_minutes": round(average_travel_time, 2),
    "average_customer_rating": round(average_rating, 2)
}])

overall_kpis.to_csv(
    REPORT_DIR / "overall_kpi_summary.csv",
    index=False
)

print("\n" + "=" * 65)
print("KPI ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 65)
print("Reports saved in:", REPORT_DIR)
