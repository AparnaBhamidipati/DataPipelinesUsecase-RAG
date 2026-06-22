# Lineage And Ownership

## Orders Lineage
`orders_bronze` lands from the commerce event stream. `orders_silver` standardizes types, deduplicates events, and applies schema contracts. `revenue_gold` aggregates paid and fulfilled orders for finance dashboards.

## Downstream Consumers
Finance BI, executive revenue dashboards, customer analytics, and text-to-SQL assistants consume `revenue_gold`.

## Ownership Matrix
Data Platform owns orchestration and silver quality checks. Commerce Engineering owns event payload changes. Analytics Engineering owns gold model definitions and semantic metrics.
