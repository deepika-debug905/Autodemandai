-- ============================================================================
-- Vehicle Sales Business Analysis Queries
-- Database: vehicle_sales_db
--
-- Beginner notes:
-- - JOIN combines related tables using keys.
-- - GROUP BY aggregates rows into categories.
-- - ORDER BY sorts the final result.
-- - Each query has a QUERY_NAME comment so the Python runner can save results.
-- ============================================================================

USE vehicle_sales_db;

-- QUERY_NAME: total_sales_summary
-- Purpose: overall business KPIs for the whole period.
SELECT
    COUNT(*) AS total_orders,
    SUM(quantity_sold) AS total_vehicles_sold,
    SUM(total_sales) AS total_revenue_inr,
    COUNT(DISTINCT vehicle_id) AS unique_vehicles_sold,
    COUNT(DISTINCT state_id) AS active_states,
    ROUND(AVG(total_sales), 2) AS avg_order_value_inr
FROM sales_transactions;

-- QUERY_NAME: brand_wise_sales
-- Purpose: compare brands by units sold and revenue.
SELECT
    v.brand,
    SUM(st.quantity_sold) AS vehicles_sold,
    SUM(st.total_sales) AS revenue_inr,
    COUNT(*) AS orders,
    ROUND(AVG(st.unit_price), 2) AS avg_unit_price
FROM sales_transactions st
JOIN vehicles v ON st.vehicle_id = v.vehicle_id
GROUP BY v.brand
ORDER BY vehicles_sold DESC, revenue_inr DESC;

-- QUERY_NAME: model_wise_sales
-- Purpose: compare individual models across the market.
SELECT
    v.brand,
    v.model,
    v.vehicle_name,
    v.vehicle_type,
    v.vehicle_category,
    SUM(st.quantity_sold) AS vehicles_sold,
    SUM(st.total_sales) AS revenue_inr,
    COUNT(*) AS orders
FROM sales_transactions st
JOIN vehicles v ON st.vehicle_id = v.vehicle_id
GROUP BY v.vehicle_id, v.brand, v.model, v.vehicle_name, v.vehicle_type, v.vehicle_category
ORDER BY vehicles_sold DESC
LIMIT 30;

-- QUERY_NAME: vehicle_type_comparison
-- Purpose: compare two-wheelers and four-wheelers by volume and revenue.
SELECT
    v.vehicle_type,
    SUM(st.quantity_sold) AS vehicles_sold,
    SUM(st.total_sales) AS revenue_inr,
    COUNT(*) AS orders,
    ROUND(SUM(st.quantity_sold) * 100.0 / SUM(SUM(st.quantity_sold)) OVER (), 2) AS pct_vehicles,
    ROUND(SUM(st.total_sales) * 100.0 / SUM(SUM(st.total_sales)) OVER (), 2) AS pct_revenue
FROM sales_transactions st
JOIN vehicles v ON st.vehicle_id = v.vehicle_id
GROUP BY v.vehicle_type
ORDER BY vehicles_sold DESC;

-- QUERY_NAME: state_wise_sales
-- Purpose: find which states generate the most sales and revenue.
SELECT
    s.state_name,
    s.region,
    SUM(st.quantity_sold) AS vehicles_sold,
    SUM(st.total_sales) AS revenue_inr,
    COUNT(*) AS orders
FROM sales_transactions st
JOIN states s ON st.state_id = s.state_id
GROUP BY s.state_id, s.state_name, s.region
ORDER BY revenue_inr DESC;

-- QUERY_NAME: region_wise_revenue
-- Purpose: compare regional revenue performance.
SELECT
    s.region,
    SUM(st.quantity_sold) AS vehicles_sold,
    SUM(st.total_sales) AS revenue_inr,
    COUNT(*) AS orders,
    COUNT(DISTINCT st.state_id) AS states_in_region
FROM sales_transactions st
JOIN states s ON st.state_id = s.state_id
GROUP BY s.region
ORDER BY revenue_inr DESC;

-- QUERY_NAME: monthly_sales_trend
-- Purpose: observe month-by-month demand pattern across 2021-2025.
SELECT
    DATE_FORMAT(st.order_date, '%Y-%m') AS sales_month,
    SUM(st.quantity_sold) AS vehicles_sold,
    SUM(st.total_sales) AS revenue_inr,
    COUNT(*) AS orders
