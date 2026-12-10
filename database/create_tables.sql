-- Table definitions for vehicle_sales_db.
-- Run this after selecting the database:
--   USE vehicle_sales_db;

CREATE TABLE IF NOT EXISTS states (
    state_id INT AUTO_INCREMENT PRIMARY KEY,
    state_name VARCHAR(50) NOT NULL UNIQUE,
    region VARCHAR(20) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS vehicles (
    vehicle_id VARCHAR(10) PRIMARY KEY,
    vehicle_name VARCHAR(120) NOT NULL,
    vehicle_type VARCHAR(20) NOT NULL,
    vehicle_category VARCHAR(30) NOT NULL,
    brand VARCHAR(50) NOT NULL,
    model VARCHAR(80) NOT NULL,
    fuel_type VARCHAR(10) NOT NULL,
    base_price_inr DECIMAL(12,2) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS sales_transactions (
    transaction_id VARCHAR(20) PRIMARY KEY,
    order_date DATE NOT NULL,
    vehicle_id VARCHAR(10) NOT NULL,
    state_id INT NOT NULL,
    quantity_sold INT NOT NULL,
    unit_price DECIMAL(12,2) NOT NULL,
    discount_percent DECIMAL(5,2) NOT NULL DEFAULT 0,
    total_sales DECIMAL(14,2) NOT NULL,
    stock_available INT NOT NULL,
    promotion_flag VARCHAR(3) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_sales_vehicle
        FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id),
    CONSTRAINT fk_sales_state
        FOREIGN KEY (state_id) REFERENCES states(state_id),
    INDEX idx_sales_date (order_date),
    INDEX idx_sales_vehicle (vehicle_id),
    INDEX idx_sales_state (state_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS inventory (
    inventory_id INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_id VARCHAR(10) NOT NULL,
    state_id INT NOT NULL,
    snapshot_date DATE NOT NULL,
    stock_available INT NOT NULL,
    reorder_point INT NOT NULL,
    safety_stock INT NOT NULL,
    suggested_reorder_qty INT NOT NULL,
    status VARCHAR(20) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_inventory_vehicle
        FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id),
    CONSTRAINT fk_inventory_state
        FOREIGN KEY (state_id) REFERENCES states(state_id),
    UNIQUE KEY uq_inventory_vehicle_state_date
        (vehicle_id, state_id, snapshot_date)
) ENGINE=InnoDB;
