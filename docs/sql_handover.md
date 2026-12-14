# DeliveryIQ — SQL Database Handover

## 1. Project Overview

DeliveryIQ is an AI-powered Delivery Operations Intelligence Assistant developed for the fictional QuickDrop delivery platform.

The MySQL database stores delivery operations data used for:
- Order performance analysis
- City-wise cancellation analysis
- Delivery time analysis
- Merchant preparation analysis
- Courier availability analysis
- Customer feedback analysis

## 2. Database Details

| Property | Value |
|---|---|
| Database name | deliveryiq |
| Database engine | MySQL |
| Database access | Python using mysql-connector-python |
| Configuration | Environment variables in `.env` |
| Data source | CSV files in `data/raw/` |
| Number of tables | 9 |

## 3. Database Tables

| Table | Description |
|---|---|
| customers | Customer information and registered city |
| merchants | Merchant details and baseline preparation time |
| courier_profiles | Courier identification, home city and vehicle type |
| orders | Order information, city and order status |
| deliveries | Delivery timestamps and courier assignments |
| cancellations | Cancellation timestamps, reasons and responsible party |
| customer_feedback | Customer ratings and feedback |
| courier_availability | Courier availability snapshots |
| city_performance | Aggregated city-level order performance |

## 4. Table Relationships

The database uses primary keys and foreign keys to maintain relationships between datasets.

| Child Table | Foreign Key | Parent Table | Parent Key |
|---|---|---|---|
| orders | customer_id | customers | customer_id |
| orders | merchant_id | merchants | merchant_id |
| deliveries | order_id | orders | order_id |
| deliveries | courier_id | courier_profiles | courier_id |
| cancellations | order_id | orders | order_id |
| courier_availability | courier_id | courier_profiles | courier_id |
| customer_feedback | order_id | orders | order_id |

### Relationship Overview

- One customer can place multiple orders.
- One merchant can receive multiple orders.
- One order can have a delivery record.
- One courier can handle multiple deliveries.
- One order can have a cancellation record.
- One courier can have multiple availability snapshots.
- One order can have a customer feedback record.

## 5. Important Business Metrics

### Total Orders

Count of all orders in the orders table.

### Cancellation Rate

Cancelled orders divided by total orders, multiplied by 100.

### Average Delivery Time

Difference between delivered_at and order_time.

### Average Merchant Preparation Time

Difference between ready_at and prep_start.

### Average Pickup Waiting Time

Difference between pickup_time and ready_at.

### Average Travel Time

Difference between delivered_at and pickup_time.

### Average Customer Rating

Average of all ratings in customer_feedback.

## 6. Sample SQL Queries

### Query 1 — Total orders by city

```sql
SELECT city, COUNT(*) AS total_orders
FROM orders
GROUP BY city;
```

### Query 2 — Cancellation rate by city

```sql
SELECT
    city,
    COUNT(*) AS total_orders,
    SUM(LOWER(order_status) = 'cancelled') AS cancelled_orders,
    ROUND(
        SUM(LOWER(order_status) = 'cancelled') * 100.0 / COUNT(*),
        2
    ) AS cancellation_rate_pct
FROM orders
GROUP BY city;
```

### Query 3 — Most common cancellation reasons

```sql
SELECT
    cancellation_reason,
    COUNT(*) AS cancellation_count
FROM cancellations
GROUP BY cancellation_reason
ORDER BY cancellation_count DESC;
```

### Query 4 — Average delivery time by city

```sql
SELECT
    o.city,
    ROUND(
        AVG(TIMESTAMPDIFF(MINUTE, o.order_time, d.delivered_at)),
        2
    ) AS avg_delivery_minutes
FROM orders o
JOIN deliveries d ON o.order_id = d.order_id
GROUP BY o.city;
```

### Query 5 — Average customer rating

```sql
SELECT ROUND(AVG(rating), 2) AS average_rating
FROM customer_feedback;
```

## 7. Python–MySQL Integration

The project uses:
- `mysql-connector-python` to connect Python to MySQL.
- `python-dotenv` to load database configuration.
- Pandas for data processing and analysis.

Connection testing is performed using:

```bash
python src/test_connection.py
```

Database verification is performed using:

```bash
python src/verify_database.py
```

## 8. Data Loading Process

The generated CSV datasets are loaded into MySQL using:

```bash
python src/generate_data.py
```

**Important:** The current data-loading implementation drops and recreates the nine tables before loading them. Do not rerun this script on a shared database without coordinating with teammates and confirming that replacing the data is intended.

## 9. Security and Configuration

- Database credentials are stored in `.env`.
- `.env` must not be committed to GitHub.
- `.env.example` provides a template without real credentials.
- Database access should use the application account rather than exposing root credentials.
- SQL queries used by the AI assistant should be read-only and restricted to approved datasets.

## 10. Handover Summary

The DeliveryIQ MySQL database provides structured operational data for the AI assistant.

The database supports city comparisons, cancellation analysis, delivery performance calculations, customer feedback analysis and other operational investigations.

The data analyst and data engineering deliverables provide the foundation for the SQL tools and analytical workflows used by the other project team members.