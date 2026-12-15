
import csv
import os
from pathlib import Path
from datetime import datetime, date

import mysql.connector
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "deliveryiq"),
}

DATA_DIR = ROOT / "data" / "raw"

# Tables are created in parent-to-child order.
TABLES = {
    "customers": """
        CREATE TABLE customers (
            customer_id VARCHAR(20) PRIMARY KEY,
            customer_name VARCHAR(255),
            signup_date DATE,
            city VARCHAR(100)
        )
    """,

    "merchants": """
        CREATE TABLE merchants (
            merchant_id VARCHAR(20) PRIMARY KEY,
            merchant_name VARCHAR(255),
            city VARCHAR(100),
            merchant_category VARCHAR(100),
            baseline_prep_minutes INT
        )
    """,

    "courier_profiles": """
        CREATE TABLE courier_profiles (
            courier_id VARCHAR(20) PRIMARY KEY,
            home_city VARCHAR(100),
            vehicle_type VARCHAR(100)
        )
    """,

    "orders": """
        CREATE TABLE orders (
            order_id VARCHAR(20) PRIMARY KEY,
            customer_id VARCHAR(20),
            merchant_id VARCHAR(20),
            city VARCHAR(100),
            order_time DATETIME,
            order_status VARCHAR(30),
            FOREIGN KEY (customer_id)
                REFERENCES customers(customer_id),
            FOREIGN KEY (merchant_id)
                REFERENCES merchants(merchant_id)
        )
    """,

    "deliveries": """
        CREATE TABLE deliveries (
            delivery_id VARCHAR(20) PRIMARY KEY,
            order_id VARCHAR(20),
            courier_id VARCHAR(20),
            prep_start DATETIME,
            ready_at DATETIME,
            pickup_time DATETIME,
            delivered_at DATETIME,
            FOREIGN KEY (order_id)
                REFERENCES orders(order_id),
            FOREIGN KEY (courier_id)
                REFERENCES courier_profiles(courier_id)
        )
    """,

    "cancellations": """
        CREATE TABLE cancellations (
            cancellation_id VARCHAR(20) PRIMARY KEY,
            order_id VARCHAR(20),
            cancelled_at DATETIME,
            cancellation_reason VARCHAR(255),
            cancelled_by VARCHAR(100),
            FOREIGN KEY (order_id)
                REFERENCES orders(order_id)
        )
    """,

    "courier_availability": """
        CREATE TABLE courier_availability (
            snapshot_id VARCHAR(20) PRIMARY KEY,
            courier_id VARCHAR(20),
            city VARCHAR(100),
            snapshot_time DATETIME,
            availability_status VARCHAR(30),
            FOREIGN KEY (courier_id)
                REFERENCES courier_profiles(courier_id)
        )
    """,

    "customer_feedback": """
        CREATE TABLE customer_feedback (
            feedback_id VARCHAR(20) PRIMARY KEY,
            order_id VARCHAR(20),
            rating INT,
            feedback_text TEXT,
            FOREIGN KEY (order_id)
                REFERENCES orders(order_id)
        )
    """,

    "city_performance": """
        CREATE TABLE city_performance (
            city VARCHAR(100) PRIMARY KEY,
            total_orders INT,
            completed_orders INT,
            cancelled_orders INT,
            cancellation_rate_pct DECIMAL(6,2)
        )
    """
}

# CSV columns in insertion order.
COLUMNS = {
    "customers": [
        "customer_id", "customer_name", "signup_date", "city"
    ],
    "merchants": [
        "merchant_id", "merchant_name", "city",
        "merchant_category", "baseline_prep_minutes"
    ],
    "courier_profiles": [
        "courier_id", "home_city", "vehicle_type"
    ],
    "orders": [
        "order_id", "customer_id", "merchant_id",
        "city", "order_time", "order_status"
    ],
    "deliveries": [
        "delivery_id", "order_id", "courier_id",
        "prep_start", "ready_at", "pickup_time", "delivered_at"
    ],
    "cancellations": [
        "cancellation_id", "order_id", "cancelled_at",
        "cancellation_reason", "cancelled_by"
    ],
    "courier_availability": [
        "snapshot_id", "courier_id", "city",
        "snapshot_time", "availability_status"
    ],
    "customer_feedback": [
        "feedback_id", "order_id", "rating", "feedback_text"
    ],
    "city_performance": [
        "city", "total_orders", "completed_orders",
        "cancelled_orders", "cancellation_rate_pct"
    ]
}

DATETIME_COLUMNS = {
    "order_time", "prep_start", "ready_at", "pickup_time",
    "delivered_at", "cancelled_at", "snapshot_time"
}

DATE_COLUMNS = {"signup_date"}


def convert_value(column, value):
    if value == "":
        return None

    if column in DATETIME_COLUMNS:
        return datetime.strptime(value, "%Y-%m-%d %H:%M:%S")

    if column in DATE_COLUMNS:
        return date.fromisoformat(value)

    if column in {
        "baseline_prep_minutes", "rating",
        "total_orders", "completed_orders", "cancelled_orders"
    }:
        return int(value)

    if column == "cancellation_rate_pct":
        return float(value)

    return value


def import_csv(cursor, table):
    file_path = DATA_DIR / f"{table}.csv"
    columns = COLUMNS[table]

    column_sql = ", ".join(f"`{column}`" for column in columns)
    placeholders = ", ".join(["%s"] * len(columns))

    insert_sql = (
        f"INSERT INTO `{table}` ({column_sql}) "
        f"VALUES ({placeholders})"
    )

    total = 0
    batch = []

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames != columns:
            raise ValueError(
                f"CSV header mismatch for {table}: {reader.fieldnames}"
            )

        for row in reader:
            values = tuple(
                convert_value(column, row[column])
                for column in columns
            )
            batch.append(values)

            if len(batch) >= 1000:
                cursor.executemany(insert_sql, batch)
                total += len(batch)
                batch.clear()

        if batch:
            cursor.executemany(insert_sql, batch)
            total += len(batch)

    return total


def main():
    connection = mysql.connector.connect(**DB_CONFIG)
    cursor = connection.cursor()

    try:
        print("Creating DeliveryIQ tables...")

        for table, create_sql in TABLES.items():
            cursor.execute(create_sql)
            print(f"Created table: {table}")

        print("\nImporting CSV data...")

        for table in TABLES:
            count = import_csv(cursor, table)
            print(f"{table}: {count} rows imported")

        connection.commit()

        print("\nVerifying database...")

        for table in TABLES:
            cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
            count = cursor.fetchone()[0]
            print(f"{table}: {count} rows in MySQL")

        print("\nDeliveryIQ database setup completed successfully!")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    main()
