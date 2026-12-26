import sqlite3
import matplotlib.pyplot as plt
import pandas as pd

conn = sqlite3.connect("outputs/churn.db")
df = pd.read_sql("SELECT * FROM subscriptions_clean", conn)
conn.close()

# Retention curve by plan (using distinct users per tenure_month)
m0 = df[df["tenure_month"] == 0].groupby("plan")["user_id"].nunique()
curve = (
    df[df["status"] == "paid"]
    .groupby(["plan", "tenure_month"])["user_id"]
    .nunique()
    .reset_index(name="active_users")
)
curve["retention_pct"] = curve.apply(lambda r: 100.0 * r["active_users"] / m0[r["plan"]], axis=1)

# Simple 6-month sensitivity: -3 pp monthly churn on starter plan
starter_mrr = df[(df["plan"] == "starter") & (df["status"] == "paid")]["amount"].mean() or 19.0
starter_m0 = float(m0.get("starter", 0))
conservative_lift_eur = starter_m0 * 0.03 * 3 * starter_mrr

fig, ax = plt.subplots(figsize=(8, 4.5))
for plan, grp in curve.groupby("plan"):
    ax.plot(grp["tenure_month"], grp["retention_pct"], marker="o", label=plan)

ax.set_title(f"Retention by Plan (Est. ~€{conservative_lift_eur:,.0f} lift on -3pp Starter churn)")
ax.set_xlabel("Months Since Signup")
ax.set_ylabel("Active Users (% of Month 0)")
ax.set_ylim(0, 105)
ax.legend()
ax.grid(alpha=0.25)
plt.tight_layout()
plt.savefig("outputs/churn_summary.png", dpi=180)
