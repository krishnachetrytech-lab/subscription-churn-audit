# Multi-Channel Conversion & Funnel Leak Audit

![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQL-SQLite-003B57?logo=sqlite&logoColor=white)
![Tableau](https://img.shields.io/badge/BI-Tableau-E97627?logo=tableau&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

An end-to-end event telemetry audit, data reconciliation pipeline, and conversion funnel analysis designed to isolate genuine UX/checkout friction from tracking instrumentation bugs prior to reallocating paid media spend or shipping product changes.

| Attribute | Details |
| :--- | :--- |
| **Author** | Krishna Chetry |
| **Role Focus** | Data Analyst / Analytics Engineering Intern |
| **Tech Stack** | Python (`pandas`, `sqlite3`), SQL (distinct-session aggregations), Tableau |
| **Repository** | [krishnachetrytech-lab/Data_analyst_Project](https://github.com/krishnachetrytech-lab/Data_analyst_Project) |
| **Companion Project** | [Cohort Retention & Subscription Churn Audit](https://github.com/krishnachetrytech-lab/subscription-churn-audit) |

---

## Executive Summary

Before recommending marketing budget shifts or checkout redesigns, this audit validates raw event logs against two common telemetry failures—duplicate retry bursts and payment-redirect attribution loss:

- **Primary Conversion Leak:** After reconciliation, mobile checkout-to-purchase converts at **20.2%** (42 / 208) compared to **65.5%** (93 / 142) on desktop—a **45.3 percentage-point gap**.
- **Instrumentation & Data Quality Fixes:** Flagged and removed rapid duplicate mobile `begin_checkout` retries (≤5s window) and backfilled missing `utm_source` tags on payment-redirect `purchase` events using session-level touchpoint context.
- **Estimated Business Impact:** Closing a conservative **25%** of the mobile checkout-to-purchase gap yields **+23.6 incremental orders** (**~€1,745.83** in estimated recoverable revenue at mobile's **€74.11** AOV).

![Multi-Channel Conversion & Funnel Leak Audit Dashboard](outputs/churn_summary.png)

---

## Architecture & Pipeline Modules

| Stage | Script / Artifact | Responsibility | Output |
| :---: | :--- | :--- | :--- |
| **01** | `01_make_data.py` | Generates reproducible synthetic e-commerce event logs with planted retry and redirect-loss anomalies | Raw event dataset |
| **02** | `02_audit_and_clean.py` | Deduplicates rapid retries (≤5s per session/step) and backfills `NULL` UTMs into `utm_clean` | `events_clean.csv`, `funnel.db` |
| **03** | `03_funnel.sql` | Aggregates distinct-session progression (`view` → `cart` → `checkout` → `purchase`) by device | Cleaned funnel table |
| **04** | `04_roi_calc.py` | Computes conversion rates, AOV, and conservative 25% gap-closure revenue recovery | Lift & sensitivity metrics |
| **05** | `Output/outputs.png` | One-page executive Tableau dashboard summarizing device drop-off and attribution recovery | Visual report export |

---

## Key Metrics — Cleaned Funnel Performance

All metrics below are computed at the **distinct-session grain** after deduplicating retry events and reconciling missing attribution parameters:

| Device | Views | Carts | Checkouts | Purchases | Revenue (€) | Checkout → Buy | AOV (€) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Desktop** | 560 | 256 | 142 | 93 | €6,811.86 | **65.5%** | €73.25 |
| **Mobile** | 940 | 420 | 208 | 42 | €3,112.74 | **20.2%** | €74.11 |

> **Methodology Note:** Using `COUNT(DISTINCT session_id)` instead of `COUNT(*)` prevents repeated front-end clicks or network retries from inflating upper- and mid-funnel counts.

---

## Attribution Audit Snapshot

Raw `purchase` logs contained **7 unattributed (`Null`) orders** caused by payment-gateway redirect parameter loss, alongside `direct` (28), `email` (36), `organic_search` (43), and `paid_social` (21). Backfilling each missing tag from the session's first known touchpoint correctly re-attributes those **7 `Null` purchases back to `paid_social`**, restoring accurate channel ROI reporting.

---

## Reproduction & Local Setup

### Prerequisites
- Python **3.12+**
- `pandas` (SQLite is included in the Python standard library)

### Run the Pipeline
```bash
# 1. Generate synthetic raw event log with planted tracking/UX bugs
python 01_make_data.py

# 2. Audit duplicates & missing UTMs; export events_clean.csv and funnel.db
python 02_audit_and_clean.py

# 3. Execute session-level funnel SQL query against SQLite
python -c "import sqlite3, pandas as pd; conn = sqlite3.connect('funnel.db'); print(pd.read_sql(open('03_funnel.sql').read(), conn)); conn.close()"

# 4. Compute conversion rates, AOV, and 25% gap-closure lift
python 04_roi_calc.py
