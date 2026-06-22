# Data Product Schema Contracts

## Orders Contract
The `orders_silver` contract requires `order_id`, `customer_id`, `order_ts`, `order_status`, `gross_amount`, and `currency_code`.

`order_status` accepts `CREATED`, `PAID`, `FULFILLED`, `CANCELLED`, and `REFUNDED`. New statuses require approval from the domain owner and analytics engineering.

## Customer Contract
The `customer_360_gold` contract requires stable `customer_id`, normalized email, country ISO-2 code, and consent flags.

## Breaking Change Policy
Dropping a field, changing a field type, or changing semantic meaning is a breaking change. Breaking changes require a migration plan, downstream owner sign-off, and a two-release deprecation window.
