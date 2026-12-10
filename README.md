[![AutoDemand AI — Vehicle sales, demand and inventory in India, 2021–2025](docs/media/autodemand-poster.png)](https://autodemand-vehicle-dashboard.vercel.app/)

# AutoDemand AI

**[Open the live demo](https://autodemand-vehicle-dashboard.vercel.app/) · [Watch the recorded walkthrough](docs/media/autodemand-walkthrough.mp4)**

AutoDemand AI is a six-page Streamlit dashboard for exploring which vehicles sell, how many units to plan for, and where stock may run short. It follows **25,000 synthetic Indian vehicle orders** from January 2021 through December 2025, with forecasts through June 2026.

[Problem statement](#problem-statement) · [Solution](#solution) · [Architecture](#architecture) · [Application screenshots](#application-screenshots) · [Run locally](#run-locally) · [Model results](#forecasting-methodology) · [Rebuild the pipeline](#rebuild-the-pipeline)

## Problem statement

A vehicle dealer has to make three decisions from records kept at different levels of detail. Sales are recorded per order, purchasing plans use monthly unit demand, and replenishment depends on the stock of a particular model in a particular state. A national revenue ranking alone cannot tell a buyer how many vehicles to order for Odisha.

The distinction matters in this dataset. Two-wheelers account for **67.22% of units** and four-wheelers account for **84.69% of revenue**. A planner prioritizing showroom volume and a manager tracking revenue would draw different conclusions from the same orders. The project lets them choose the appropriate measure, inspect the underlying history, and check stock for a specific location. [Vehicle-type results](outputs/reports/sql/vehicle_type_comparison.csv)

## Solution

| Planning question | How to investigate it | What the app returns |
|---|---|---|
| Which markets drive sales? | Filter by period, region or state. Switch the overview trend between units and revenue, then open **Sales Analysis**. | Monthly trends, year-over-year revenue growth and geographic comparisons for the selection |
| Which vehicles make up that demand? | Open **Vehicle Analysis** and compare category totals with the model rankings. | Units, revenue and average prices that reveal differences in the product mix |
| How much demand should we plan for? | In **Demand Forecasting**, inspect the overall backtest and select a specific vehicle. | Errors for three candidate methods and a six-month unit forecast for the selected series |
| Where should a buyer investigate a shortage? | In **Inventory Analytics**, filter by state and stock status, then inspect an individual vehicle. | Stock on hand, safety stock, reorder point and suggested order quantity for that model–state pair |

**A worked example.** Start in **Inventory Analytics**, select **Odisha** and **Out of Stock**, and find **Royal Enfield Meteor 350**. The December snapshot shows zero units on hand, a reorder point of three and a suggested order of four. The reorder point tells the buyer when to act. The suggested order accounts for both delivery lead time and the next review period. [Inventory calculations](#inventory-methodology)

## Architecture

The project has a batch pipeline that prepares datasets and a Streamlit application that reads them. The public landing page embeds the hosted app. The dashboard can also run locally from the files in this repository.

```mermaid
flowchart TD
    A["Synthetic orders and vehicle catalog"] --> B["Validate, clean and derive sales fields"]
    B --> C["Clean sales CSV"]
    C --> D["Monthly aggregation and forecast backtests"]
    C --> E["Daily demand and simulated stock"]
    C --> F["Optional MySQL reporting database"]
    E --> F
    F --> G["SQL analysis exports"]
    D --> H["Monthly history, evaluation and forecast CSVs"]
    E --> I["Vehicle-by-state inventory snapshot"]
    C --> J["Streamlit dashboard"]
    H --> J
    I --> J
    J --> K["Public demo on the Vercel landing page"]
```

| Component | Responsibility | Implementation |
|---|---|---|
| Data preparation | Generate the catalog and order history, validate IDs, check prices and quantities, and recompute discounted revenue. | [Generator](src/data_generation.py) · [Cleaning](src/data_cleaning.py) · [Data dictionary](data/data_dictionary.md) |
| Forecasting | Aggregate units by month, evaluate three candidates on the last 12 months, refit the winner and export predictions. The app also evaluates the selected vehicle on demand. | [Training pipeline](src/forecasting.py) · [Forecast page](app/forecast_page.py) |
| Inventory | Estimate daily demand for each vehicle–state pair, apply the replenishment rules, and export a dated snapshot. | [Inventory pipeline](src/inventory_analysis.py) · [Snapshot](data/processed/inventory_snapshot_2025_12_31.csv) |
| SQL reporting | Store orders and stock positions in separate tables linked to shared vehicle and state tables. Export named SQL queries for analysis. | [Table definitions](database/create_tables.sql) · [Reporting queries](database/sales_analysis.sql) |
| Application and hosting | Cache the prepared files, route six dashboard views, and apply each page’s filters. The public URL loads a static landing page with the Streamlit app embedded. | [Data loaders](app/common.py) · [Page routing](app/main.py) · [Landing page](landing/index.html) |

**Database credentials are needed only for the MySQL parts of the pipeline.** The public demo and the local quick start read the bundled CSVs. Forecasting reads the full sales history, while the inventory page uses the snapshot dated 31 December 2025.

## Application screenshots

Select any screenshot to open the full 1440 × 950 capture. The recording shows the page transitions and the switch from units to revenue. [Recorded walkthrough](docs/media/autodemand-walkthrough.mp4)

| Market overview | Sales analysis |
|---|---|
| [![Market overview with revenue, units, orders and monthly performance](screenshots/dashboard.png)](screenshots/dashboard.png) | [![Sales analysis showing monthly units, revenue and yearly comparisons](screenshots/sales_analysis.png)](screenshots/sales_analysis.png) |
| Read the four headline metrics, then follow the monthly trend. | Compare changes in sales volume with changes in revenue. |

| Vehicle analysis | Demand forecasting |
|---|---|
| [![Vehicle analysis comparing two-wheeler and four-wheeler categories](screenshots/vehicle_analysis.png)](screenshots/vehicle_analysis.png) | [![Demand forecasting showing the winning model, backtest errors and six-month outlook](screenshots/forecasting.png)](screenshots/forecasting.png) |
| Compare the vehicle categories and brands behind the totals. | Inspect the holdout errors before using the six-month projection. |

| Inventory analytics | Business insights |
|---|---|
| [![Inventory analytics with stock status counts and reorder suggestions](screenshots/inventory.png)](screenshots/inventory.png) | [![Business insights showing the top-selling vehicles, high-revenue brands and demand trends](screenshots/insights.png)](screenshots/insights.png) |
| Identify model–state positions with low or depleted stock. | Review the vehicle rankings alongside revenue and demand trends. |

## Run locally

Use Python 3.12 and open a terminal in the directory containing `requirements.txt`. The repository includes the cleaned data and forecast outputs, so you can start the dashboard immediately after installing the dependencies. MySQL is optional for this path.

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app/main.py --server.address 127.0.0.1
```

**macOS or Linux**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app/main.py --server.address 127.0.0.1
```

Open [the local dashboard](http://127.0.0.1:8501). With the default filters, the overview shows **25,000 orders, 33,134 vehicles sold, 65 vehicle models, and ₹1,607.12 crore in revenue**. Stop the server with Ctrl+C. For the remaining commands, use the project environment's Python interpreter.

## Explore the dashboard

| Page | Try this | What to look for |
|---|---|---|
| [Overview](screenshots/dashboard.png) | Open **Sales filters** to narrow the date range or select a state. Switch **Monthly performance** between units and revenue. | The order count, units, revenue and rankings recalculate for the selected sales. |
| [Sales Analysis](screenshots/sales_analysis.png) | Compare the monthly trend with the yearly comparison table. | The table reports units, revenue in crore and year-over-year revenue growth. |
| [Vehicle Analysis](screenshots/vehicle_analysis.png) | Compare categories, then expand the top models table. | A high-volume model can rank differently when measured by revenue or average price. |
| [Demand Forecasting](screenshots/forecasting.png) | Expand the six-month forecast and select a vehicle model below it. | The overall section reads the saved evaluation. The vehicle section rebuilds its monthly series and evaluates all three methods on demand. |
| [Inventory Analytics](screenshots/inventory.png) | Select **Out of Stock** and inspect the detail table. | Compare each vehicle–state position's available stock, safety stock and suggested order. |
| [Business Insights](screenshots/insights.png) | Compare the top vehicle by units with the top brand by revenue. | The recommendations summarize filtered sales alongside warnings from the inventory snapshot. |

The sales sidebar filters the overview, sales, vehicle and sales-insight sections. Forecasting uses the full sales history. Inventory has separate status, vehicle-type and state controls. These distinctions matter when comparing two pages with a state filter applied.

## What the data shows

| Measure | Result | Interpretation |
|---|---:|---|
| Historical coverage | Jan 2021 – Dec 2025 | Five full calendar years and 60 monthly demand observations |
| Two-wheeler sales | 22,274 units | 67.22% of volume and 15.31% of revenue |
| Four-wheeler sales | 10,860 units | 32.78% of volume and 84.69% of revenue |
| Highest-volume vehicle | Honda Activa 6G | 1,387 units over the full period |
| Highest-revenue brand | Tata Motors | ₹344.14 crore over the full period |
| Highest-revenue state | Maharashtra | ₹180.14 crore over the full period |
| Inventory coverage | 975 positions | 65 vehicle models across 15 states on 31 December 2025 |

One order can contain several units. Revenue is the quantity sold multiplied by the unit price after discount. The underlying CSVs store amounts in rupees. The dashboard expresses large amounts in crore (10 million rupees) and some prices in lakh (100,000 rupees). [Sales totals](outputs/reports/sql/total_sales_summary.csv) · [Vehicle-type comparison](outputs/reports/sql/vehicle_type_comparison.csv) · [Exploratory analysis](outputs/reports/eda_report.md)

## Repository guide

| Location | Contents and use |
|---|---|
| [app](app) | Streamlit entry point, shared CSV loading and filters, and the six page implementations |
| [src](src) | Generation, cleaning, MySQL import, SQL reporting, exploratory analysis, forecasting, inventory and validation scripts |
| [data/raw](data/raw) | Synthetic transaction history and the vehicle catalog |
| [data/processed](data/processed) | Cleaned 27-column transaction table, monthly demand, inventory snapshot and cleaning report |
| [data/sample](data/sample) | 1,000-row sample for inspecting transaction fields |
| [database](database) | MySQL schema, table DDL and named reporting queries |
| [notebooks](notebooks) | Five guided analyses covering data understanding, cleaning, exploration, sales and forecasting |
| [models](models) | Serialized overall model and human-readable training metadata |
| [outputs/figures](outputs/figures) | 15 exported charts covering sales, forecasting and stock |
| [outputs/reports](outputs/reports) | Evaluation tables, six-month forecasts, SQL exports and project validation |
| [docs/media](docs/media) and [screenshots](screenshots) | README poster, recorded walkthrough and one screenshot per page |
| [tests](tests) | Streamlit navigation and data checks runnable without MySQL |

## Data workflow

1. **Generate.** A seeded generator creates the vehicle catalog and transactions, assigns order IDs, and extracts a sample. Each transaction records the model, geography, date, price, discount and quantity.
2. **Clean.** The cleaning script checks missing values, duplicates, invalid quantities and prices, vehicle attributes and revenue arithmetic. It derives fields used for grouping by month, quarter and year. [Data dictionary](data/data_dictionary.md) · [Cleaning report](data/processed/cleaning_report.md)
3. **Analyze.** The exploratory script calculates rankings and trends from cleaned CSVs. The database import creates dimension tables for states and vehicles, and transaction and inventory tables that reference them. The SQL script exports one CSV per named query. [SQL schema](database/database_schema.sql) · [Query results](outputs/reports/sql_analysis_summary.md)
4. **Model.** The forecasting script aggregates units by month, evaluates candidates on the final year, retrains the winner and saves forecasts and metadata. The inventory script builds a separate dated snapshot. [Forecast metadata](models/forecast_metadata.json) · [Inventory report](outputs/reports/inventory_report.md)
5. **Serve.** Streamlit caches the prepared data, computes filtered summaries, and renders charts and tables. The web process reads repository files and can operate independently of the MySQL server.

## Forecasting methodology

The target is total units sold per calendar month. The scripts fill months with zero units where needed to align a vehicle's series to the full time range. Features include months since January 2021, calendar year, month, quarter, sine and cosine encodings of the month, and the number of days in the month.

The time-ordered evaluation trains on January 2021–December 2024 and tests on January–December 2025. Seasonal naive uses the same month of the preceding year where available. Linear regression and random forest use the calendar features. Candidates are ranked by RMSE, then MAE, then MAPE. MAPE excludes zero-actual months. This is a single holdout evaluation on simulated data.

| Overall model | MAE (units) | RMSE (units) | MAPE |
|---|---:|---:|---:|
| Seasonal naive | 109.00 | 124.17 | 15.02% |
| Linear regression | 70.17 | 91.97 | 8.96% |
| Random forest | 118.42 | 134.13 | 16.15% |

Linear regression had the lowest overall RMSE. After refitting on all 60 months, it produced the following six-month forecast. These dates are relative to the dataset's December 2025 cutoff. The app uses that fixed historical window each time it runs.

| Month in 2026 | Jan | Feb | Mar | Apr | May | Jun |
|---|---:|---:|---:|---:|---:|---:|
| Predicted units | 749 | 663 | 740 | 699 | 670 | 583 |

Compare the forecast with its inputs and evaluation. [Monthly history](data/processed/monthly_demand_overall.csv) · [Evaluation CSV](outputs/reports/forecast_evaluation.csv) · [Future forecast CSV](outputs/reports/overall_forecast_future.csv) · [Forecast implementation](src/forecasting.py)

## Inventory methodology

Each row represents a vehicle model in a state on **31 December 2025**. Stock is simulated independently for this snapshot. The demand calculation uses a zero-filled daily series from the snapshot date minus 180 days through the snapshot date, inclusive (181 calendar dates). Lead time is 14 days, the review period is 30 days, and the service-level factor is 1.65.

| Quantity | Calculation |
|---|---|
| Lead-time demand | Mean daily units × 14 |
| Safety stock | Larger of the rounded-up variability allowance (1.65 × daily standard deviation × √14) and the rounded-up minimum (10% of lead-time demand) |
| Reorder point | Round up lead-time demand + safety stock |
| Order-up-to level | Round up mean daily units × 44 + safety stock |
| Suggested quantity | For a flagged position, the positive shortfall from current stock to the order-up-to level |

The simulation classifies 22 positions as out of stock, 240 as reorder suggested, 336 as low stock, 298 as healthy and 79 as having no recent demand. A low-stock flag alone does not trigger a purchase suggestion. For example, the Royal Enfield Meteor 350 position in Odisha has zero stock, a reorder point of three and a suggested replenishment of four units. [Snapshot CSV](data/processed/inventory_snapshot_2025_12_31.csv) · [Inventory implementation](src/inventory_analysis.py)

## Rebuild the pipeline

Running these scripts regenerates the bundled files. Use a working copy and a dedicated local MySQL schema when reproducing the full project.

**Database setup.** Start MySQL, copy [.env.example](.env.example) to `.env`, and set `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD` and `DB_NAME`. Use `vehicle_sales_db` with the bundled schema. The account needs permission to create the schema and tables and to read and populate the four project tables. Keep credentials in the local environment.

```bash
python src/data_generation.py
python src/data_cleaning.py
python src/database_setup.py
python src/data_analysis.py
python src/forecasting.py
python src/inventory_analysis.py
python src/sql_analysis.py
python src/validate_project.py
```

Inventory runs before SQL reporting so the inventory availability query sees the populated snapshot. For offline exploration, use the bundled reports or launch `python -m jupyter lab` from the project environment and open the notebooks in numbered order.

## Verify the application

```bash
python -m unittest discover -s tests -v
```

The dashboard test opens the actual entry point, checks its default order and unit totals, navigates all six pages and checks for a six-row vehicle forecast. To enable the included GitHub Actions example, copy it to `.github/workflows/dashboard.yml` using a GitHub account with workflow permissions. [Dashboard test](tests/test_dashboard.py) · [Workflow](docs/ci/dashboard.yml.example)

For the complete data and database check, run `python src/validate_project.py` after populating MySQL. It checks required files, figures, reports, notebooks, data quality, database totals, model loading and forecast output. The bundled snapshot passed all 12 checks. [Validation report](outputs/reports/project_validation.md)

## Hosting

Run this as a Python web service with a persistent Streamlit process and WebSocket support. The app entry point is `app/main.py`, the dependency file is `requirements.txt`, and Python 3.12 matches the tested local environment. Include the bundled data, app modules, forecasting code and reports with the deployment.

- **Streamlit Community Cloud.** In the owner's workspace, select the existing GitHub repository and branch, set the entry point to `app/main.py`, and choose Python 3.12 in advanced settings. Community Cloud builds the files on that branch. [Streamlit deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
- **Python web-service hosts.** Build with `python -m pip install -r requirements.txt`. On a Linux host that supplies `PORT`, start with `python -m streamlit run app/main.py --server.address 0.0.0.0 --server.port "$PORT" --server.headless true`. Configure the health check at `/_stcore/health`.
- **Verify the hosted result.** Open the public URL in a fresh browser, confirm the default order count, navigate to Demand Forecasting, then change the selected vehicle. This exercises the live session and model calculation as well as HTTP routing.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Python cannot import Streamlit or scikit-learn | Use the same environment's Python for installation and launch. On Windows the quick-start commands call its interpreter directly. |
| A CSV or report is missing | Compare its relative path with the repository guide. Restore the bundled file or run the script responsible for producing it. |
| MySQL validation reports a missing schema or access denied | Confirm the server is running, verify the local credentials, and run the database and inventory imports. |
| The SQL inventory export contains only a header | Run SQL analysis after importing inventory. The dashboard's inventory screen reads the bundled snapshot CSV. |
| The hosted page opens but stays on its loading screen | Check the service logs, port binding and proxy support for Streamlit's WebSocket connection. |
| Some filters appear to have no effect | Check the page's data source. Forecasting uses full history and inventory has its own controls. |

## Scope and limitations

The brands and vehicle names provide context for a synthetic teaching dataset. The forecasts omit external prices, policy changes and macroeconomic conditions. Individual models have sparser histories than the overall series. Inventory suggestions rely on simulated stock and fixed lead-time assumptions. The project is designed for exploring forecasting and replenishment methods, with all inputs available for inspection.
