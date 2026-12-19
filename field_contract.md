# Field Contract

## Required Fields

| Field | Data Type | Nullable |
|---|---|---|
| order_id | Text | No |
| order_delivered_carrier_date | Timestamp | Yes |
| order_delivered_customer_date | Timestamp | Yes |
| order_estimated_delivery_date | Timestamp | No |

## Validation Rules

1. Order IDs must not be null or blank.
2. Missing carrier dates are valid but outside the monitoring scope.
3. Missing customer delivery dates are allowed because delivery 
   may not have been confirmed.
4. Missing estimated delivery dates must be rejected.
5. Nonblank dates must be convertible into valid timestamps.
6. Customer delivery dates earlier than carrier handoff dates 
   must be rejected.
7. Estimated delivery dates earlier than carrier handoff dates 
   are allowed because late shipments can occur.

## Data Handling

- Preserve original source values during validation.
- Record a reason for every rejected record.
- Separate invalid records from valid out-of-scope records.
- Exclude final order status from historical delivery decisions.
- Never modify the original source CSV.