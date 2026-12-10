"""Generate a reproducible synthetic Indian vehicle sales dataset.

The dataset is intentionally synthetic. It is designed for learning data
analysis, SQL, forecasting, and inventory analytics. It is not actual company
sales data.
"""

import calendar
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
SAMPLE_DIR = ROOT / "data" / "sample"

N_TRANSACTIONS = 25_000
RANDOM_SEED = 42

YEARS = [2021, 2022, 2023, 2024, 2025]
YEAR_WEIGHTS = np.array([0.16, 0.18, 0.20, 0.21, 0.25])
YEAR_PRICE_FACTORS = [1.00, 1.02, 1.04, 1.06, 1.08]

MONTH_WEIGHTS = np.array(
    [0.09, 0.08, 0.10, 0.09, 0.08, 0.07, 0.07, 0.07, 0.08, 0.11, 0.11, 0.12]
)

VEHICLE_TYPES = ["Two-Wheeler", "Four-Wheeler"]
TYPE_WEIGHTS = np.array([0.62, 0.38])

TWO_CATEGORY_ORDER = ["Motorcycle", "Scooter", "Electric Motorcycle", "Electric Scooter"]
TWO_CATEGORY_WEIGHTS_BY_YEAR = [
    np.array([0.58, 0.36, 0.02, 0.04]),
    np.array([0.55, 0.34, 0.03, 0.08]),
    np.array([0.52, 0.32, 0.04, 0.12]),
    np.array([0.48, 0.30, 0.05, 0.17]),
    np.array([0.44, 0.28, 0.06, 0.22]),
]

FOUR_CATEGORY_ORDER = ["Hatchback", "Sedan", "SUV", "Electric Car"]
FOUR_CATEGORY_WEIGHTS_BY_YEAR = [
    np.array([0.34, 0.14, 0.50, 0.02]),
    np.array([0.32, 0.13, 0.51, 0.04]),
    np.array([0.30, 0.12, 0.51, 0.07]),
    np.array([0.28, 0.11, 0.49, 0.12]),
    np.array([0.26, 0.10, 0.46, 0.18]),
]

STATE_REGION = {
    "Delhi": "North",
    "Haryana": "North",
    "Uttar Pradesh": "North",
    "Rajasthan": "West",
    "Maharashtra": "West",
    "Gujarat": "West",
    "Karnataka": "South",
    "Tamil Nadu": "South",
    "Telangana": "South",
    "Andhra Pradesh": "South",
    "Kerala": "South",
    "West Bengal": "East",
    "Bihar": "East",
    "Odisha": "East",
    "Madhya Pradesh": "Central",
}

STATE_TWO_WHEELER_WEIGHT = {
    "Delhi": 5,
    "Haryana": 6,
    "Uttar Pradesh": 12,
    "Rajasthan": 8,
    "Maharashtra": 11,
    "Gujarat": 9,
    "Karnataka": 10,
    "Tamil Nadu": 9,
    "Telangana": 7,
    "Andhra Pradesh": 7,
    "Kerala": 6,
    "West Bengal": 8,
    "Bihar": 10,
    "Odisha": 8,
    "Madhya Pradesh": 9,
}

STATE_FOUR_WHEELER_WEIGHT = {
    "Delhi": 7,
    "Haryana": 8,
    "Uttar Pradesh": 9,
    "Rajasthan": 7,
    "Maharashtra": 13,
    "Gujarat": 10,
    "Karnataka": 12,
    "Tamil Nadu": 10,
    "Telangana": 8,
    "Andhra Pradesh": 6,
    "Kerala": 5,
    "West Bengal": 7,
    "Bihar": 5,
    "Odisha": 4,
    "Madhya Pradesh": 7,
}

COLUMN_ORDER = [
    "Order_ID",
    "Order_Date",
    "Vehicle_ID",
    "Vehicle_Name",
    "Vehicle_Type",
    "Vehicle_Category",
    "Brand",
    "Model",
    "Fuel_Type",
    "Region",
    "State",
    "Quantity_Sold",
    "Unit_Price",
    "Discount",
    "Total_Sales",
    "Stock_Available",
    "Promotion",
]


