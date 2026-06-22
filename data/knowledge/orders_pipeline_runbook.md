# Orders Silver Pipeline Runbook

## Ownership
Pipeline `orders_silver_daily` is owned by the Data Platform team. The on-call rotation handles failed Airflow tasks before 10:00 UTC.

## SLA
The silver table `lakehouse.sales.orders_silver` must finish by 07:30 UTC. Gold revenue marts depend on it by 08:15 UTC.

## Common Failure Modes
The most common failures are late bronze partitions, schema drift in `order_status`, null `customer_id`, and duplicate `order_id` records.

## On-Call Procedure
If `orders_silver_daily` fails, check the bronze landing partition first. If the partition is late, pause downstream gold jobs and create an incident note. If schema drift is detected, compare the payload with the schema contract and request producer approval before widening the schema.

## Backfill
Backfills must run with `--replace-partition` for a single business date. Never run a full table overwrite during business hours.
