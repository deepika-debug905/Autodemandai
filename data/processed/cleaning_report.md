# Vehicle Sales Data Cleaning Report

## Input

- Raw file: `data\raw\vehicle_sales_raw_25000.csv`
- Vehicle master file: `data\raw\vehicle_master.csv`
- Rows before cleaning: 25000
- Rows after cleaning: 25000

## Missing Values

```text
          Column  Missing_Count  Missing_Percent
        Order_ID              0              0.0
      Order_Date              0              0.0
      Vehicle_ID              0              0.0
    Vehicle_Name              0              0.0
    Vehicle_Type              0              0.0
Vehicle_Category              0              0.0
           Brand              0              0.0
           Model              0              0.0
       Fuel_Type              0              0.0
          Region              0              0.0
           State              0              0.0
   Quantity_Sold              0              0.0
      Unit_Price              0              0.0
        Discount              0              0.0
     Total_Sales              0              0.0
 Stock_Available              0              0.0
       Promotion              0              0.0
```

## Duplicate Records

```text
               Check  Count
Exact duplicate rows      0
  Duplicate Order_ID      0
```

## Invalid Value Checks

```text
                       Check  Invalid_Rows
          Quantity_Sold <= 0             0
             Unit_Price <= 0             0
      Discount outside 0-100             0
             Total_Sales < 0             0
         Stock_Available < 0             0
Order_Date outside 2021-2025             0
           Promotion invalid             0
        Vehicle_Type invalid             0
           Fuel_Type invalid             0
              Region invalid             0
               State invalid             0
       State-Region mismatch             0
    Revenue formula mismatch             0
```

## Vehicle Master Consistency

```text
                       Check  Count
Vehicle_ID missing in master      0
       Vehicle_Name mismatch      0
       Vehicle_Type mismatch      0
   Vehicle_Category mismatch      0
              Brand mismatch      0
              Model mismatch      0
          Fuel_Type mismatch      0
```

## Outlier Investigation

Outliers were investigated using the IQR method. They were not automatically removed because high-value vehicle transactions can be legitimate.

```text
         Column        Scope       Q1        Q3      IQR  Lower_Bound  Upper_Bound  Outlier_Rows
  Quantity_Sold      Overall      1.0       1.0      0.0         1.00         1.00          5522
       Discount      Overall      0.0       3.0      3.0        -4.50         7.50          3728
Stock_Available      Overall     66.0     275.0    209.0      -247.50       588.50             0
     Unit_Price Four-Wheeler 899700.0 1589250.0 689550.0   -134625.00   2623575.00           245
     Unit_Price  Two-Wheeler  82400.0  136775.0  54375.0       837.50    218337.50           354
    Total_Sales Four-Wheeler 904677.0 1661775.0 757098.0   -230970.00   2797422.00           659
    Total_Sales  Two-Wheeler  84800.0  177637.5  92837.5    -54456.25    316893.75          1330
```

## Cleaning Actions

- Exact duplicate rows removed: 0
- Duplicate Order_ID rows removed: 0
- Critical invalid rows removed: 0
- Parsed `Order_Date` as datetime.
- Converted numeric columns to numeric data types.
- Recomputed `Total_Sales` from `Quantity_Sold`, `Unit_Price`, and `Discount`.
- Added derived columns: Order_Year, Order_Month, Order_Month_Name, Order_Quarter, Order_Day, Order_Weekday, Order_Weekday_Name, Order_Month_Key, Is_Electric, Is_Promotion.

## Output

- Cleaned file: `data\processed\vehicle_sales_cleaned_25000.csv`
- Report file: `data\processed\cleaning_report.md`