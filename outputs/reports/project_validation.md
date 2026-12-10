# Project Validation Report

Total checks: 12
Passed: 12
Failed: 0

| Check | Status | Details |
|---|---|---|
| Required project files exist | PASS | 42 files found |
| Expected figures exist | PASS | 15 figures found |
| Expected reports exist | PASS | all reports found |
| Notebooks are valid and non-empty | PASS | 5 notebooks valid |
| Cleaned dataset validation | PASS | row count is 25000: 25000; column count is 27: 27; no missing values: 0; unique Order_ID count is 25000: 25000; date range is 2021-2025: 2021-01-01 to 2025-12-31; revenue formula consistent: max diff < 0.01 |
| Monthly demand and inventory files valid | PASS | monthly: rows=60; inventory: rows=975; statuses=5 |
| MySQL table counts | PASS | counts={'states': 15, 'vehicles': 65, 'sales_transactions': 25000, 'inventory': 975}; expected={'states': 15, 'vehicles': 65, 'sales_transactions': 25000, 'inventory': 975} |
| Database revenue matches cleaned CSV | PASS | db_revenue=16,071,186,587.00 |
| Database inventory stock matches snapshot | PASS | db_stock=3714 |
| Model bundle loads correctly | PASS | model_name=Linear Regression |
| Forecast metadata is consistent | PASS | best_model=Linear Regression |
| Overall future forecast has 6 rows | PASS | rows=6 |