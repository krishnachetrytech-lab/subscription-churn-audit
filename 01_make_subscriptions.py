from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
Path("data").mkdir(exist_ok=True)

n_users = 1200
plans = {
    "starter": (19.0, 0.34),
    "pro": (49.0, 0.22),
    "team": (99.0, 0.15),
}
channels = ["organic_search", "paid_social", "email", "direct"]

start_dates = pd.to_datetime("2025-01-01") + pd.to_timedelta(
    rng.integers(0, 270, size=n_users), unit="D"
)

rows = []
for i in range(n_users):
    user_id = f"U{i+1:04d}"
    plan = rng.choice(list(plans.keys()), p=[0.55, 0.30, 0.15])
    price, monthly_churn = plans[plan]
    promo = bool(rng.random() < 0.25)
    channel = rng.choice(channels, p=[0.35, 0.28, 0.20, 0.17])
    cohort_month = start_dates[i].to_period("M").to_timestamp()

    # Simulate up to 6 billing periods (Month 0..5)
    active = True
    for m in range(6):
        inv_date = cohort_month + pd.DateOffset(months=m)
        amount = price * (0.70 if (promo and m == 0) else 1.0)
        rows.append([f"{user_id}-M{m}", user_id, plan, channel, promo, inv_date, m, round(amount, 2), "paid"])

        # Occasional refund/chargeback
        if rng.random() < 0.04:
            rows.append([f"{user_id}-R{m}", user_id, plan, channel, promo, inv_date + pd.Timedelta(days=2), m, round(-amount, 2), "refund"])

        # Duplicate retry bug on ~2% of invoices
        if rng.random() < 0.02:
            rows.append([f"{user_id}-M{m}-DUP", user_id, plan, channel, promo, inv_date + pd.Timedelta(seconds=3), m, round(amount, 2), "paid"])

        churn_prob = monthly_churn * (1.25 if promo else 1.0)
        if rng.random() < churn_prob:
            active = False
            break

df = pd.DataFrame(
    rows,
    columns=["invoice_id", "user_id", "plan", "channel", "promo_used", "invoice_date", "tenure_month", "amount", "status"],
)
# Inject 5 out-of-order/bad invoice dates
bad_idx = rng.choice(df.index, size=5, replace=False)
df.loc[bad_idx, "invoice_date"] = pd.Timestamp("1970-01-01")
df.to_csv("data/subscriptions_raw.csv", index=False)
print(f"Wrote {len(df)} rows to data/subscriptions_raw.csv")
