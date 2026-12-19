# Source Manifest

## Dataset Information

- Dataset: Brazilian E-Commerce Public Dataset by Olist
- Source: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
- Filename: olist_orders_dataset.csv
- Acquisition date: 2026-12-18
- SHA-256: 8df58ef3d2d7e9944010f7beecd9b75367f5588ec6e3c91cec19ae3345ef9ecf

## Data Profile

| Metric | Count |
|---|---:|
| Total records | 99,441 |
| Unique order IDs | 99,441 |
| Duplicate order IDs | 0 |
| Missing carrier dates | 1,783 |
| Missing customer delivery dates | 2,965 |
| Missing estimated delivery dates | 0 |

## Verified Example Order

- Order ID: fbf9ac61453ac646ce8ad9783d7d0af6
- Order placed: 2018-02-20
- Carrier handoff: 2018-02-26
- Estimated delivery: 2018-03-12
- Actual delivery: 2018-03-21
- Delivery delay: 9 calendar days

This record serves as a reference case for verifying overdue 
parcel detection and delivery resolution.

## Data Validation Results

| Classification | Records |
|---|---:|
| Accepted | 6,605 |
| Rejected | 23 |
| Out of scope - Missing carrier handoff | 1,783 |
| Out of scope - Outside February | 91,030 |
| Exact duplicates | 0 |
| Total | 99,441 |

## Validation Findings

- All 99,441 source records were accounted for.
- No exact duplicates or conflicting order IDs were found.
- 23 records were rejected because their customer delivery 
  timestamps occurred before carrier handoff.
- 6,605 valid orders were selected for the February 2018 cohort.
- Original source values and rejection reasons were preserved
  through the validation workflow.

## Monitoring Scope

The pipeline monitors valid orders handed over to couriers
from February 1 to February 28, 2018, with daily observations 
through March 31, 2018.