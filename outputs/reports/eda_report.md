# Exploratory Data Analysis Report

## Dataset Summary

- Rows/orders: 25,000
- Date range: 2021-01-01 to 2025-12-31
- Total units sold: 33,134
- Total revenue: ₹1,607.12 crore
- Unique vehicles sold: 65
- States covered: 15

## Key Highlights

- Top brand by revenue: Tata Motors (₹344.14 crore)
- Top model by units: Honda Activa 6G (1,387 units)
- Top state by revenue: Maharashtra (₹180.14 crore)
- Top region by revenue: South (₹547.09 crore)
- Peak average month: December
- Electric unit share: 14.95%

## Charts

### Monthly Vehicle Sales Trend

- File: `outputs/figures/monthly_sales_trend.png`
- What it shows: Shows monthly units sold as bars and monthly revenue as a line across 2021-2025.
- Why it was created: Created to identify demand seasonality, growth over time, and months that need inventory or marketing focus.
- Business insight: This chart helps separate normal monthly variation from long-term growth and highlights festive or slow periods for planning.

### Yearly Vehicle Sales Comparison

- File: `outputs/figures/yearly_sales.png`
- What it shows: Compares total units sold and revenue for each year from 2021 to 2025.
- Why it was created: Created to measure annual growth and confirm whether the synthetic market trend is increasing.
- Business insight: Yearly comparison is useful for target setting, budget planning, and checking whether growth is driven by volume, price, or both.

### Brand-wise Performance

- File: `outputs/figures/brand_performance.png`
- What it shows: Shows the top 10 brands by units sold and by revenue.
- Why it was created: Created to compare brand strength across volume and profitability.
- Business insight: In this dataset, Tata Motors leads revenue among the top brands, so brand-level strategies should focus on both volume leaders and high-value brands.

### Top Vehicle Models by Units Sold

- File: `outputs/figures/model_wise_sales.png`
- What it shows: Ranks the top 10 vehicle models by total units sold.
- Why it was created: Created to identify which exact models drive demand.
- Business insight: Honda Activa 6G is the top model by units with 1,387 units, making it a priority for forecasting and stock planning.

### Two-Wheeler vs Four-Wheeler Comparison

- File: `outputs/figures/vehicle_type_comparison.png`
- What it shows: Compares units sold and revenue for two-wheelers and four-wheelers.
- Why it was created: Created because the two segments have very different prices and business roles.
- Business insight: Two-wheelers contribute 15.3% of revenue while four-wheelers contribute 84.7%, so revenue planning should not rely only on unit volume.

### Top States by Revenue

- File: `outputs/figures/state_wise_sales.png`
- What it shows: Shows the top 10 states by revenue.
- Why it was created: Created to identify geographic demand concentration.
- Business insight: Maharashtra is the highest-revenue state in this dataset, useful for regional inventory and marketing decisions.

### Region-wise Revenue

- File: `outputs/figures/region_revenue.png`
- What it shows: Aggregates revenue by North, South, East, West, and Central regions.
- Why it was created: Created for broader regional comparison beyond individual states.
- Business insight: South is the strongest region by revenue, which can guide regional distribution and campaign allocation.

### Fuel Type Distribution

- File: `outputs/figures/fuel_type_distribution.png`
- What it shows: Shows the share of units sold by Petrol, Diesel, CNG, and Electric vehicles.
- Why it was created: Created to understand fuel mix and electrification trend.
- Business insight: Electric vehicles account for 14.9% of units sold in this synthetic dataset, useful for tracking EV adoption.

### Average Price by Vehicle Category

- File: `outputs/figures/average_price_by_category.png`
- What it shows: Shows average unit price across hatchbacks, sedans, SUVs, motorcycles, scooters, and electric categories.
- Why it was created: Created to explain why revenue and unit sales can move differently.
- Business insight: Higher-priced categories can generate more revenue with fewer units, so pricing mix matters as much as demand volume.

### Seasonal Demand Pattern

- File: `outputs/figures/seasonal_demand.png`
- What it shows: Averages units sold for each calendar month across all years.
- Why it was created: Created to remove year-to-year growth and isolate seasonality.
- Business insight: December is the peak month on average in this dataset, suggesting inventory and promotion planning should prepare for that period.

### Promotion Impact

- File: `outputs/figures/promotion_impact.png`
- What it shows: Compares average order value and average discount for orders with and without promotion.
- Why it was created: Created to understand whether promotions change customer spending behavior.
- Business insight: Promoted orders have average order value ₹590,346.51 versus ₹655,835.18 for non-promoted orders in this dataset.

## Notes

This is synthetic data created for learning. The insights are valid for this dataset, but they should not be presented as real Indian automotive market facts.