# DeliveryIQ — Data Dictionary

## Project Overview

**Company:** QuickDrop  
**Project:** DeliveryIQ — AI-Powered Delivery Operations Intelligence Assistant

This document describes the nine synthetic datasets used for delivery operations analysis.

## 1. orders.csv

**Purpose:** Stores customer orders and their current order status.

| Column | Description |
|---|---|
| order_id | Unique identifier for each order |
| customer_id | Customer who placed the order |
| merchant_id | Merchant responsible for the order |
| city | City where the order was placed |
| order_time | Date and time the order was placed |
| order_status | Current status of the order |

## 2. deliveries.csv

**Purpose:** Stores delivery events and timestamps used to analyse delivery performance.

| Column | Description |
|---|---|
| delivery_id | Unique delivery identifier |
| order_id | Associated order |
| courier_id | Courier assigned to the delivery |
| prep_start | Time merchant preparation started |
| ready_at | Time order became ready |
| pickup_time | Time courier picked up the order |
| delivered_at | Time order was delivered |

## 3. cancellations.csv

**Purpose:** Records cancelled orders and their cancellation details.

| Column | Description |
|---|---|
| cancellation_id | Unique cancellation identifier |
| order_id | Associated order |
| cancelled_at | Date and time of cancellation |
| cancellation_reason | Reason for cancellation |
| cancelled_by | Party responsible for cancellation |

## 4. courier_availability.csv

**Purpose:** Stores courier availability snapshots over time.

| Column | Description |
|---|---|
| snapshot_id | Unique availability snapshot identifier |
| courier_id | Courier being monitored |
| city | City of the availability snapshot |
| snapshot_time | Time the availability was recorded |
| availability_status | Courier availability status |

## 5. courier_profiles.csv

**Purpose:** Stores courier profile information.

| Column | Description |
|---|---|
| courier_id | Unique courier identifier |
| home_city | Courier's home city |
| vehicle_type | Courier's vehicle type |

## 6. merchants.csv

**Purpose:** Stores merchant information and preparation benchmarks.

| Column | Description |
|---|---|
| merchant_id | Unique merchant identifier |
| merchant_name | Merchant name |
| city | Merchant's operating city |
| merchant_category | Merchant business category |
| baseline_prep_minutes | Baseline merchant preparation time in minutes |

## 7. customers.csv

**Purpose:** Stores customer profile information.

| Column | Description |
|---|---|
| customer_id | Unique customer identifier |
| customer_name | Customer name |
| signup_date | Customer registration date |
| city | Customer's city |

## 8. city_performance.csv

**Purpose:** Stores pre-calculated city-level operational performance metrics.

| Column | Description |
|---|---|
| city | City name |
| total_orders | Total orders recorded in the city |
| completed_orders | Number of completed orders |
| cancelled_orders | Number of cancelled orders |
| cancellation_rate_pct | Cancellation rate expressed as a percentage |

## 9. customer_feedback.csv

**Purpose:** Stores customer ratings and feedback for orders.

| Column | Description |
|---|---|
| feedback_id | Unique feedback identifier |
| order_id | Associated order |
| rating | Customer rating on a 1–5 scale |
| feedback_text | Written customer feedback |

## Dataset Relationships

| Child dataset | Column | Parent dataset | Reference column |
|---|---|---|---|
| orders | customer_id | customers | customer_id |
| orders | merchant_id | merchants | merchant_id |
| deliveries | order_id | orders | order_id |
| deliveries | courier_id | courier_profiles | courier_id |
| cancellations | order_id | orders | order_id |
| courier_availability | courier_id | courier_profiles | courier_id |
| customer_feedback | order_id | orders | order_id |

## Important Business Metrics

| Metric | Definition |
|---|---|
| Total Orders | Count of orders |
| Cancellation Rate | Cancelled orders / Total orders × 100 |
| Average Delivery Time | Average elapsed time between the agreed delivery start and delivered_at |
| Merchant Preparation Time | ready_at − prep_start |
| Courier Pickup Waiting Time | pickup_time − ready_at |
| Delivery Travel Time | delivered_at − pickup_time |
| Average Customer Rating | Average customer rating |

**Note:** The exact delivery-time definition and SLA breach calculation must follow the approved QuickDrop SLA policy. The definitions above are analytical starting points, not a substitute for that policy.

## Data Validation

The initial validation program completed 46 checks with zero reported issues.

Validation included:
- Primary key uniqueness and missing IDs.
- Foreign-key relationships.
- Missing values.
- Timestamp parsing and event sequence.
- Customer rating range.
- Negative merchant preparation values.
- City order-total reconciliation.

**Dataset count:** 9 CSV files.

**Data type note:** CSV files do not enforce database data types. Confirm actual Pandas and MySQL types during database schema creation.