FROM sales_transactions st
GROUP BY sales_month
ORDER BY sales_month;

-- QUERY_NAME: yearly_sales_growth
-- Purpose: compare yearly performance and calculate growth percentages.
WITH yearly AS (
    SELECT
        YEAR(order_date) AS sales_year,
        SUM(quantity_sold) AS vehicles_sold,
        SUM(total_sales) AS revenue_inr,
        COUNT(*) AS orders
    FROM sales_transactions
    GROUP BY YEAR(order_date)
),
growth AS (
    SELECT
        sales_year,
        vehicles_sold,
        revenue_inr,
        orders,
        LAG(vehicles_sold) OVER (ORDER BY sales_year) AS prev_vehicles,
        LAG(revenue_inr) OVER (ORDER BY sales_year) AS prev_revenue
    FROM yearly
)
SELECT
    sales_year,
    vehicles_sold,
    revenue_inr,
    orders,
    ROUND((vehicles_sold - prev_vehicles) * 100.0 / NULLIF(prev_vehicles, 0), 2) AS vehicle_growth_pct,
    ROUND((revenue_inr - prev_revenue) * 100.0 / NULLIF(prev_revenue, 0), 2) AS revenue_growth_pct
FROM growth
ORDER BY sales_year;

-- QUERY_NAME: top_models_by_quantity
-- Purpose: identify the best-selling models by units.
SELECT
    v.vehicle_name,
    v.brand,
    v.model,
    v.vehicle_type,
    SUM(st.quantity_sold) AS vehicles_sold,
    SUM(st.total_sales) AS revenue_inr
FROM sales_transactions st
JOIN vehicles v ON st.vehicle_id = v.vehicle_id
GROUP BY v.vehicle_id, v.vehicle_name, v.brand, v.model, v.vehicle_type
ORDER BY vehicles_sold DESC
LIMIT 15;

-- QUERY_NAME: top_models_by_revenue
-- Purpose: identify the highest-revenue models.
SELECT
    v.vehicle_name,
    v.brand,
    v.model,
    v.vehicle_type,
    SUM(st.quantity_sold) AS vehicles_sold,
    SUM(st.total_sales) AS revenue_inr
FROM sales_transactions st
JOIN vehicles v ON st.vehicle_id = v.vehicle_id
GROUP BY v.vehicle_id, v.vehicle_name, v.brand, v.model, v.vehicle_type
ORDER BY revenue_inr DESC
LIMIT 15;

-- QUERY_NAME: fuel_type_analysis
-- Purpose: compare demand and revenue across fuel types and vehicle types.
SELECT
    v.fuel_type,
    v.vehicle_type,
    SUM(st.quantity_sold) AS vehicles_sold,
    SUM(st.total_sales) AS revenue_inr,
    COUNT(*) AS orders,
    ROUND(AVG(st.unit_price), 2) AS avg_unit_price
FROM sales_transactions st
JOIN vehicles v ON st.vehicle_id = v.vehicle_id
GROUP BY v.fuel_type, v.vehicle_type
ORDER BY vehicles_sold DESC;

-- QUERY_NAME: promotion_impact
-- Purpose: compare sales performance with and without promotion.
SELECT
    st.promotion_flag,
    COUNT(*) AS orders,
    SUM(st.quantity_sold) AS vehicles_sold,
    SUM(st.total_sales) AS revenue_inr,
    ROUND(AVG(st.discount_percent), 2) AS avg_discount_pct,
    ROUND(AVG(st.total_sales), 2) AS avg_order_value
FROM sales_transactions st
GROUP BY st.promotion_flag;

-- QUERY_NAME: inventory_availability
-- Purpose: show current inventory snapshot status.
-- Note: this table is populated later in the inventory analytics phase.
SELECT
    v.vehicle_name,
    s.state_name,
    i.snapshot_date,
    i.stock_available,
    i.reorder_point,
    i.safety_stock,
    i.suggested_reorder_qty,
    i.status
FROM inventory i
JOIN vehicles v ON i.vehicle_id = v.vehicle_id
JOIN states s ON i.state_id = s.state_id
ORDER BY i.snapshot_date DESC, i.stock_available ASC
LIMIT 100;
