# Data

- **Source:** Chen, D. Online Retail II. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D
- **Page:** https://archive.ics.uci.edu/dataset/502/online+retail+ii
- **Licence:** CC BY 4.0
- **Date accessed:** 8 December 2026

## Download
The raw file is included as `data/online_retail_II.xlsx` (source and licence above). It can also be downloaded from the page above.

## Grain and fields
| Table | One row per | Fields |
|---|---|---|
| sales | invoice line | invoice, stockcode, customer_id, country, invoicedate, quantity, price, revenue, is_cancelled |
| products | stock code | stockcode, description |
| customers | pseudonymised customer | customer_id, country |

## Ethics and Privacy Statement
Applies the principles of Section 3.23 and the Kenya Data Protection Act, 2019.

### Personal and sensitive fields
| Field | Risk | Treatment |
|---|---|---|
| Customer ID | Indirect identifier | Replaced with a salted SHA-256 key |
| Invoice number | Links the lines of one purchase | Used for analysis; not in dashboard or Excel exports |
| Country, invoice date, items bought | Could identify someone when combined | Aggregated in the dashboard and Excel exports |

The source columns contain no names, phone numbers, ID numbers or addresses, and no field recording health, ethnicity, religion, biometrics or age.

### Principles applied
- **Lawful, fair and transparent:** a public dataset used under CC BY 4.0, with the source credited.
- **Purpose limitation:** used only for this educational analysis, not to contact or make decisions about individuals.
- **Data minimisation:** all eight source columns are used: seven for analysis or cleaning, and Customer ID only as a pseudonymous key.
- **Accuracy:** quality is audited and every cleaning step is logged.
- **Storage limitation:** delete the local database and salt once assessment is complete. The public source file stays in the repository for reproducibility.
- **Security:** the raw file is a public CC BY 4.0 dataset and is included for reproducibility. The database and salt are excluded from GitHub. A private customer file would never be committed.

### Pseudonymisation
The salt is read from `CAPSTONE_SALT` or an untracked file, `data/.salt`. Key values differ between users, but results do not depend on them. This is pseudonymisation, not anonymisation: the source file is public, so purchases could be matched back to the original IDs.

### Published outputs
- Dashboard and Excel exports contain no customer IDs, keys or customer-level rows.
- Countries with fewer than 10 identified customers are grouped as "Other".
- A month and market cell with fewer than 5 identified customers is moved to "Other", and suppressed if still under 5. Dashboard totals can therefore be slightly lower than the notebook KPIs.
- In the dashboard export, a product, month and market cell with fewer than 5 identified customers is moved to "Other products", and suppressed if still under 5.
- Cohort retention cells with 1 to 4 customers are blank.

These measures make identification from the published summaries unlikely, but cannot rule it out. Notebook charts that plot individual orders show no identifiers. Review all outputs before publishing.
