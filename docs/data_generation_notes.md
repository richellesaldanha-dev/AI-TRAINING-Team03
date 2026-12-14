# DeliveryIQ — Data Generation Assumptions and Anomalies

## 1. Overview

DeliveryIQ uses synthetic operational data generated in Python using Pandas, NumPy and Faker.

The fictional delivery platform is QuickDrop.

The generator creates nine datasets covering customers, merchants, couriers, orders, deliveries, cancellations, courier availability, customer feedback and city performance.

## 2. Dataset assumptions

| Parameter | Value |
|---|---:|
| Cities | 4 |
| Cities covered | Bangalore, Hyderabad, Chennai, Mumbai |
| Total orders | 5,000 |
| Customers | 800 |
| Merchants | 120 |
| Courier profiles | 500 |
| Data period | 1 January–31 March 2026 |
| Random seed for NumPy | 42 |

The customer and merchant populations are distributed across the four cities in a round-robin pattern. Orders are assigned a randomly selected city.

## 3. Cancellation assumptions

The generator uses different cancellation probabilities:

- Bangalore: 18%
- Hyderabad: 10%
- Chennai: 10%
- Mumbai: 10%

Cancellation reasons are randomly selected from:

- Customer changed mind
- Merchant unavailable
- Courier unavailable
- Payment issue
- Long waiting time

The cancellation initiator is randomly selected from Customer, Merchant and System.

## 4. Merchant preparation assumptions

Merchant baseline preparation times are generated between 8 and 15 minutes.

Actual preparation time is generated using a normal distribution based on the merchant's baseline, with a standard deviation of 2 minutes and a minimum of 4 minutes.

For Bangalore orders during defined peak hours, an additional 8–14 minutes is added.

## 5. Peak-hour definition

Peak hours are defined in the generator as:

- Lunch: 12:00 PM to before 2:00 PM
- Evening: 7:00 PM to before 10:00 PM

## 6. Delivery travel assumptions

Base travel time is randomly generated between 8 and 21 minutes.

For Bangalore peak-hour orders, an additional 3–8 minutes is added.

Courier pickup waiting time is generated between 2 and 11 minutes.

Preparation start time is generated between 0 and 2 minutes after order placement.

## 7. Courier availability assumptions

Courier availability is generated through snapshots every six hours.

Availability probabilities:

- Bangalore during defined peak snapshots: 34%
- All other snapshots: 68%

The snapshot schedule does not capture every peak hour. Because snapshots occur every six hours, only the noon snapshot falls within the defined peak windows.

Therefore, this dataset should be treated as periodic availability observations rather than continuous courier availability monitoring.

## 8. Customer feedback assumptions

Feedback is generated for approximately 45% of completed orders.

Ratings range from 1 to 5, with the following probabilities:

| Rating | Probability |
|---|---:|
| 1 | 4% |
| 2 | 7% |
| 3 | 14% |
| 4 | 30% |
| 5 | 45% |

Feedback text is randomly selected from a small set of predefined comments.

## 9. Reproducibility

NumPy uses random seed 42 to make its generated random sequences reproducible.

Faker is not explicitly seeded in the current generator. Therefore, generated names and company names may differ between executions.

## 10. Known limitations

1. Courier assignment is selected randomly from all courier profiles, rather than restricting couriers to the delivery city.
2. Customer selection is global, so a customer's registered city may differ from the order city.
3. Courier availability observations are not directly linked to courier assignment or delivery events.
4. Six-hour availability snapshots do not fully represent lunch and evening peak periods.
5. The generator does not explicitly enforce an SLA threshold when creating delivery records.
6. Feedback comments and cancellation reasons are randomly sampled, so they should not automatically be interpreted as verified root causes.
7. The current generator creates nine datasets, while the original role description refers to eight CSV datasets.

## 11. Important interpretation note

The generator deliberately introduces Bangalore-related operational patterns. These are synthetic demonstration assumptions, not findings about a real delivery company.

All operational conclusions must be verified through analysis of the generated records.

The SLA threshold and the exact definition of delivery time must be confirmed against the approved QuickDrop business policy before calculating SLA breach rates.

