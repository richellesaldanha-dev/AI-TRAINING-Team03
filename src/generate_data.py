from pathlib import Path
import os
import numpy as np
import pandas as pd
from faker import Faker
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
ENV_PATH = ROOT / ".env"
load_dotenv(ENV_PATH)

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "deliveryiq")

fake = Faker("en_IN")
rng = np.random.default_rng(42)

CITIES = ["Bangalore", "Hyderabad", "Chennai", "Mumbai"]
N_ORDERS = 5000
START_DATE = pd.Timestamp("2026-01-01")
END_DATE = pd.Timestamp("2026-03-31 23:59:59")


def is_peak(ts):
    hour = ts.hour
    return 12 <= hour < 14 or 19 <= hour < 22


def make_datasets():
    customers = [{
        "customer_id": f"CUS{i:05d}",
        "customer_name": fake.name(),
        "signup_date": fake.date_between(start_date="-3y", end_date="-30d"),
        "city": CITIES[(i - 1) % len(CITIES)]
    } for i in range(1, 801)]
    customers_df = pd.DataFrame(customers)

    merchants = []
    for i in range(1, 121):
        city = CITIES[(i - 1) % len(CITIES)]
        merchants.append({
            "merchant_id": f"MER{i:04d}",
            "merchant_name": fake.company(),
            "city": city,
            "merchant_category": rng.choice(["Restaurant", "Grocery", "Cafe", "Bakery"]),
            "baseline_prep_minutes": int(rng.integers(8, 16))
        })
    merchants_df = pd.DataFrame(merchants)

    couriers = [{
        "courier_id": f"COU{i:05d}",
        "home_city": CITIES[(i - 1) % len(CITIES)],
        "vehicle_type": rng.choice(["Bike", "Scooter", "Bicycle"])
    } for i in range(1, 501)]
    courier_profiles_df = pd.DataFrame(couriers)

    customer_ids = customers_df["customer_id"].to_numpy()
    courier_ids = courier_profiles_df["courier_id"].to_numpy()
    order_times = pd.to_datetime(
        rng.integers(START_DATE.value // 10**9, END_DATE.value // 10**9, N_ORDERS),
        unit="s"
    ).floor("min")

    orders, deliveries, cancellations, feedback = [], [], [], []
    for i, order_time in enumerate(order_times, start=1):
        order_id = f"ORD{i:06d}"
        city = CITIES[int(rng.integers(0, len(CITIES)))]
        customer_id = str(rng.choice(customer_ids))
        city_merchants = merchants_df.loc[merchants_df["city"] == city, "merchant_id"].to_numpy()
        merchant_id = str(rng.choice(city_merchants))

        cancel_prob = 0.18 if city == "Bangalore" else 0.10
        status = "cancelled" if rng.random() < cancel_prob else "completed"
        orders.append({
            "order_id": order_id, "customer_id": customer_id,
            "merchant_id": merchant_id, "city": city,
            "order_time": order_time.to_pydatetime(), "order_status": status
        })

        if status == "cancelled":
            cancellations.append({
                "cancellation_id": f"CAN{len(cancellations)+1:06d}",
                "order_id": order_id,
                "cancelled_at": (order_time + pd.Timedelta(minutes=int(rng.integers(2, 20)))).to_pydatetime(),
                "cancellation_reason": str(rng.choice([
                    "Customer changed mind", "Merchant unavailable",
                    "Courier unavailable", "Payment issue", "Long waiting time"
                ])),
                "cancelled_by": str(rng.choice(["Customer", "Merchant", "System"]))
            })
            continue

        merchant_row = merchants_df.loc[merchants_df["merchant_id"] == merchant_id].iloc[0]
        prep_minutes = int(max(4, rng.normal(int(merchant_row["baseline_prep_minutes"]), 2.0)))
        if city == "Bangalore" and is_peak(order_time):
            prep_minutes += int(rng.integers(8, 15))

        prep_start = order_time + pd.Timedelta(minutes=int(rng.integers(0, 3)))
        ready_at = prep_start + pd.Timedelta(minutes=prep_minutes)
        pickup_at = ready_at + pd.Timedelta(minutes=int(rng.integers(2, 12)))
        travel_minutes = int(rng.integers(8, 22))
        if city == "Bangalore" and is_peak(order_time):
            travel_minutes += int(rng.integers(3, 9))
        delivered_at = pickup_at + pd.Timedelta(minutes=travel_minutes)

        deliveries.append({
            "delivery_id": f"DEL{len(deliveries)+1:06d}",
            "order_id": order_id,
            "courier_id": str(rng.choice(courier_ids)),
            "prep_start": prep_start.to_pydatetime(),
            "ready_at": ready_at.to_pydatetime(),
            "pickup_time": pickup_at.to_pydatetime(),
            "delivered_at": delivered_at.to_pydatetime()
        })

        if rng.random() < 0.45:
            feedback.append({
                "feedback_id": f"FDB{len(feedback)+1:06d}",
                "order_id": order_id,
                "rating": int(rng.choice([1, 2, 3, 4, 5], p=[0.04, 0.07, 0.14, 0.30, 0.45])),
                "feedback_text": str(rng.choice([
                    "Good service", "Delivery was late", "Order arrived in good condition",
                    "Could be faster", "Very satisfied"
                ]))
            })

    orders_df = pd.DataFrame(orders)
    deliveries_df = pd.DataFrame(deliveries)
    cancellations_df = pd.DataFrame(cancellations)
    feedback_df = pd.DataFrame(feedback)

    # Courier availability snapshots: fewer available couriers in Bangalore peak windows.
    snapshots = []
    snapshot_times = pd.date_range(START_DATE, END_DATE, freq="6h")
    for city in CITIES:
        city_couriers = courier_profile_ids = courier_profiles_df.loc[
            courier_profiles_df["home_city"] == city, "courier_id"
        ].to_numpy()
        for ts in snapshot_times:
            p_available = 0.34 if city == "Bangalore" and is_peak(ts) else 0.68
            for courier_id in city_couriers:
                snapshots.append({
                    "snapshot_id": f"SNP{len(snapshots)+1:07d}",
                    "courier_id": str(courier_id),
                    "city": city,
                    "snapshot_time": ts.to_pydatetime(),
                    "availability_status": "available" if rng.random() < p_available else "unavailable"
                })
    courier_availability_df = pd.DataFrame(snapshots)

    summary = []
    for city in CITIES:
        city_orders = orders_df[orders_df["city"] == city]
        total = len(city_orders)
        cancelled = int((city_orders["order_status"] == "cancelled").sum())
        completed = int((city_orders["order_status"] == "completed").sum())
        summary.append({
            "city": city, "total_orders": total,
            "completed_orders": completed, "cancelled_orders": cancelled,
            "cancellation_rate_pct": round(cancelled / total * 100, 2) if total else 0
        })
    city_performance_df = pd.DataFrame(summary)

    return {
        "customers": customers_df,
        "merchants": merchants_df,
        "courier_profiles": courier_profiles_df,
        "orders": orders_df,
        "deliveries": deliveries_df,
        "cancellations": cancellations_df,
        "courier_availability": courier_availability_df,
        "customer_feedback": feedback_df,
        "city_performance": city_performance_df
    }


DDL = [
"""CREATE TABLE IF NOT EXISTS customers (
 customer_id VARCHAR(10) PRIMARY KEY, customer_name VARCHAR(150) NOT NULL,
 signup_date DATE, city VARCHAR(50) NOT NULL
) ENGINE=InnoDB""",
"""CREATE TABLE IF NOT EXISTS merchants (
 merchant_id VARCHAR(10) PRIMARY KEY, merchant_name VARCHAR(200) NOT NULL,
 city VARCHAR(50) NOT NULL, merchant_category VARCHAR(50),
 baseline_prep_minutes INT NOT NULL
) ENGINE=InnoDB""",
"""CREATE TABLE IF NOT EXISTS courier_profiles (
 courier_id VARCHAR(10) PRIMARY KEY, home_city VARCHAR(50) NOT NULL,
 vehicle_type VARCHAR(30)
) ENGINE=InnoDB""",
"""CREATE TABLE IF NOT EXISTS orders (
 order_id VARCHAR(12) PRIMARY KEY, customer_id VARCHAR(10) NOT NULL,
 merchant_id VARCHAR(10) NOT NULL, city VARCHAR(50) NOT NULL,
 order_time DATETIME NOT NULL, order_status VARCHAR(20) NOT NULL,
 CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
 CONSTRAINT fk_orders_merchant FOREIGN KEY (merchant_id) REFERENCES merchants(merchant_id),
 INDEX idx_orders_city_time (city, order_time),
 INDEX idx_orders_status (order_status)
) ENGINE=InnoDB""",
"""CREATE TABLE IF NOT EXISTS deliveries (
 delivery_id VARCHAR(12) PRIMARY KEY, order_id VARCHAR(12) NOT NULL UNIQUE,
 courier_id VARCHAR(10) NOT NULL, prep_start DATETIME NOT NULL,
 ready_at DATETIME NOT NULL, pickup_time DATETIME NOT NULL, delivered_at DATETIME NOT NULL,
 CONSTRAINT fk_deliveries_order FOREIGN KEY (order_id) REFERENCES orders(order_id),
 CONSTRAINT fk_deliveries_courier FOREIGN KEY (courier_id) REFERENCES courier_profiles(courier_id),
 INDEX idx_deliveries_delivered_at (delivered_at)
) ENGINE=InnoDB""",
"""CREATE TABLE IF NOT EXISTS cancellations (
 cancellation_id VARCHAR(12) PRIMARY KEY, order_id VARCHAR(12) NOT NULL UNIQUE,
 cancelled_at DATETIME NOT NULL, cancellation_reason VARCHAR(100),
 cancelled_by VARCHAR(30),
 CONSTRAINT fk_cancellations_order FOREIGN KEY (order_id) REFERENCES orders(order_id)
) ENGINE=InnoDB""",
"""CREATE TABLE IF NOT EXISTS courier_availability (
 snapshot_id VARCHAR(12) PRIMARY KEY, courier_id VARCHAR(10) NOT NULL,
 city VARCHAR(50) NOT NULL, snapshot_time DATETIME NOT NULL,
 availability_status VARCHAR(20) NOT NULL,
 CONSTRAINT fk_availability_courier FOREIGN KEY (courier_id) REFERENCES courier_profiles(courier_id),
 INDEX idx_availability_city_time (city, snapshot_time),
 INDEX idx_availability_status (availability_status)
) ENGINE=InnoDB""",
"""CREATE TABLE IF NOT EXISTS customer_feedback (
 feedback_id VARCHAR(12) PRIMARY KEY, order_id VARCHAR(12) NOT NULL,
 rating TINYINT NOT NULL, feedback_text VARCHAR(255),
 CONSTRAINT fk_feedback_order FOREIGN KEY (order_id) REFERENCES orders(order_id),
 INDEX idx_feedback_rating (rating)
) ENGINE=InnoDB""",
"""CREATE TABLE IF NOT EXISTS city_performance (
 city VARCHAR(50) PRIMARY KEY, total_orders INT NOT NULL,
 completed_orders INT NOT NULL, cancelled_orders INT NOT NULL,
 cancellation_rate_pct DECIMAL(5,2) NOT NULL
) ENGINE=InnoDB"""
]

INSERT_COLUMNS = {
    "customers": ["customer_id", "customer_name", "signup_date", "city"],
    "merchants": ["merchant_id", "merchant_name", "city", "merchant_category", "baseline_prep_minutes"],
    "courier_profiles": ["courier_id", "home_city", "vehicle_type"],
    "orders": ["order_id", "customer_id", "merchant_id", "city", "order_time", "order_status"],
    "deliveries": ["delivery_id", "order_id", "courier_id", "prep_start", "ready_at", "pickup_time", "delivered_at"],
    "cancellations": ["cancellation_id", "order_id", "cancelled_at", "cancellation_reason", "cancelled_by"],
    "courier_availability": ["snapshot_id", "courier_id", "city", "snapshot_time", "availability_status"],
    "customer_feedback": ["feedback_id", "order_id", "rating", "feedback_text"],
    "city_performance": ["city", "total_orders", "completed_orders", "cancelled_orders", "cancellation_rate_pct"]
}


def load_to_mysql(tables):
    # First connect to the server without selecting a database, then create it.
    conn = mysql.connector.connect(
        host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASSWORD
    )
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    cursor.close()
    conn.close()

    conn = mysql.connector.connect(
        host=DB_HOST, port=DB_PORT, user=DB_USER,
        password=DB_PASSWORD, database=DB_NAME
    )
    cursor = conn.cursor()
    try:
        # Fresh synthetic-data rebuild: clear child tables before parent tables.
        for table in ["customer_feedback", "courier_availability", "cancellations",
                      "deliveries", "orders", "city_performance",
                      "courier_profiles", "merchants", "customers"]:
            cursor.execute(f"DROP TABLE IF EXISTS `{table}`")
        for statement in DDL:
            cursor.execute(statement)

        # Parent tables first, then dependent tables.
        load_order = ["customers", "merchants", "courier_profiles", "orders",
                      "deliveries", "cancellations", "courier_availability",
                      "customer_feedback", "city_performance"]
        for table in load_order:
            df = tables[table]
            cols = INSERT_COLUMNS[table]
            placeholders = ", ".join(["%s"] * len(cols))
            col_sql = ", ".join(f"`{c}`" for c in cols)
            sql = f"INSERT INTO `{table}` ({col_sql}) VALUES ({placeholders})"
            rows = []
            for row in df[cols].itertuples(index=False, name=None):
                rows.append(tuple(None if pd.isna(v) else (v.item() if isinstance(v, np.generic) else v) for v in row))
            if rows:
                cursor.executemany(sql, rows)
            print(f"Loaded {len(rows):,} rows into {table}")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    tables = make_datasets()
    # Save CSV copies for auditability and sharing.
    for name, df in tables.items():
        df.to_csv(RAW_DIR / f"{name}.csv", index=False)
    load_to_mysql(tables)
    print("\nDeliveryIQ data generation and MySQL loading completed.")
    print(f"CSV exports saved in: {RAW_DIR}")
    print(f"MySQL database: {DB_NAME}")
    print("\nCity performance:")
    print(tables["city_performance"].to_string(index=False))


if __name__ == "__main__":
    try:
        main()
    except Error as exc:
        raise SystemExit(
            f"MySQL connection/loading error: {exc}\n"
            "Check that MySQL Server is running and .env credentials are correct."
        )
