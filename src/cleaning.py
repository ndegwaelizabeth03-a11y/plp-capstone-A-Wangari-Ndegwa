"""Reusable cleaning for Online Retail II."""
import hashlib
import os
import secrets
from pathlib import Path

import pandas as pd

SALT_FILE = Path(__file__).resolve().parents[1] / "data" / ".salt"


def get_salt():
    """Secret salt from CAPSTONE_SALT or an untracked local file (created if absent)."""
    if os.getenv("CAPSTONE_SALT"):
        return os.environ["CAPSTONE_SALT"]
    if not SALT_FILE.exists():
        SALT_FILE.write_text(secrets.token_hex(16))
    return SALT_FILE.read_text().strip()


def pseudonymise(value, salt):
    """Salted SHA-256 key for an identifier (Section 3.23)."""
    return hashlib.sha256((salt + value).encode()).hexdigest()[:16]


def clean_retail(raw):
    """Return (clean_data, cleaning_log). The input is not modified."""
    log = []

    def record(step, before, after, reason):
        log.append({"step": step, "rows_before": before, "rows_after": after,
                    "rows_removed": before - after, "reason": reason})

    def keep(d, mask, step, reason):
        out = d[mask].copy()
        record(step, len(d), len(out), reason)
        return out

    df = raw.rename(columns=lambda c: c.strip().lower().replace(" ", "_"))
    df = keep(df, ~df.duplicated(), "remove exact duplicates",
              "Repeated records inflate revenue; some may be genuine repeat lines")
    df["invoice"] = df["invoice"].astype(str).str.strip()
    df["stockcode"] = df["stockcode"].astype(str).str.upper().str.strip()
    df["description"] = df["description"].astype("string").str.strip()
    df["country"] = df["country"].str.strip()
    df["invoicedate"] = pd.to_datetime(df["invoicedate"])
    df["is_cancelled"] = df["invoice"].str.startswith("C").astype(int)
    record("standardise text and types", len(df), len(df), "Consistent keys and dates")

    # Pseudonymise customer IDs; missing IDs stay missing
    salt = get_salt()
    keys = {v: pseudonymise(str(int(v)), salt) for v in df["customer_id"].dropna().unique()}
    df["customer_id"] = df["customer_id"].map(keys)
    record("pseudonymise customer IDs", len(df), len(df), "Do not publish source identifiers")

    df = keep(df, df["stockcode"].str.match(r"^\d{5}"), "keep product codes",
              "Postage, fees and manual adjustments are not products")
    df = keep(df, df["price"] > 0, "price above zero", "Zero or negative price is not a sale")
    df = keep(df, (df["is_cancelled"] == 1) | (df["quantity"] > 0), "valid quantity",
              "Non-positive quantity without a cancellation is a stock adjustment")
    df["revenue"] = df["quantity"] * df["price"]
    return df.reset_index(drop=True), pd.DataFrame(log)


def to_sqlite(df, path="../data/retail.db"):
    """Load the clean data as three tables: sales, products, customers."""
    import sqlite3
    mode = lambda s: s.mode().iat[0] if s.notna().any() else None
    tables = {
        "sales": df[["invoice", "stockcode", "customer_id", "country", "invoicedate",
                     "quantity", "price", "revenue", "is_cancelled"]],
        "products": df.groupby("stockcode").description.agg(mode).reset_index(),
        "customers": df.dropna(subset=["customer_id"]).groupby("customer_id").country.agg(mode).reset_index(),
    }
    with sqlite3.connect(path) as con:
        for name, table in tables.items():
            table.to_sql(name, con, index=False, if_exists="replace")
            print(name, len(table))
