WITH paid_users AS (
    SELECT
        cohort_month,
        plan,
        promo_used,
        tenure_month,
        COUNT(DISTINCT user_id) AS active_users,
        SUM(CASE WHEN status = 'paid' THEN amount ELSE 0 END) AS gross_revenue,
        SUM(amount) AS net_revenue
    FROM subscriptions_clean
    GROUP BY 1, 2, 3, 4
),
cohort_sizes AS (
    SELECT
        cohort_month,
        plan,
        MAX(CASE WHEN tenure_month = 0 THEN active_users END) AS m0_users
    FROM paid_users
    GROUP BY 1, 2
)
SELECT
    p.cohort_month,
    p.plan,
    p.tenure_month,
    p.active_users,
    c.m0_users,
    ROUND(100.0 * p.active_users / NULLIF(c.m0_users, 0), 1) AS retention_pct,
    ROUND(p.gross_revenue, 2) AS gross_revenue,
    ROUND(p.net_revenue, 2) AS net_revenue,
    ROUND(p.gross_revenue - p.net_revenue, 2) AS refund_leakage
FROM paid_users p
JOIN cohort_sizes c
  ON p.cohort_month = c.cohort_month
 AND p.plan = c.plan
ORDER BY 1, 2, 3;
