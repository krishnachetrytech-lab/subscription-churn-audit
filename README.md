@'
# Cohort Retention & Subscription Churn Audit

![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)
![SQL SQLite](https://img.shields.io/badge/SQL-SQLite-003B57)
![Data Analytics Portfolio](https://img.shields.io/badge/Portfolio-Data%20Analytics-2ea44f)
![License MIT](https://img.shields.io/badge/License-MIT-yellow)

End-to-end billing reconciliation, cohort retention, and revenue-leakage audit built to demonstrate production-minded data quality checks and lifecycle analytics.

- **Author:** Krishna Chetry
- **Role Focus:** Data Analyst / Analytics Engineering Intern
- **Stack:** Python (`pandas`, `numpy`, `matplotlib`), SQLite, SQL (CTEs & Aggregations)
- **Dataset:** Reproducible synthetic billing log (`3,959` raw events across `starter`, `pro`, and `team` plans)
- **Companion Project:** [Multi-Channel Conversion & Funnel Leak Audit](https://github.com/krishnachetrytech-lab/Data_analyst_Project)

---

## 🚀 Quick Access — Pipeline Modules

Each stage of the audit is modularized so data generation, cleaning, SQL analysis, and visualization can be run independently:

| Stage | File | Focus | Output |
| :--- | :--- | :--- | :--- |
| **1. Data Generation** | `01_make_subscriptions.py` | Synthetic billing logs with promos, refunds, retry duplicates & bad dates | `data/subscriptions_raw.csv` |
| **2. Reconciliation** | `02_clean_and_reconcile.py` | Date quarantine, retry deduplication, cohort & net-revenue calculation | `data/subscriptions_clean.csv`, `outputs/churn.db` |
| **3. Cohort SQL** | `03_cohorts_and_churn.sql` | CTE-based retention curves, gross vs. net revenue & refund leakage | `outputs/cohort_summary.csv` |
| **4. Impact & Chart** | `04_churn_impact.py` | Plan retention visualization & -3pp churn sensitivity estimate | `outputs/churn_summary.png` |

---

## 📊 Key Findings & Data Quality Summary

Before computing retention or recurring revenue metrics, the pipeline audits and reconciles raw billing telemetry:

| Audit Metric | Count / Value |
| :--- | :--- |
| Raw billing events generated | `3,959` rows |
| Quarantined impossible dates (`1970-01-01`) | `5` rows |
| Duplicate retry charges dropped | `70` rows |
| Plans modeled | `starter` (€19/mo), `pro` (€49/mo), `team` (€99/mo) |

![Retention by Plan](outputs/churn_summary.png)

---

## ⚙️ How to Run Locally

```powershell
# 1. Generate raw billing data
python 01_make_subscriptions.py

# 2. Clean, quarantine bad dates, deduplicate retries, and load SQLite
python 02_clean_and_reconcile.py

# 3. Execute cohort retention & revenue-leakage SQL query
python -c "import sqlite3, pandas as pd; conn = sqlite3.connect('outputs/churn.db'); df = pd.read_sql(open('03_cohorts_and_churn.sql').read(), conn); df.to_csv('outputs/cohort_summary.csv', index=False); conn.close()"

# 4. Generate retention curve & sensitivity chart
python 04_churn_impact.py
