-- 1. Categories Table
CREATE TABLE categories (
    category_id SERIAL PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL,
    description TEXT,
    picture BYTEA
);

-- 2. Customers Table
CREATE TABLE customers (
    customer_id VARCHAR(10) PRIMARY KEY, -- Enforces structured alphanumeric keys (e.g., 'ALFKI')
    company_name VARCHAR(255) NOT NULL,
    contact_name VARCHAR(100),
    contact_title VARCHAR(100),
    address VARCHAR(255),
    city VARCHAR(100),
    region VARCHAR(100),
    postal_code VARCHAR(20),
    country VARCHAR(100),
    phone VARCHAR(24),
    fax VARCHAR(24)
);

-- 3. Products Table
CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(255) NOT NULL,
    category_id INT NOT NULL,
    quantity_per_unit VARCHAR(100),
    unit_price NUMERIC(10, 2) NOT NULL,
    units_in_stock SMALLINT NOT NULL DEFAULT 0,
    units_on_order SMALLINT NOT NULL DEFAULT 0,
    reorder_level SMALLINT NOT NULL DEFAULT 0,
    discontinued BOOLEAN NOT NULL DEFAULT FALSE,
    
    -- Constraints
    CONSTRAINT fk_products_categories 
        FOREIGN KEY (category_id) REFERENCES categories(category_id) 
        ON DELETE RESTRICT,
    CONSTRAINT chk_products_unit_price CHECK (unit_price > 0),
    CONSTRAINT chk_products_units_in_stock CHECK (units_in_stock >= 0),
    CONSTRAINT chk_products_units_on_order CHECK (units_on_order >= 0),
    CONSTRAINT chk_products_reorder_level CHECK (reorder_level >= 0)
);

-- 4. Orders Table
CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,
    customer_id VARCHAR(10) NOT NULL,
    order_date DATE NOT NULL DEFAULT CURRENT_DATE,
    required_date DATE,
    shipped_date DATE,
    freight NUMERIC(10, 2) DEFAULT 0.00,
    ship_name VARCHAR(255),
    ship_address VARCHAR(255),
    ship_city VARCHAR(100),
    ship_region VARCHAR(100),
    ship_postal_code VARCHAR(20),
    ship_country VARCHAR(100),
    
    -- Constraints
    CONSTRAINT fk_orders_customers 
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id) 
        ON DELETE RESTRICT,
    CONSTRAINT chk_orders_freight CHECK (freight >= 0),
    CONSTRAINT chk_orders_dates CHECK (shipped_date >= order_date OR shipped_date IS NULL)
);

-- 5. Order Items Table (Resolved from OrderDetails)
CREATE TABLE order_items (
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    unit_price NUMERIC(10, 2) NOT NULL,
    quantity SMALLINT NOT NULL,
    discount NUMERIC(4, 3) NOT NULL DEFAULT 0.000,
    
    PRIMARY KEY (order_id, product_id),
    
    -- Constraints
    CONSTRAINT fk_order_items_orders 
        FOREIGN KEY (order_id) REFERENCES orders(order_id) 
        ON DELETE CASCADE,
    CONSTRAINT fk_order_items_products 
        FOREIGN KEY (product_id) REFERENCES products(product_id) 
        ON DELETE RESTRICT,
    CONSTRAINT chk_order_items_unit_price CHECK (unit_price > 0),
    CONSTRAINT chk_order_items_quantity CHECK (quantity > 0),
    CONSTRAINT chk_order_items_discount CHECK (discount >= 0.000 AND discount <= 1.000)
);
