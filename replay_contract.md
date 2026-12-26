# Replay Contract

## Required Fields

| Field | Data Type | Nullable |
|---|---|---|
| order_id | Text | No |
| event_date | Date | No |
| event_type | Text | No |
| estimated_delivery_date | Date | Yes |
| receipt_date | Date | No |

## Event Rules

1. Each accepted order must have one handoff event.
2. Delivery events require a recorded customer delivery date
   within the replay window.
3. Handoff events must include the estimated delivery date.
4. Delivery events must leave the estimated delivery date blank.
5. Event dates represent when events occurred.
6. Receipt dates determine when events become available
   for monitoring.

## Replay Window

- Start date: 2018-02-01
- End date: 2018-03-31
- Total replay days: 59
- File format: CSV
- Partitioning: Daily by receipt date

## Data Handling

- Generate separate replay files for fictional and Olist events.
- Create one CSV file per receipt date.
- Use YYYY-MM-DD.csv as the filename format.
- Generate header-only files for dates without events.
- Sort events by order ID and event date before writing.
- Generate a separate manifest for each dataset.
- Record expected filenames and event counts in each manifest.

## Receipt Date Assumptions

The Olist dataset does not provide separate reporting
timestamps. Receipt dates are assumed to match event dates.

The fictional dataset includes delayed delivery confirmations
to test late-arriving events and prevent future information
from affecting historical monitoring decisions.

## Validation Results

| Metric | Fictional | Olist |
|---|---:|---:|
| Daily files | 59 | 59 |
| Handoff events | 3 | 6,605 |
| Delivery events | 2 | 6,305 |
| Expected events | 5 | 12,910 |
| Actual events | 5 | 12,910 |
| Missing files | 0 | 0 |
| Mismatched files | 0 | 0 |

## Validation Findings

- All expected daily files were accounted for.
- Actual event counts matched their corresponding manifests.
- Missing zero-event files were detected during simulated testing.
- Incorrect daily event counts were detected despite unchanged
  aggregate event counts.
- Repeated generation produced consistent outputs.

## Limitations

- Olist receipt dates rely on same-day reporting assumptions.
- Validation currently checks file completeness and event counts.
- Individual event contents require additional validation.