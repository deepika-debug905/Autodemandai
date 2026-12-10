# Inventory Analytics Report

## Important notice

This inventory snapshot is **simulated** for learning. It is not real current stock. Historical transaction data alone does not prove actual inventory levels.

## Assumptions

- Snapshot date: 2025-12-31
- Demand window: last 180 days of transaction data
- Lead time: 14 days
- Review period: 30 days
- Service-level z-value: 1.65
- Minimum safety stock: 10% of lead-time demand

## Formulas

```text
Avg Daily Demand = Units sold in last 180 days / 180
Lead Time Demand = Avg Daily Demand × Lead Time Days
Safety Stock = max(z × Std Daily Demand × sqrt(Lead Time), 10% × Lead Time Demand)
Reorder Point = Lead Time Demand + Safety Stock
Order Up To Level = Avg Daily Demand × (Lead Time + Review Period) + Safety Stock
Suggested Reorder Qty = max(0, Order Up To Level - Stock Available) for reorder items
```

## Example calculation

- Vehicle: Royal Enfield Meteor 350 in Odisha
- Avg daily demand: 0.0331
- Lead time demand: 0.46
- Safety stock: 2
- Reorder point: 3
- Current simulated stock: 0
- Suggested reorder qty: 4
- Status: Out of Stock

## Status summary

```text
Status
Low Stock            336
Healthy              298
Reorder Suggested    240
No Recent Demand      79
Out of Stock          22
```

## Top reorder suggestions

```text
            Vehicle_Name          State  Stock_Available  Reorder_Point  Safety_Stock  Suggested_Reorder_Qty       Status
Royal Enfield Meteor 350         Odisha                0              3             2                      4 Out of Stock
           Toyota Glanza Madhya Pradesh                0              3             2                      4 Out of Stock
         Mahindra XUV700        Gujarat                0              3             2                      4 Out of Stock
       Tata Motors Tigor         Kerala                0              3             2                      3 Out of Stock
           Mahindra Thar     Tamil Nadu                0              3             2                      3 Out of Stock
             Bajaj CT100         Kerala                0              2             1                      2 Out of Stock
             Bajaj CT100    West Bengal                0              2             1                      2 Out of Stock
Royal Enfield Hunter 350 Andhra Pradesh                0              2             1                      2 Out of Stock
Royal Enfield Hunter 350      Rajasthan                0              2             1                      2 Out of Stock
             TVS Jupiter        Haryana                0              2             1                      2 Out of Stock
```

## Outputs

- Snapshot CSV: `data/processed/inventory_snapshot_2025_12_31.csv`
- Report: `outputs/reports/inventory_report.md`
- Charts: `outputs/figures/inventory_status_distribution.png`, `outputs/figures/inventory_reorder_priority.png`