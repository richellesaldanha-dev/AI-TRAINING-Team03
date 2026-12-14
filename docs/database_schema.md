# DeliveryIQ MySQL schema

The generator creates nine tables with primary keys, foreign keys and useful indexes.

| Table | Purpose | Relationships |
|---|---|---|
| customers | Fictional customer profiles | One customer can place many orders |
| merchants | Merchant profiles and baseline prep targets | One merchant can receive many orders |
| courier_profiles | Courier master data | One courier can have many deliveries and availability snapshots |
| orders | One row per placed order | References customer and merchant |
| deliveries | One row per completed delivery | References order and courier |
| cancellations | One row per cancelled order | References order |
| courier_availability | Timestamped courier availability snapshots | References courier profile |
| customer_feedback | Ratings and comments | References order |
| city_performance | Derived city-level summary | One row per city |

## Starter KPI definitions
- Cancellation rate = cancelled orders / all placed orders × 100.
- Order-to-door duration = delivered_at − order_time.
- SLA breach = completed order with order-to-door duration greater than 40 minutes.
- Merchant preparation duration = ready_at − prep_start.
- Courier availability rate = available snapshots / all snapshots × 100.

The city_performance table is a generated summary snapshot. For analysis, prefer calculating from orders when a live or filtered result is needed.
