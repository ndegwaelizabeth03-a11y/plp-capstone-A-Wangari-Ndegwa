"""Six-dimension data-quality audit."""
import pandas as pd


def quality_audit(raw):
    """Return a table of audit checks grouped by quality dimension."""
    d = raw.rename(columns=lambda c: c.strip().lower().replace(" ", "_"))
    inv = d.invoice.astype(str)
    code = d.stockcode.astype(str).str.upper().str.strip()
    last = pd.to_datetime(d.invoicedate).max()
    return pd.DataFrame([
        ("Completeness", "rows missing customer_id", d.customer_id.isna().sum()),
        ("Completeness", "rows missing description", d.description.isna().sum()),
        ("Uniqueness", "exact duplicate rows", d.duplicated().sum()),
        ("Validity", "price zero or below", (d.price <= 0).sum()),
        ("Validity", "non-product stock codes", (~code.str.match(r"^\d{5}")).sum()),
        ("Accuracy", "negative quantity without cancellation",
         ((d.quantity < 0) & ~inv.str.startswith("C")).sum()),
        ("Accuracy", "quantity beyond +/-10,000 (review)", (d.quantity.abs() > 10000).sum()),
        ("Consistency", "stock codes with several descriptions",
         (d.groupby(code).description.nunique() > 1).sum()),
        ("Timeliness", "days from last record to today", (pd.Timestamp.today() - last).days),
    ], columns=["dimension", "check", "result"])
