
from decimal import Decimal

from src.tools.sql_tools import (
    execute_read_only_query,
    get_delivery_time_by_city,
    get_cancellation_rate_by_city,
    get_cancellation_reasons,
    get_merchant_prep_time,
    get_courier_availability,
    get_sla_breach_rate,
    get_city_performance,
    get_customer_ratings,
)


def serialize_data(data):
    """Convert database values into JSON-compatible values."""

    if isinstance(data, Decimal):
        return float(data)

    if isinstance(data, dict):
        return {
            key: serialize_data(value)
            for key, value in data.items()
        }

    if isinstance(data, (list, tuple)):
        return [serialize_data(item) for item in data]

    return data


def get_dashboard_kpis():
    """Calculate overall operational KPIs from MySQL."""

    orders_query = """
        SELECT
            COUNT(*) AS total_orders,
            SUM(order_status = 'completed') AS completed_orders,
            SUM(order_status = 'cancelled') AS cancelled_orders,
            ROUND(
                100.0 * SUM(order_status = 'cancelled')
                / NULLIF(COUNT(*), 0),
                2
            ) AS cancellation_rate_pct
        FROM orders
    """

    delivery_query = """
        SELECT
            COUNT(*) AS total_deliveries,
            ROUND(
                AVG(TIMESTAMPDIFF(
                    MINUTE, o.order_time, d.delivered_at
                )),
                2
            ) AS average_delivery_minutes,
            SUM(
                TIMESTAMPDIFF(
                    MINUTE, o.order_time, d.delivered_at
                ) > 40
            ) AS sla_breaches,
            ROUND(
                100.0 * SUM(
                    TIMESTAMPDIFF(
                        MINUTE, o.order_time, d.delivered_at
                    ) > 40
                ) / NULLIF(COUNT(*), 0),
                2
            ) AS sla_breach_rate_pct
        FROM orders o
        JOIN deliveries d ON o.order_id = d.order_id
        WHERE o.order_status = 'completed'
    """

    orders = execute_read_only_query(orders_query)[0]
    deliveries = execute_read_only_query(delivery_query)[0]

    kpis = {
        "total_orders": orders["total_orders"],
        "completed_orders": orders["completed_orders"],
        "cancelled_orders": orders["cancelled_orders"],
        "cancellation_rate_pct": orders["cancellation_rate_pct"],
        "average_delivery_minutes": deliveries[
            "average_delivery_minutes"
        ],
        "sla_breach_rate_pct": deliveries[
            "sla_breach_rate_pct"
        ],
        "sla_breaches": deliveries["sla_breaches"],
        "total_deliveries": deliveries["total_deliveries"],
        "sla_target_minutes": 40,
    }

    return serialize_data(kpis)


def get_dashboard_data():
    """Collect all operational data required by the dashboard."""

    data = {
        "kpis": get_dashboard_kpis(),
        "city_performance": get_city_performance(),
        "delivery_times": get_delivery_time_by_city(),
        "cancellation_rates": get_cancellation_rate_by_city(),
        "cancellation_reasons": get_cancellation_reasons(),
        "merchant_prep_times": get_merchant_prep_time(),
        "courier_availability": get_courier_availability(),
        "sla_breach_rates": get_sla_breach_rate(),
        "customer_ratings": get_customer_ratings(),
    }

    return serialize_data(data)