# Data Quality Rules

## Orders Rules
Rules for `orders_silver` run before publish. The pipeline blocks on high-severity checks.

- `order_id` must be unique.
- `customer_id` cannot be null.
- `gross_amount` must be greater than or equal to zero.
- `currency_code` must be a valid ISO currency.
- `order_ts` must not be more than 10 minutes in the future.

## Freshness Rules
Bronze partitions are expected every 15 minutes. Silver freshness SLA is 45 minutes. Gold freshness SLA is 90 minutes.

## Incident Thresholds
If duplicate `order_id` count exceeds 0.1 percent, block publish and alert Data Platform. If null `customer_id` exceeds 0.5 percent, quarantine affected records and notify the source team.
