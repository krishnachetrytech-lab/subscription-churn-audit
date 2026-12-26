from pathlib import Path
import sqlite3
import pandas as pd

Path("outputs").mkdir(exist_ok=True)
raw = pd.read_csv("data/subscriptions_raw.csv", parse_dates=["invoice_date"])

# 1. Quarantine impossible dates
valid_dates = raw["invoice_date"].between("2024-01-01", "2027-01-01")
quarantined = raw[~valid_dates].copy()
df = raw[valid_dates].copy()

# 2. Deduplicate exact/retry charges per (user_id, tenure_month, status)
df = df.sort_values(["user_id", "tenure_month", "invoice_date"])
dup_mask = df.duplicated(subset=["user_id", "tenure_month", "status"], keep="first")
print(f"Quarantined bad dates: {len(quarantined)} | Duplicate retries dropped: {dup_mask.sum()}")

clean = df[~dup_mask].copy()
clean["cohort_month"] = (
    clean.groupby("user_id")["invoice_date"].transform("min").dt.to_period("M").astype(str)
)
clean["net_revenue"] = clean["amount"].where(clean["status"].isin(["paid", "refund"]), 0.0)
clean.to_csv("data/subscriptions_clean.csv", index=False)

conn = sqlite3.connect("outputs/churn.db")
clean.to_sql("subscriptions_clean", conn, if_exists="replace", index=False)
conn.close()
