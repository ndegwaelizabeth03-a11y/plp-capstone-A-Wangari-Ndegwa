"""RFM segmentation and cohort retention (Section 5.8)."""
import numpy as np
import pandas as pd


def rfm(df):
    """Return (segment summary, customer-level RFM table). Identified customers only."""
    known = df.dropna(subset=["customer_id"])
    b = known[known.is_cancelled == 0]
    r = b.groupby("customer_id").agg(last=("invoicedate", "max"), frequency=("invoice", "nunique"))
    r["recency"] = (df.invoicedate.max() + pd.Timedelta(days=1) - r["last"]).dt.days
    r["monetary"] = known.groupby("customer_id").revenue.sum()
    r = r[r.monetary > 0].copy()
    # Quartiles scored 1-4. Ranking first avoids duplicate bin edges.
    r = r.sort_values(["last", "frequency", "monetary"])
    score = lambda s, labels: pd.qcut(s.rank(method="first"), 4, labels=labels).astype(int)
    r["R"] = score(r.recency, [4, 3, 2, 1])
    r["F"] = score(r.frequency, [1, 2, 3, 4])
    r["M"] = score(r.monetary, [1, 2, 3, 4])
    r["score"] = r.R + r.F + r.M
    r["segment"] = pd.cut(r.score, bins=[2, 5, 8, 10, 12],
                          labels=["At risk", "Needs attention", "Loyal", "Champions"]).astype(str)
    seg = r.groupby("segment").agg(customers=("monetary", "size"), net_revenue=("monetary", "sum"),
                                   median_recency_days=("recency", "median"),
                                   median_orders=("frequency", "median")).sort_values("net_revenue", ascending=False)
    seg["revenue_share_pct"] = (100 * seg.net_revenue / seg.net_revenue.sum()).round(1)
    return seg, r


def cohort_retention(df):
    """Percent of each first-purchase-month cohort still buying; groups under 5 are blank."""
    t = df[(df.is_cancelled == 0) & df.customer_id.notna()].copy()
    end = df.invoicedate.max()
    if not end.is_month_end:
        t = t[t.invoicedate < end.normalize().replace(day=1)]
    t["month"] = t.invoicedate.dt.to_period("M")
    t["cohort"] = t.groupby("customer_id").month.transform("min")
    t["months_since"] = (t.month - t.cohort).apply(lambda x: x.n)
    counts = t.groupby(["cohort", "months_since"]).customer_id.nunique().unstack()
    latest = t.month.max()  # zero where observed with no buyers; blank where not yet happened
    for c in counts.index:
        for k in counts.columns:
            if (latest - c).n >= k and pd.isna(counts.loc[c, k]):
                counts.loc[c, k] = 0
    return counts.mask((counts > 0) & (counts < 5)).div(counts[0], axis=0) * 100
