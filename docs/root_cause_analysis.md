# DeliveryIQ — Root Cause Analysis Report

## 1. Objective

Investigate why Bangalore has a higher order cancellation rate than Chennai, Hyderabad and Mumbai using the generated QuickDrop operational datasets.

## 2. Overall Findings

Bangalore has the highest cancellation rate at **18.57%**, compared with the other three cities.

| City | Total Orders | Cancelled Orders | Cancellation Rate |
|---|---:|---:|---:|
| Bangalore | 1,244 | 231 | 18.57% |
| Chennai | 1,267 | 123 | 9.71% |
| Hyderabad | 1,259 | 103 | 8.18% |
| Mumbai | 1,230 | 120 | 9.76% |

Total cancellations across all cities: 577.

Overall cancellation rate: 11.54%.

## 3. Bangalore Cancellation Reason Analysis

| Cancellation Reason | Count | Percentage |
|---|---:|---:|
| Customer changed mind | 58 | 25.1% |
| Payment issue | 51 | 22.1% |
| Merchant unavailable | 44 | 19.0% |
| Long waiting time | 42 | 18.2% |
| Courier unavailable | 36 | 15.6% |

Customer changed mind is the most frequently recorded cancellation reason in Bangalore.

## 4. Delivery Performance Analysis

| City | Average Delivery Time | Average Preparation Time |
|---|---:|---:|
| Bangalore | 36.57 min | 13.34 min |
| Chennai | 32.85 min | 10.74 min |
| Hyderabad | 32.83 min | 10.80 min |
| Mumbai | 33.18 min | 11.24 min |

Bangalore has the highest average delivery and preparation times.

## 5. Potential Contributing Factors

The data identifies several areas requiring operational investigation:

1. Customer-related cancellations: Customer changed mind is the most common recorded reason in Bangalore.
2. Payment issues: Payment-related cancellations account for 51 orders.
3. Merchant availability: 44 cancellations are associated with merchant unavailability.
4. Longer preparation time: Bangalore has the highest average preparation time.
5. Longer delivery time: Bangalore has the highest average total delivery time.

These are observed patterns and potential investigation areas, not proven causal relationships.

## 6. Recommendations

- Investigate payment failures and checkout experience.
- Review merchant availability and order acceptance processes.
- Examine preparation delays during peak periods.
- Review courier availability and allocation processes.
- Monitor city-wise cancellation rates regularly.

## 7. Limitations

- The dataset is synthetic and generated for the capstone project.
- Cancellation reason counts do not establish the underlying cause of cancellations.
- Delivery-time calculations cover completed orders only.
- The analysis does not establish a causal relationship between preparation time and cancellations.
- Further investigation using order-level timestamps and operational records is required.

## 8. Conclusion

Bangalore has the highest cancellation rate at 18.57%, almost twice the rate observed in the other cities.

Customer changes of mind, payment issues and merchant unavailability are its three most frequent recorded cancellation reasons.

Bangalore also has the highest average preparation and delivery times. These findings identify useful areas for further operational investigation.

**Prepared by:** Data Analyst & Data Engineering Team Member  
**Project:** DeliveryIQ — AI-Powered Delivery Operations Intelligence Assistant