def build_vehicle_catalog() -> pd.DataFrame:
    rows = []

    def add(brand, model, vehicle_type, category, fuel_type, price, popularity):
        rows.append(
            {
                "Brand": brand,
                "Model": model,
                "Vehicle_Type": vehicle_type,
                "Vehicle_Category": category,
                "Fuel_Type": fuel_type,
                "Base_Price_INR": price,
                "Popularity_Weight": popularity,
            }
        )

    two = "Two-Wheeler"
    four = "Four-Wheeler"

    add("Hero", "Splendor Plus", two, "Motorcycle", "Petrol", 75000, 10)
    add("Hero", "HF Deluxe", two, "Motorcycle", "Petrol", 70000, 8)
    add("Hero", "Passion Pro", two, "Motorcycle", "Petrol", 80000, 6)
    add("Hero", "Xtreme 160R", two, "Motorcycle", "Petrol", 125000, 7)
    add("Honda", "Shine", two, "Motorcycle", "Petrol", 85000, 8)
    add("Honda", "SP 125", two, "Motorcycle", "Petrol", 85000, 6)
    add("Honda", "Unicorn", two, "Motorcycle", "Petrol", 110000, 5)
    add("TVS", "Raider", two, "Motorcycle", "Petrol", 95000, 7)
    add("TVS", "Apache RTR 160 4V", two, "Motorcycle", "Petrol", 130000, 8)
    add("Bajaj", "CT100", two, "Motorcycle", "Petrol", 55000, 6)
    add("Bajaj", "Pulsar NS200", two, "Motorcycle", "Petrol", 140000, 6)
    add("Bajaj", "Pulsar RS200", two, "Motorcycle", "Petrol", 160000, 4)
    add("Bajaj", "Platina", two, "Motorcycle", "Petrol", 65000, 5)
    add("Royal Enfield", "Classic 350", two, "Motorcycle", "Petrol", 180000, 8)
    add("Royal Enfield", "Meteor 350", two, "Motorcycle", "Petrol", 170000, 6)
    add("Royal Enfield", "Hunter 350", two, "Motorcycle", "Petrol", 150000, 7)
    add("Royal Enfield", "Himalayan 450", two, "Motorcycle", "Petrol", 230000, 5)
    add("Suzuki", "Gixxer", two, "Motorcycle", "Petrol", 120000, 4)

    add("Hero", "Destini 125", two, "Scooter", "Petrol", 75000, 5)
    add("Honda", "Activa 6G", two, "Scooter", "Petrol", 80000, 10)
    add("Honda", "Dio", two, "Scooter", "Petrol", 75000, 4)
    add("Honda", "Aviator", two, "Scooter", "Petrol", 95000, 4)
    add("TVS", "Jupiter", two, "Scooter", "Petrol", 80000, 7)
    add("TVS", "NTorq 125", two, "Scooter", "Petrol", 90000, 6)
    add("Suzuki", "Access 125", two, "Scooter", "Petrol", 82000, 8)
    add("Suzuki", "Burgman Street", two, "Scooter", "Petrol", 115000, 4)

    add("Revolt", "RV400", two, "Electric Motorcycle", "Electric", 120000, 5)
    add("Oben", "Rorr", two, "Electric Motorcycle", "Electric", 130000, 4)

    add("Ather", "450X", two, "Electric Scooter", "Electric", 160000, 6)
    add("Ather", "450S", two, "Electric Scooter", "Electric", 130000, 4)
    add("Ola Electric", "S1 Pro", two, "Electric Scooter", "Electric", 140000, 7)
    add("Ola Electric", "S1 Air", two, "Electric Scooter", "Electric", 110000, 5)
    add("TVS", "iQube", two, "Electric Scooter", "Electric", 105000, 6)
    add("Hero", "Vida V1", two, "Electric Scooter", "Electric", 120000, 6)

    add("Maruti Suzuki", "Swift", four, "Hatchback", "Petrol", 900000, 10)
    add("Maruti Suzuki", "Wagon R", four, "Hatchback", "CNG", 600000, 7)
    add("Maruti Suzuki", "Baleno", four, "Hatchback", "Petrol", 950000, 8)
    add("Maruti Suzuki", "Alto K10", four, "Hatchback", "Petrol", 450000, 5)
    add("Hyundai", "i20", four, "Hatchback", "Petrol", 1000000, 8)
    add("Hyundai", "Grand i10 Nios", four, "Hatchback", "Petrol", 700000, 6)
    add("Tata Motors", "Tiago", four, "Hatchback", "Petrol", 750000, 7)
    add("Tata Motors", "Altroz", four, "Hatchback", "Petrol", 850000, 6)
    add("Toyota", "Glanza", four, "Hatchback", "Petrol", 950000, 5)

    add("Hyundai", "Verna", four, "Sedan", "Petrol", 1300000, 7)
    add("Honda", "City", four, "Sedan", "Petrol", 1400000, 8)
    add("Tata Motors", "Tigor", four, "Sedan", "Petrol", 800000, 4)
    add("Maruti Suzuki", "Dzire", four, "Sedan", "Petrol", 850000, 5)

    add("Maruti Suzuki", "Brezza", four, "SUV", "Petrol", 950000, 7)
    add("Hyundai", "Creta", four, "SUV", "Diesel", 1500000, 9)
    add("Hyundai", "Venue", four, "SUV", "Petrol", 1000000, 7)
    add("Hyundai", "Exter", four, "SUV", "Petrol", 650000, 5)
    add("Tata Motors", "Nexon", four, "SUV", "Petrol", 1100000, 8)
    add("Tata Motors", "Punch", four, "SUV", "Petrol", 750000, 6)
    add("Tata Motors", "Harrier", four, "SUV", "Diesel", 1600000, 6)
    add("Tata Motors", "Safari", four, "SUV", "Diesel", 1800000, 5)
    add("Mahindra", "XUV700", four, "SUV", "Diesel", 1900000, 7)
    add("Mahindra", "XUV300", four, "SUV", "Diesel", 1100000, 5)
    add("Mahindra", "Scorpio-N", four, "SUV", "Diesel", 1400000, 7)
    add("Mahindra", "Thar", four, "SUV", "Petrol", 1600000, 6)
    add("Toyota", "Fortuner", four, "SUV", "Diesel", 3800000, 4)

    add("Tata Motors", "Nexon EV", four, "Electric Car", "Electric", 1600000, 6)
    add("Tata Motors", "Tiago EV", four, "Electric Car", "Electric", 1100000, 4)
    add("Mahindra", "XUV400 EV", four, "Electric Car", "Electric", 1500000, 5)
    add("Hyundai", "Kona Electric", four, "Electric Car", "Electric", 2400000, 4)
    add("Maruti Suzuki", "e Vitara", four, "Electric Car", "Electric", 1800000, 5)

    catalog = pd.DataFrame(rows)
    catalog.insert(0, "Vehicle_ID", [f"VEH{i:04d}" for i in range(1, len(catalog) + 1)])
    catalog["Vehicle_Name"] = catalog["Brand"] + " " + catalog["Model"]
    return catalog


