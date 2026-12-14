
from pathlib import Path
import pandas as pd

# Project folders
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "raw"
REPORT_DIR = PROJECT_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# All nine datasets
file_names = [
    "orders.csv",
    "deliveries.csv",
    "cancellations.csv",
    "courier_availability.csv",
    "courier_profiles.csv",
    "merchants.csv",
    "customers.csv",
    "city_performance.csv",
    "customer_feedback.csv"
]

datasets = {}

print("=" * 60)
print("DELIVERYIQ - EXPLORATORY DATA ANALYSIS")
print("=" * 60)

# 1. Load and inspect datasets
for file_name in file_names:
    file_path = DATA_DIR / file_name

    if not file_path.exists():
        print(f"\nWARNING: {file_name} was not found.")
        continue

    df = pd.read_csv(file_path)
    datasets[file_name.replace(".csv", "")] = df

    print(f"\nDATASET: {file_name}")
    print("Rows:", df.shape[0])
    print("Columns:", df.shape[1])
    print("Column names:", list(df.columns))
    print("\nFirst 3 rows:")
    print(df.head(3).to_string(index=False))

# 2. Data quality checks
quality_results = []

for name, df in datasets.items():
    quality_results.append({
        "dataset": name,
        "rows": len(df),
        "columns": len(df.columns),
        "missing_values": int(df.isnull().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum())
    })

quality_report = pd.DataFrame(quality_results)

print("\n" + "=" * 60)
print("DATA QUALITY REPORT")
print("=" * 60)
print(quality_report.to_string(index=False))

quality_report.to_csv(
    REPORT_DIR / "data_quality_report.csv",
    index=False
)

# 3. Order status analysis
if "orders" in datasets:
    orders = datasets["orders"]

    if "order_status" in orders.columns:
        print("\nORDER STATUS SUMMARY")
        print(orders["order_status"].value_counts(dropna=False))

# 4. City performance analysis
if "city_performance" in datasets:
    city_data = datasets["city_performance"]

    if "cancellation_rate_pct" in city_data.columns:
        print("\nCITY CANCELLATION PERFORMANCE")
        print(
            city_data[
                ["city", "total_orders", "cancelled_orders",
                 "cancellation_rate_pct"]
            ].sort_values(
                "cancellation_rate_pct",
                ascending=False
            ).to_string(index=False)
        )

# 5. Cancellation reason analysis
if "cancellations" in datasets:
    cancellations = datasets["cancellations"]

    if "cancellation_reason" in cancellations.columns:
        print("\nCANCELLATION REASONS")
        print(
            cancellations["cancellation_reason"]
            .value_counts(dropna=False)
            .to_string()
        )

# 6. Customer feedback analysis
if "customer_feedback" in datasets:
    feedback = datasets["customer_feedback"]

    if "rating" in feedback.columns:
        print("\nCUSTOMER FEEDBACK")
        print("Average rating:", round(feedback["rating"].mean(), 2))

# 7. Save report
print("\n" + "=" * 60)
print("EDA COMPLETED")
print("=" * 60)
print("Data quality report saved to:", REPORT_DIR)
