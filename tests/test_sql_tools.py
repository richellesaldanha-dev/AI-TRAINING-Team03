import pytest

from src.tools.sql_tools import (
    get_database_schema,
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


def test_database_schema():
    schema = get_database_schema()
    assert isinstance(schema, dict)
    assert len(schema) == 9
    assert "orders" in schema
    assert "customers" in schema


def test_read_only_query():
    result = execute_read_only_query("SELECT * FROM orders LIMIT 5")
    assert isinstance(result, list)
    assert len(result) <= 5


def test_reject_insert_query():
    with pytest.raises(ValueError):
        execute_read_only_query("INSERT INTO orders VALUES (1)")


def test_reject_delete_query():
    with pytest.raises(ValueError):
        execute_read_only_query("DELETE FROM orders")


def test_reject_unapproved_table():
    with pytest.raises(ValueError):
        execute_read_only_query("SELECT * FROM unknown_table")


@pytest.mark.parametrize(
    "function",
    [
        get_delivery_time_by_city,
        get_cancellation_rate_by_city,
        get_cancellation_reasons,
        get_merchant_prep_time,
        get_courier_availability,
        get_sla_breach_rate,
        get_city_performance,
        get_customer_ratings,
    ],
)
def test_analytical_functions(function):
    result = function()
    assert isinstance(result, list)
    assert len(result) > 0
    assert isinstance(result[0], dict)
