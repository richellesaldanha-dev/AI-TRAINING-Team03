

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"
CHART_DIR = BASE_DIR / "charts"

CHART_DIR.mkdir(exist_ok=True)

# Load datasets
orders = pd.read_csv(DATA_DIR / "orders.csv")
city = pd.read_csv(DATA_DIR / "city_performance.csv")
cancellations = pd.read_csv(DATA_DIR / "cancellations.csv")
feedback = pd.read_csv(DATA_DIR / "customer_feedback.csv")

# 1. Orders by city
orders_by_city = orders.groupby("city").size()

plt.figure(figsize=(8, 5))
orders_by_city.plot(kind="bar")
plt.title("Total Orders by City")
plt.xlabel("City")
plt.ylabel("Number of Orders")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig(CHART_DIR / "orders_by_city.png")
plt.close()

# 2. Cancellation rate by city
plt.figure(figsize=(8, 5))
plt.bar(city["city"], city["cancellation_rate_pct"])
plt.title("Cancellation Rate by City")
plt.xlabel("City")
plt.ylabel("Cancellation Rate (%)")
plt.tight_layout()
plt.savefig(CHART_DIR / "cancellation_rate_by_city.png")
plt.close()

# 3. Cancellation reasons
reason_counts = cancellations["cancellation_reason"].value_counts()

plt.figure(figsize=(9, 5))
reason_counts.plot(kind="bar")
plt.title("Cancellation Reasons")
plt.xlabel("Reason")
plt.ylabel("Number of Cancellations")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
plt.savefig(CHART_DIR / "cancellation_reasons.png")
plt.close()

# 4. Customer ratings
rating_counts = feedback["rating"].value_counts().sort_index()

plt.figure(figsize=(8, 5))
rating_counts.plot(kind="bar")
plt.title("Customer Feedback Ratings")
plt.xlabel("Rating")
plt.ylabel("Number of Responses")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig(CHART_DIR / "customer_ratings.png")
plt.close()

print("Charts created successfully!")
print(f"Chart location: {CHART_DIR}")
for chart in sorted(CHART_DIR.glob("*.png")):
    print(chart.name)
