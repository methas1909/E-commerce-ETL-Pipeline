-- E-commerce Data Warehouse Schema

-- Raw layer tables
CREATE TABLE IF NOT EXISTS raw_orders (
    id SERIAL PRIMARY KEY,
    order_id VARCHAR(50) NOT NULL UNIQUE,
    customer_id VARCHAR(50) NOT NULL,
    order_date TIMESTAMP NOT NULL,
    total_amount DECIMAL(10, 2),
    status VARCHAR(50),
    source VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    load_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS raw_order_items (
    id SERIAL PRIMARY KEY,
    order_item_id VARCHAR(50) NOT NULL UNIQUE,
    order_id VARCHAR(50) NOT NULL,
    product_id VARCHAR(50) NOT NULL,
    quantity INT,
    unit_price DECIMAL(10, 2),
    line_total DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    load_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_id) REFERENCES raw_orders(order_id)
);

CREATE TABLE IF NOT EXISTS raw_customers (
    id SERIAL PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL UNIQUE,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    email VARCHAR(100),
    phone VARCHAR(20),
    country VARCHAR(50),
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    load_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS raw_products (
    id SERIAL PRIMARY KEY,
    product_id VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(255),
    category VARCHAR(100),
    price DECIMAL(10, 2),
    cost DECIMAL(10, 2),
    quantity_in_stock INT,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    load_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Dimension tables
CREATE TABLE IF NOT EXISTS dim_customers (
    customer_key SERIAL PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL,
    full_name VARCHAR(200),
    email VARCHAR(100),
    phone VARCHAR(20),
    country VARCHAR(50),
    first_order_date TIMESTAMP,
    last_order_date TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dim_products (
    product_key SERIAL PRIMARY KEY,
    product_id VARCHAR(50) NOT NULL,
    product_name VARCHAR(255),
    category VARCHAR(100),
    price DECIMAL(10, 2),
    cost DECIMAL(10, 2),
    margin_pct DECIMAL(5, 2),
    is_active BOOLEAN DEFAULT TRUE,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_key INT PRIMARY KEY,
    date DATE NOT NULL,
    year INT,
    month INT,
    day INT,
    quarter INT,
    week INT,
    day_of_week VARCHAR(10),
    is_weekend BOOLEAN
);

-- Fact tables
CREATE TABLE IF NOT EXISTS fact_orders (
    order_key SERIAL PRIMARY KEY,
    order_id VARCHAR(50) NOT NULL,
    customer_key INT,
    date_key INT,
    order_amount DECIMAL(10, 2),
    order_item_count INT,
    order_status VARCHAR(50),
    created_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_key) REFERENCES dim_customers(customer_key),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);

CREATE TABLE IF NOT EXISTS fact_order_items (
    order_item_key SERIAL PRIMARY KEY,
    order_key INT,
    product_key INT,
    quantity INT,
    unit_price DECIMAL(10, 2),
    line_total DECIMAL(10, 2),
    created_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_key) REFERENCES fact_orders(order_key),
    FOREIGN KEY (product_key) REFERENCES dim_products(product_key)
);

-- Aggregate tables
CREATE TABLE IF NOT EXISTS agg_daily_sales (
    date_key INT,
    total_orders INT,
    total_amount DECIMAL(15, 2),
    unique_customers INT,
    avg_order_value DECIMAL(10, 2),
    created_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (date_key),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);

-- Data quality and metadata tables
CREATE TABLE IF NOT EXISTS pipeline_execution_log (
    execution_id SERIAL PRIMARY KEY,
    pipeline_name VARCHAR(100),
    task_name VARCHAR(100),
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    status VARCHAR(20),
    records_processed INT,
    records_loaded INT,
    error_message TEXT,
    created_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS data_quality_log (
    quality_check_id SERIAL PRIMARY KEY,
    table_name VARCHAR(100),
    check_type VARCHAR(50),
    check_result BOOLEAN,
    failed_count INT,
    total_count INT,
    error_message TEXT,
    created_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX idx_orders_order_id ON raw_orders(order_id);
CREATE INDEX idx_orders_customer_id ON raw_orders(customer_id);
CREATE INDEX idx_orders_date ON raw_orders(order_date);
CREATE INDEX idx_order_items_order_id ON raw_order_items(order_id);
CREATE INDEX idx_customers_customer_id ON raw_customers(customer_id);
CREATE INDEX idx_customers_email ON raw_customers(email);
CREATE INDEX idx_products_product_id ON raw_products(product_id);
CREATE INDEX idx_dim_customers_id ON dim_customers(customer_id);
CREATE INDEX idx_dim_products_id ON dim_products(product_id);
CREATE INDEX idx_fact_orders_customer ON fact_orders(customer_key);
CREATE INDEX idx_fact_orders_date ON fact_orders(date_key);

-- Create views for analytics
CREATE VIEW v_customer_lifetime_value AS
SELECT
    dc.customer_id,
    dc.full_name,
    COUNT(DISTINCT fo.order_key) as total_orders,
    SUM(fo.order_amount) as lifetime_value,
    AVG(fo.order_amount) as avg_order_value,
    MAX(fo.created_timestamp) as last_order_date,
    MIN(fo.created_timestamp) as first_order_date
FROM dim_customers dc
LEFT JOIN fact_orders fo ON dc.customer_key = fo.customer_key
GROUP BY dc.customer_id, dc.full_name;

CREATE VIEW v_product_performance AS
SELECT
    dp.product_id,
    dp.product_name,
    dp.category,
    dp.price,
    COUNT(DISTINCT foi.order_item_key) as times_purchased,
    SUM(foi.quantity) as total_quantity_sold,
    SUM(foi.line_total) as total_revenue,
    AVG(foi.unit_price) as avg_selling_price
FROM dim_products dp
LEFT JOIN fact_order_items foi ON dp.product_key = foi.product_key
GROUP BY dp.product_id, dp.product_name, dp.category, dp.price;

-- Grant permissions
-- Create user warehouse
CREATE USER warehouse WITH PASSWORD 'warehouse';

-- Grant permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO warehouse;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO warehouse;
