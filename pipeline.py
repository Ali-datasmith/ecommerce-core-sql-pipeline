import sqlite3
import polars as pl

DB_FILE = "ecommerce.db"

def init_and_seed_db():
    # Establish disk-backed connection
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Force SQLite to honor standard foreign key constraints
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    # 1. Build Tables matching production schema specifications
    cursor.executescript("""
    DROP TABLE IF EXISTS order_items;
    DROP TABLE IF EXISTS orders;
    DROP TABLE IF EXISTS products;
    DROP TABLE IF EXISTS customers;
    DROP TABLE IF EXISTS categories;

    CREATE TABLE categories (
        category_id INTEGER PRIMARY KEY AUTOINCREMENT,
        category_name TEXT NOT NULL,
        description TEXT
    );

    CREATE TABLE customers (
        customer_id TEXT PRIMARY KEY,
        company_name TEXT NOT NULL,
        city TEXT,
        country TEXT
    );

    CREATE TABLE products (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_name TEXT NOT NULL,
        category_id INTEGER NOT NULL,
        unit_price REAL NOT NULL CHECK(unit_price > 0),
        units_in_stock INTEGER NOT NULL DEFAULT 0 CHECK(units_in_stock >= 0),
        FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE RESTRICT
    );

    CREATE TABLE orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id TEXT NOT NULL,
        order_date TEXT NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE RESTRICT
    );

    CREATE TABLE order_items (
        order_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        unit_price REAL NOT NULL CHECK(unit_price > 0),
        quantity INTEGER NOT NULL CHECK(quantity > 0),
        discount REAL NOT NULL DEFAULT 0.0 CHECK(discount >= 0.0 AND discount <= 1.0),
        PRIMARY KEY (order_id, product_id),
        FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE RESTRICT
    );
    """)

    # 2. Insert valid Production Data Samples
    cursor.executescript("""
    INSERT INTO categories (category_name, description) VALUES 
    ('Electronics', 'Gadgets and hardware Devices'),
    ('Apparel', 'Clothing and footwear');

    INSERT INTO customers (customer_id, company_name, city, country) VALUES 
    ('CUST01', 'Alpha Corp', 'New York', 'USA'),
    ('CUST02', 'Beta LLC', 'London', 'UK');

    INSERT INTO products (product_name, category_id, unit_price, units_in_stock) VALUES 
    ('Laptop Pro', 1, 1200.00, 50),
    ('Smartphone X', 1, 800.00, 150),
    ('Designer Hoodie', 2, 85.00, 200);

    INSERT INTO orders (customer_id, order_date) VALUES 
    ('CUST01', '2026-07-15'),
    ('CUST02', '2026-07-16');

    INSERT INTO order_items (order_id, product_id, unit_price, quantity, discount) VALUES 
    (1, 1, 1200.00, 1, 0.0),
    (1, 2, 800.00, 2, 0.10),
    (2, 3, 85.00, 5, 0.05);
    """)
    
    conn.commit()
    conn.close()
    print(f"Database successfully generated and written to disk at: './{DB_FILE}'")

def run_polars_eda():
    # Connect and pull data profiles down into Polars
    conn = sqlite3.connect(DB_FILE)
    
    df_items = pl.read_database("SELECT * FROM order_items", connection=conn)
    df_products = pl.read_database("SELECT * FROM products", connection=conn)
    df_orders = pl.read_database("SELECT * FROM orders", connection=conn)
    
    conn.close()
    
    print("\n--- Executing Polars Pipeline Transformations ---")
    
    # Pipeline Engine: Enforce Extended Metrics Calculation
    df_financials = df_items.with_columns(
    gross_revenue = pl.col("unit_price") * pl.col("quantity"),
    net_revenue = (pl.col("unit_price") * pl.col("quantity")) * (1.0 - pl.col("discount"))
    )
    
    # Aggregate Metrics back onto Orders Context
    order_summary = df_financials.group_by("order_id").agg(
        total_items_shipped = pl.col("quantity").sum(),
        total_net_yield = pl.col("net_revenue").sum()
    ).join(df_orders, on="order_id")
    
    print("\n[EDA Output] Order Summary Table Metrics View:")
    print(order_summary)

# Run operations execution block
init_and_seed_db()
run_polars_eda()
