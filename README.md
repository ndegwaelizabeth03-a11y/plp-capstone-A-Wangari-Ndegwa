# Retail Performance and Customer Value (PLP Capstone, Track A)

## Business problem
**Stakeholder:** Head of Marketing at a UK online retailer.
**Decision:** which customer segment and market receive the next promotion budget.

Analytical questions:
1. How is net revenue changing over time?
2. Which products drive revenue?
3. Which markets are large enough to target?
4. Which customers are most valuable, and which are at risk?
5. Do UK and non-UK customers differ in order value?

**Success criteria:** every question answered with evidence; one recommended segment and market with a measurable test plan; all numbers reproducible from this repository.

## Key findings
- **Recommendation:** Focus the next promotion on Loyal customers, protect Champions, and pilot Germany as the first overseas market.
- Net revenue GBP 18.93M from 39,516 orders; average order value GBP 497.
- Strong September to November peak; 12 months to November 2011 changed +1.9% year on year.
- 1,188 Champions produce 70.7% of identified-customer revenue.
- Germany has the most identified overseas customers (107); the Netherlands earns the most overseas among countries with at least 10 identified customers.
- Non-UK customers have a higher median average order (GBP 386 vs 270; Mann-Whitney p < 0.001).

Details: [executive summary](reports/executive_summary.pdf), [slides](reports/slides.pdf).

## Data
Chen, D. Online Retail II, UCI Machine Learning Repository, https://doi.org/10.24432/C5CG6D. Licence CC BY 4.0. Accessed 8 December 2026. See [data notes and ethics statement](data/README.md).

## Tools
Python, NumPy, pandas, SciPy, Matplotlib, SQLite, Jupyter, Looker Studio, Excel.

## Repository structure
    data/        raw data, source notes, ethics statement
    src/         cleaning function and analysis helpers
    notebooks/   01 cleaning, 02 EDA, 03 analysis
    sql/         commented queries
    reports/     summary, visuals, slides, Excel table

## How to run
    pip install -r requirements.txt
The data is in `data/`. From the repository root:

    jupyter nbconvert --to notebook --execute --inplace notebooks/01_cleaning.ipynb
    jupyter nbconvert --to notebook --execute --inplace notebooks/02_eda.ipynb
    jupyter nbconvert --to notebook --execute --inplace notebooks/03_analysis.ipynb

## Dashboard
![Dashboard](reports/dashboard.png)

Live dashboard: https://datastudio.google.com/reporting/fc751643-3991-4912-8e57-3652034469e0/page/qIEFG


## Author
**Wangari Ndegwa**
- GitHub: https://github.com/ndegwaelizabeth03-a11y
