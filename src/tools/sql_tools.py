import os
import re
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 3306)),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME", "deliveryiq"),
}

ALLOWED_TABLES = {
    "customers",
    "merchants",
    "courier_profiles",
    "orders",
    "deliveries",
    "cancellations",
    "courier_availability",
    "customer_feedback",
    "city_performance",
}


def get_connection():
    """Connect to the DeliveryIQ MySQL database."""
    return mysql.connector.connect(**DB_CONFIG)


def get_database_schema():
    """Return database tables and their columns."""
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        result = {}

        for table in sorted(ALLOWED_TABLES):
            cursor.execute(f"DESCRIBE `{table}`")
            result[table] = cursor.fetchall()

        return result

    finally:
        cursor.close()
        connection.close()


def execute_read_only_query(query, params=None):
    """Execute a SELECT-only query on approved DeliveryIQ tables."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must be a non-empty string.")

    cleaned_query = query.strip()

    # Permit one optional trailing semicolon.
    cleaned_query = cleaned_query.rstrip(";").strip()

    # Reject multiple SQL statements and SQL comments.
    if ";" in cleaned_query or "--" in cleaned_query or "/*" in cleaned_query:
        raise ValueError("Multiple statements and SQL comments are not allowed.")

    # Only SELECT queries are permitted.
    if not re.match(r"^SELECT\b", cleaned_query, re.IGNORECASE):
        raise ValueError("Only SELECT queries are allowed.")

    # Block dangerous SQL keywords anywhere in the query.
    forbidden = (
        r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|TRUNCATE|"
        r"REPLACE|GRANT|REVOKE|CALL|LOAD|INTO|OUTFILE|DUMPFILE)\b"
    )

    if re.search(forbidden, cleaned_query, re.IGNORECASE):
        raise ValueError("Query contains a restricted SQL operation.")

    # Check that all referenced tables belong to the approved list.
    table_pattern = (
        r"\b(?:FROM|JOIN)\s+"
        r"(?:`?(\w+)`?\.)?`?(\w+)`?"
    )

    for match in re.finditer(table_pattern, cleaned_query, re.IGNORECASE):
        database, table = match.groups()

        if database and database.lower() != DB_CONFIG["database"].lower():
            raise ValueError("Access to other databases is not allowed.")

        if table.lower() not in ALLOWED_TABLES:
            raise ValueError(f"Table '{table}' is not approved.")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(cleaned_query, params or ())
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def get_delivery_time_by_city():
    query = """
        SELECT
            o.city,
            COUNT(*) AS total_deliveries,
            ROUND(AVG(TIMESTAMPDIFF(
                MINUTE, o.order_time, d.delivered_at
            )), 2) AS average_delivery_minutes
        FROM orders o
        JOIN deliveries d ON o.order_id = d.order_id
        GROUP BY o.city
        ORDER BY average_delivery_minutes
    """
    return execute_read_only_query(query)


def get_cancellation_rate_by_city():
    query = """
        SELECT
            city,
            COUNT(*) AS total_orders,
            SUM(order_status = 'cancelled') AS cancelled_orders,
            ROUND(
                100.0 * SUM(order_status = 'cancelled') / COUNT(*),
                2
            ) AS cancellation_rate_pct
        FROM orders
        GROUP BY city
        ORDER BY cancellation_rate_pct DESC
    """
    return execute_read_only_query(query)


def get_cancellation_reasons():
    query = """
        SELECT
            cancellation_reason,
            cancelled_by,
            COUNT(*) AS cancellation_count
        FROM cancellations
        GROUP BY cancellation_reason, cancelled_by
        ORDER BY cancellation_count DESC
    """
    return execute_read_only_query(query)


def get_merchant_prep_time():
    query = """
        SELECT
            m.merchant_id,
            m.merchant_name,
            m.city,
            ROUND(AVG(TIMESTAMPDIFF(
                MINUTE, d.prep_start, d.ready_at
            )), 2) AS average_prep_minutes
        FROM merchants m
        JOIN orders o ON m.merchant_id = o.merchant_id
        JOIN deliveries d ON o.order_id = d.order_id
        GROUP BY m.merchant_id, m.merchant_name, m.city
        ORDER BY average_prep_minutes DESC
    """
    return execute_read_only_query(query)


def get_courier_availability():
    query = """
        SELECT
            city,
            COUNT(*) AS total_snapshots,
            SUM(availability_status = 'available') AS available_snapshots,
            ROUND(
                100.0 * SUM(availability_status = 'available') / COUNT(*),
                2
            ) AS availability_rate_pct
        FROM courier_availability
        GROUP BY city
        ORDER BY availability_rate_pct DESC
    """
    return execute_read_only_query(query)


def get_sla_breach_rate():
    query = """
        SELECT
            o.city,
            COUNT(*) AS completed_orders,
            SUM(TIMESTAMPDIFF(
                MINUTE, o.order_time, d.delivered_at
            ) > 40) AS sla_breaches,
            ROUND(
                100.0 * SUM(TIMESTAMPDIFF(
                    MINUTE, o.order_time, d.delivered_at
                ) > 40) / COUNT(*),
                2
            ) AS sla_breach_rate_pct
        FROM orders o
        JOIN deliveries d ON o.order_id = d.order_id
        WHERE o.order_status = 'completed'
        GROUP BY o.city
        ORDER BY sla_breach_rate_pct DESC
    """
    return execute_read_only_query(query)


def get_city_performance():
    query = """
        SELECT
            city,
            total_orders,
            completed_orders,
            cancelled_orders,
            cancellation_rate_pct
        FROM city_performance
        ORDER BY cancellation_rate_pct DESC
    """
    return execute_read_only_query(query)


def get_customer_ratings():
    query = """
        SELECT
            o.city,
            COUNT(cf.feedback_id) AS feedback_count,
            ROUND(AVG(cf.rating), 2) AS average_rating
        FROM customer_feedback cf
        JOIN orders o ON cf.order_id = o.order_id
        GROUP BY o.city
        ORDER BY average_rating DESC
    """
    return execute_read_only_query(query)
