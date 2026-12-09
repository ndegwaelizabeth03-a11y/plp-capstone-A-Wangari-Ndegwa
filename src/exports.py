"""Privacy-safe exports (Section 3.23): dashboard data, Excel summary and dashboard image."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

OUT = "../reports/"


def tables(df, results, kpis, seg):
    """Write dashboard_data.csv, segment and market CSVs and stakeholder_summary.xlsx."""
    n = df.groupby("country").customer_id.nunique()
    big = df.country.where(df.country.map(n) >= 10, "Other")  # markets under 10 customers grouped
    end = df.invoicedate.max()
    safe = df.assign(market=big, month=df.invoicedate.dt.strftime("%Y-%m-01"),
                     complete_month=np.where((df.invoicedate.dt.to_period("M") == end.to_period("M"))
                                             & (not end.is_month_end), "No", "Yes"),
                     order_id=df.invoice.where(df.is_cancelled == 0))
    # A month-market cell with under 5 customers joins "Other"; if still under 5 it is suppressed
    cell = safe.groupby(["month", "market"]).customer_id.transform("nunique")
    safe["market"] = safe.market.where(cell >= 5, "Other")
    cell = safe.groupby(["month", "market"]).customer_id.transform("nunique")
    dash = safe[cell >= 5].groupby(["month", "complete_month", "market"]).agg(
        net_revenue=("revenue", "sum"), orders=("order_id", "nunique")).reset_index()
    # Looker Studio export (Lab 4.7): one table so every control filters every chart
    base = safe[cell >= 5].copy()
    names = results["top_products"].set_index("stockcode").description
    base["product"] = base.stockcode.map(names).fillna("Other products")
    keys = ["month", "market", "product"]
    base.loc[base.groupby(keys).customer_id.transform("nunique") < 5, "product"] = "Other products"
    base = base[base.groupby(keys).customer_id.transform("nunique") >= 5].copy()
    sale = base.is_cancelled == 0
    total_lines = safe[safe.is_cancelled == 0].groupby("invoice").size()
    base["order_count"] = np.where(sale, 1 / base.invoice.map(total_lines), 0)  # SUM counts each order once
    base["gross_sales"] = base.revenue.where(sale, 0)
    looker = base.groupby(keys + ["complete_month"])[["revenue", "gross_sales", "order_count"]].sum().reset_index()
    looker.rename(columns={"month": "order_date"}).to_csv(OUT + "dashboard_data.csv", index=False)
    print(f"Revenue covered by dashboard: {100 * looker.revenue.sum() / df.revenue.sum():.1f}%")
    markets = df.assign(market=big).groupby("market").agg(
        net_revenue=("revenue", "sum"), customers=("customer_id", "nunique")).sort_values("net_revenue", ascending=False)
    seg.reset_index().to_csv(OUT + "segment_data.csv", index=False)
    markets.reset_index().to_csv(OUT + "market_totals.csv", index=False)
    sheets = {"Monthly by market": dash, "Market totals": markets.reset_index(),
              "Customer segments": seg.reset_index(), "KPIs": kpis, "Top products": results["top_products"]}
    with pd.ExcelWriter(OUT + "stakeholder_summary.xlsx", engine="openpyxl") as xl:
        for name, t in sheets.items():
            t.to_excel(xl, sheet_name=name, index=False)
            ws = xl.sheets[name]; ws.auto_filter.ref = ws.dimensions; ws.freeze_panes = "A2"
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = 24
    return dash, markets


def dashboard_png(dash, markets, results, seg, kpis):
    """Four-panel summary image in the PLP colours."""
    m = dash[dash.complete_month == "Yes"].groupby("month").net_revenue.sum()
    fig, ax = plt.subplots(2, 2, figsize=(16, 10))
    ax[0, 0].plot(pd.to_datetime(m.index), m.values, marker="o", color="#8E0000"); ax[0, 0].set_ylim(bottom=0)
    ax[0, 0].set_title("Monthly net revenue, complete months (GBP)"); ax[0, 0].tick_params(axis="x", rotation=45)
    t = results["top_products"].iloc[::-1]
    ax[0, 1].barh(t.description.fillna(t.stockcode).str[:32], t.net_revenue, color="#0BA184")
    ax[0, 1].set_title("Top 10 products (GBP)")
    x = markets.drop(index=["United Kingdom", "Other"], errors="ignore").head(10).iloc[::-1]
    ax[1, 0].barh(x.index, x.net_revenue, color="#0BA184"); ax[1, 0].set_title("Markets outside the UK (GBP)")
    ax[1, 1].barh(seg.index[::-1], seg.revenue_share_pct[::-1], color="#0BA184")
    ax[1, 1].set_title("Revenue share by customer segment (%)")
    k = kpis.set_index("kpi").value
    fig.suptitle(f"Net revenue GBP {k.iloc[0]:,.0f}  |  Orders {k.iloc[1]:,.0f}  |  Average order GBP {k.iloc[2]:,.0f}", fontsize=16)
    fig.tight_layout(); fig.savefig(OUT + "dashboard.png", dpi=150); plt.show()
