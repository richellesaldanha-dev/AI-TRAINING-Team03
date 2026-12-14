
from pathlib import Path
import pandas as pd

# Project paths
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "raw"
REPORT_DIR = PROJECT_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load all datasets
files = [
    "orders",
    "deliveries",
    "cancellations",
    "courier_availability",
    "courier_profiles",
    "merchants",
    "customers",
    "city_performance",
    "customer_feedback"
]

data = {}

for name in files:
    path = DATA_DIR / f"{name}.csv"

    if not path.exists():
        raise FileNotFoundError(f"Missing dataset: {path}")

    data[name] = pd.read_csv(path)

issues = []


def record(dataset, check, count, details=""):
    issues.append({
        "dataset": dataset,
        "check": check,
        "issue_count": int(count),
        "details": details
    })


# 1. Primary key checks
primary_keys = {
    "orders": "order_id",
    "deliveries": "delivery_id",
    "cancellations": "cancellation_id",
    "courier_availability": "snapshot_id",
    "courier_profiles": "courier_id",
    "merchants": "merchant_id",
    "customers": "customer_id",
    "customer_feedback": "feedback_id"
}

for table, column in primary_keys.items():
    df = data[table]
    missing = df[column].isna().sum()
    duplicates = df[column].duplicated().sum()

    record(table, f"Missing {column}", missing)
    record(table, f"Duplicate {column}", duplicates)


# 2. Foreign key / relationship checks
relationships = [
    ("orders", "customer_id", "customers", "customer_id"),
    ("orders", "merchant_id", "merchants", "merchant_id"),
    ("deliveries", "order_id", "orders", "order_id"),
    ("deliveries", "courier_id", "courier_profiles", "courier_id"),
    ("cancellations", "order_id", "orders", "order_id"),
    ("courier_availability", "courier_id",
     "courier_profiles", "courier_id"),
    ("customer_feedback", "order_id", "orders", "order_id")
]

for child_table, child_col, parent_table, parent_col in relationships:
    child = data[child_table]
    parent = data[parent_table]

    missing_refs = (
        child[child_col].notna()
        & ~child[child_col].isin(parent[parent_col])
    ).sum()

    record(
        child_table,
        f"Reference to {parent_table}.{parent_col}",
        missing_refs,
        f"Checked {child_col}"
    )


# 3. Missing values in every dataset
for name, df in data.items():
    missing = int(df.isna().sum().sum())
    record(name, "Total missing values", missing)


# 4. Timestamp validity
timestamp_columns = {
    "orders": ["order_time"],
    "deliveries": [
        "prep_start", "ready_at", "pickup_time", "delivered_at"
    ],
    "cancellations": ["cancelled_at"],
    "courier_availability": ["snapshot_time"],
    "customers": ["signup_date"]
}

for table, columns in timestamp_columns.items():
    df = data[table]

    for column in columns:
        parsed = pd.to_datetime(df[column], errors="coerce")
        invalid = int((df[column].notna() & parsed.isna()).sum())

        record(table, f"Invalid timestamps in {column}", invalid)


# 5. Delivery timestamp sequence
deliveries = data["deliveries"]

delivery_dates = {}
for column in [
    "prep_start", "ready_at", "pickup_time", "delivered_at"
]:
    delivery_dates[column] = pd.to_datetime(
        deliveries[column], errors="coerce"
    )

sequence = [
    ("prep_start", "ready_at"),
    ("ready_at", "pickup_time"),
    ("pickup_time", "delivered_at")
]

for earlier, later in sequence:
    valid = (
        delivery_dates[earlier].notna()
        & delivery_dates[later].notna()
    )

    invalid_order = (
        valid
        & (delivery_dates[earlier] > delivery_dates[later])
    )

    record(
        "deliveries",
        f"Timestamp sequence: {earlier} <= {later}",
        invalid_order.sum()
    )


# 6. Business rule checks
feedback = data["customer_feedback"]

if "rating" in feedback.columns:
    invalid_ratings = (
        feedback["rating"].notna()
        & ~feedback["rating"].between(1, 5)
    ).sum()

    record("customer_feedback", "Ratings outside 1-5", invalid_ratings)

merchants = data["merchants"]

if "baseline_prep_minutes" in merchants.columns:
    invalid_prep = (
        merchants["baseline_prep_minutes"].notna()
        & (merchants["baseline_prep_minutes"] < 0)
    ).sum()

    record("merchants", "Negative preparation minutes", invalid_prep)


# 7. City total reconciliation
orders = data["orders"]
city_performance = data["city_performance"]

actual_totals = (
    orders.groupby("city")
    .size()
    .rename("actual_orders")
    .reset_index()
)

comparison = city_performance.merge(
    actual_totals,
    on="city",
    how="outer"
)

comparison["total_orders"] = comparison["total_orders"].fillna(0)
comparison["actual_orders"] = comparison["actual_orders"].fillna(0)

comparison["difference"] = (
    comparison["total_orders"] - comparison["actual_orders"]
)

record(
    "city_performance",
    "City total reconciliation differences",
    (comparison["difference"] != 0).sum(),
    comparison.to_dict(orient="records")
)


# 8. Save reports
report = pd.DataFrame(issues)

report.to_csv(
    REPORT_DIR / "relationship_validation.csv",
    index=False
)

print("\n" + "=" * 60)
print("DELIVERYIQ DATA VALIDATION RESULTS")
print("=" * 60)

print(report.to_string(index=False))

print("\nTotal checks:", len(report))
print("Total issues:", report["issue_count"].sum())

print("\nValidation report saved in:")
print(REPORT_DIR / "relationship_validation.csv")
