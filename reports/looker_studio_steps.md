# Looker Studio build (Lab 4.7)
1. Import `reports/dashboard_data.csv` and `reports/market_totals.csv` into two Google Sheets (File, Import).
2. In lookerstudio.google.com: Blank report, add both sheets. In the first set order_date = Date; revenue, gross_sales, order_count = Number.
3. Scorecards: SUM(revenue); SUM(order_count); average order value = SUM(gross_sales)/SUM(order_count).
4. Time series: order_date (Month) by revenue, chart filter complete_month equals Yes.
5. Product bar chart from the first sheet, excluding "Other products".
6. Market bar chart from market_totals (net_revenue by market), excluding United Kingdom and Other. Title it "Netherlands and Germany lead overseas (all dates)". The controls do not filter it.
7. Controls: date range, drop-down for market, drop-down for product.
8. Colours #8E0000 and #0BA184, insight titles, source box: "Source: Chen, D., Online Retail II, UCI, CC BY 4.0. GBP. Small groups suppressed or grouped."
9. Share, Manage access, "Anyone with the link can view". Copy the link into README.md.