def normalized(weights: np.ndarray) -> np.ndarray:
    return weights / weights.sum()


def generate_transactions(n: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    catalog = build_vehicle_catalog()
    catalog_by_group = {
        key: group.reset_index(drop=True)
        for key, group in catalog.groupby(["Vehicle_Type", "Vehicle_Category"])
    }

    states = list(STATE_REGION.keys())
    two_state_probs = normalized(
        np.array([STATE_TWO_WHEELER_WEIGHT[state] for state in states], dtype=float)
    )
    four_state_probs = normalized(
        np.array([STATE_FOUR_WHEELER_WEIGHT[state] for state in states], dtype=float)
    )

    year_indices = rng.choice(len(YEARS), size=n, p=normalized(YEAR_WEIGHTS))
    month_indices = rng.choice(12, size=n, p=normalized(MONTH_WEIGHTS))
    vehicle_types = rng.choice(VEHICLE_TYPES, size=n, p=TYPE_WEIGHTS)

    rows = []
    for i in range(n):
        year_index = int(year_indices[i])
        month_index = int(month_indices[i])
        month_number = month_index + 1
        max_day = calendar.monthrange(YEARS[year_index], month_number)[1]
        day = int(rng.integers(1, max_day + 1))
        vehicle_type = str(vehicle_types[i])
        order_date = pd.Timestamp(YEARS[year_index], month_number, day)

        if vehicle_type == "Two-Wheeler":
            category_order = TWO_CATEGORY_ORDER
            category_weights = TWO_CATEGORY_WEIGHTS_BY_YEAR[year_index]
            state_probs = two_state_probs
        else:
            category_order = FOUR_CATEGORY_ORDER
            category_weights = FOUR_CATEGORY_WEIGHTS_BY_YEAR[year_index]
            state_probs = four_state_probs

        category_index = int(rng.choice(len(category_order), p=normalized(category_weights)))
        category = category_order[category_index]
        group = catalog_by_group[(vehicle_type, category)]
        popularity = group["Popularity_Weight"].to_numpy(dtype=float)
        vehicle = group.iloc[int(rng.choice(len(group), p=normalized(popularity)))]

        state = str(rng.choice(states, p=state_probs))
        region = STATE_REGION[state]

        if vehicle_type == "Two-Wheeler":
            quantity = int(
                rng.choice([1, 2, 3, 4, 5], p=[0.72, 0.18, 0.06, 0.03, 0.01])
            )
        else:
            quantity = int(rng.choice([1, 2, 3], p=[0.88, 0.10, 0.02]))

        price_factor = YEAR_PRICE_FACTORS[year_index] * rng.uniform(0.97, 1.03)
        unit_price = int(round(float(vehicle["Base_Price_INR"]) * price_factor / 100) * 100)

        promo_probability = 0.16
        if month_number in (10, 11, 12):
            promo_probability += 0.10
        if vehicle["Fuel_Type"] == "Electric":
            promo_probability += 0.04
        promotion = "Yes" if rng.random() < min(promo_probability, 0.45) else "No"

        if promotion == "Yes":
            discount = float(rng.choice([5, 8, 10, 12, 15], p=[0.25, 0.25, 0.20, 0.20, 0.10]))
        else:
            discount = float(rng.choice([0, 2, 3, 5], p=[0.85, 0.05, 0.05, 0.05]))

        total_sales = round(quantity * unit_price * (1 - discount / 100), 2)

        rows.append(
            {
                "Order_Date": order_date,
                "Vehicle_ID": vehicle["Vehicle_ID"],
                "Vehicle_Name": vehicle["Vehicle_Name"],
                "Vehicle_Type": vehicle["Vehicle_Type"],
                "Vehicle_Category": vehicle["Vehicle_Category"],
                "Brand": vehicle["Brand"],
                "Model": vehicle["Model"],
                "Fuel_Type": vehicle["Fuel_Type"],
                "Region": region,
                "State": state,
                "Quantity_Sold": quantity,
                "Unit_Price": unit_price,
                "Discount": discount,
                "Total_Sales": total_sales,
                "Promotion": promotion,
            }
        )

    return pd.DataFrame(rows)


def add_simulated_stock(df: pd.DataFrame, catalog: pd.DataFrame, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    df = df.sort_values("Order_Date").reset_index(drop=True)
    vehicle_type_by_id = catalog.set_index("Vehicle_ID")["Vehicle_Type"].to_dict()
    stock_levels = {}
    stock_available = np.empty(len(df), dtype="int64")

    for i, row in enumerate(df.itertuples(index=False)):
        key = (row.Vehicle_ID, row.State)
        vehicle_type = vehicle_type_by_id[row.Vehicle_ID]
        is_two_wheeler = vehicle_type == "Two-Wheeler"

        if key not in stock_levels:
            low, high = (120, 420) if is_two_wheeler else (30, 110)
            stock_levels[key] = int(rng.integers(low, high + 1))

        current_stock = stock_levels[key]
        stock_available[i] = current_stock

        remaining = current_stock - int(row.Quantity_Sold)
        threshold = max(10, int(current_stock * 0.10))
        if remaining < threshold:
            if is_two_wheeler:
                remaining += int(rng.integers(60, 221))
            else:
                remaining += int(rng.integers(25, 91))
        stock_levels[key] = max(0, remaining)

    df["Stock_Available"] = stock_available
    return df


def add_order_ids(df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_values("Order_Date").reset_index(drop=True)
    month_key = df["Order_Date"].dt.strftime("%Y%m")
    sequence = df.groupby(month_key).cumcount() + 1
    df["Order_ID"] = "ORD" + month_key + "-" + sequence.astype(str).str.zfill(5)
    return df[COLUMN_ORDER]


def validate(df: pd.DataFrame) -> None:
    assert len(df) == N_TRANSACTIONS, "Unexpected row count"
    assert df["Order_ID"].is_unique, "Order_ID values must be unique"
    assert df["Order_Date"].min() >= pd.Timestamp("2021-01-01")
    assert df["Order_Date"].max() <= pd.Timestamp("2025-12-31")
    assert (df["Quantity_Sold"] > 0).all()
    assert (df["Unit_Price"] > 0).all()
    assert (df["Total_Sales"] >= 0).all()
    assert df["Stock_Available"].min() >= 0
    expected_total = (
        df["Quantity_Sold"] * df["Unit_Price"] * (1 - df["Discount"] / 100)
    ).round(2)
    assert (df["Total_Sales"] - expected_total).abs().max() < 0.01


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)

    catalog = build_vehicle_catalog()
    catalog_path = RAW_DIR / "vehicle_master.csv"
    catalog.to_csv(catalog_path, index=False)

    transactions = generate_transactions(N_TRANSACTIONS, RANDOM_SEED)
    transactions = add_simulated_stock(transactions, catalog, RANDOM_SEED + 1000)
    transactions = add_order_ids(transactions)
    validate(transactions)

    raw_path = RAW_DIR / f"vehicle_sales_raw_{N_TRANSACTIONS}.csv"
    transactions.to_csv(raw_path, index=False)

    sample = transactions.sample(n=1000, random_state=RANDOM_SEED).sort_values("Order_Date")
    sample_path = SAMPLE_DIR / "vehicle_sales_sample_1000.csv"
    sample.to_csv(sample_path, index=False)

    print(f"Vehicle catalog rows: {len(catalog)}")
    print(f"Raw transactions: {len(transactions)}")
    print(f"Date range: {transactions['Order_Date'].min().date()} to {transactions['Order_Date'].max().date()}")
    print(f"Unique Order_IDs: {transactions['Order_ID'].nunique()}")
    print(f"Missing values: {int(transactions.isna().sum().sum())}")
    print(f"Saved catalog: {catalog_path}")
    print(f"Saved raw data: {raw_path}")
    print(f"Saved sample: {sample_path}")
    print("\nFirst 5 rows:")
    print(transactions.head().to_string(index=False))


if __name__ == "__main__":
    main()
