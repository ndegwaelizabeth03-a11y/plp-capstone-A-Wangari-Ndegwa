"""Loading, KPI and time-series helpers (Section 4.8)."""
import sqlite3
import pandas as pd


def load(db="../data/retail.db"):
    """Return (connection, all lines, sales lines, one row per order)."""
    con = sqlite3.connect(db)
    df = pd.read_sql("SELECT * FROM sales", con, parse_dates=["invoicedate"])
    buys = df[df.is_cancelled == 0]
    orders = buys.groupby(["invoice", "country"]).agg(
        value=("revenue", "sum"), lines=("stockcode", "size"), units=("quantity", "sum")).reset_index()
    return con, df, buys, orders


def scorecard(df, buys):
    """KPI table with a precise definition for each measure."""
    gross, n = buys.revenue.sum(), buys.invoice.nunique()
    per_cust = buys.dropna(subset=["customer_id"]).groupby("customer_id").invoice.nunique()
    return pd.DataFrame([
        ("Net revenue (GBP)", df.revenue.sum(), "Sales minus cancellations, product lines only"),
        ("Orders", n, "Distinct non-cancelled invoices"),
        ("Average order value (GBP)", gross / n, "Gross sales / orders"),
        ("Cancelled value rate (%)", -100 * df[df.is_cancelled == 1].revenue.sum() / gross,
         "Cancelled value / gross sales"),
        ("Repeat customer rate (%)", 100 * (per_cust > 1).mean(),
         "Identified customers with 2+ orders / identified buyers"),
        ("Revenue without customer ID (%)", 100 * df[df.customer_id.isna()].revenue.sum() / df.revenue.sum(),
         "Net revenue with no ID / net revenue"),
    ], columns=["kpi", "value", "definition"]).round(2)


def time_series(df):
    """Complete months (with MoM and YoY growth) and complete weeks only."""
    daily = df.set_index("invoicedate").revenue
    first, last = df.invoicedate.min().normalize(), df.invoicedate.max().normalize()
    monthly = daily.resample("MS").sum()
    monthly = monthly[(monthly.index >= first) & (monthly.index + pd.offsets.MonthEnd(0) <= last)]
    trend = pd.DataFrame({"net_revenue": monthly, "mom_pct": monthly.pct_change() * 100,
                          "yoy_pct": monthly.pct_change(12) * 100})
    weekly = daily.resample("W").sum()
    weekly = weekly[(weekly.index - pd.Timedelta(days=6) >= first) & (weekly.index <= last)]
    return trend, weekly
