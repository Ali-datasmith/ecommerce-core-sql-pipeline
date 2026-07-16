import pytest
import sqlite3
import os

TEST_DB = "test_ecommerce.db"

@pytest.fixture
def db_conn():
    """Initializes schema environment cleanly for every tests iteration context"""
    conn = sqlite3.connect(TEST_DB)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    cursor.executescript("""
    DROP TABLE IF EXISTS order_items;
    DROP TABLE IF EXISTS orders;
    DROP TABLE IF EXISTS products;
    DROP TABLE IF EXISTS customers;
    DROP TABLE IF EXISTS categories;

    CREATE TABLE categories (
        category_id INTEGER PRIMARY KEY AUTOINCREMENT,
        category_name TEXT NOT NULL
    );
    CREATE TABLE customers (
        customer_id TEXT PRIMARY KEY,
        company_name TEXT NOT NULL
    );
    CREATE TABLE products (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_name TEXT NOT NULL,
        category_id INTEGER NOT NULL,
        unit_price REAL NOT NULL CHECK(unit_price > 0),
        FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE RESTRICT
    );
    CREATE TABLE orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id TEXT NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE RESTRICT
    );
    CREATE TABLE order_items (
        order_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        unit_price REAL NOT NULL CHECK(unit_price > 0),
        quantity INTEGER NOT NULL CHECK(quantity > 0),
        discount REAL NOT NULL CHECK(discount >= 0.0 AND discount <= 1.0),
        PRIMARY KEY (order_id, product_id),
        FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE RESTRICT
    );
    """)
    conn.commit()
    yield conn
    conn.close()
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)

def test_invalid_unit_price_constraint(db_conn):
    """Ensures database blocks product lines with a non-positive unit price"""
    cursor = db_conn.cursor()
    cursor.execute("INSERT INTO categories (category_name) VALUES ('Test Cat')")
    
    with pytest.raises(sqlite3.IntegrityError) as exc_info:
        cursor.execute("INSERT INTO products (product_name, category_id, unit_price) VALUES ('Faulty Item', 1, -10.50)")
    assert "CHECK constraint failed" in str(exc_info.value)

def test_invalid_quantity_constraint(db_conn):
    """Ensures database blocks items from processing with a quantity of 0 or fewer"""
    cursor = db_conn.cursor()
    cursor.execute("INSERT INTO categories (category_name) VALUES ('Test Cat')")
    cursor.execute("INSERT INTO customers (customer_id, company_name) VALUES ('C1', 'Company 1')")
    cursor.execute("INSERT INTO products (product_name, category_id, unit_price) VALUES ('Item A', 1, 100.00)")
    cursor.execute("INSERT INTO orders (customer_id) VALUES ('C1')")
    
    with pytest.raises(sqlite3.IntegrityError) as exc_info:
        cursor.execute("INSERT INTO order_items (order_id, product_id, unit_price, quantity, discount) VALUES (1, 1, 100.00, 0, 0.0)")
    assert "CHECK constraint failed" in str(exc_info.value)

def test_invalid_discount_range_constraint(db_conn):
    """Ensures database blocks discounts that fall outside the 0.0 to 1.0 bounds"""
    cursor = db_conn.cursor()
    cursor.execute("INSERT INTO categories (category_name) VALUES ('Test Cat')")
    cursor.execute("INSERT INTO customers (customer_id, company_name) VALUES ('C1', 'Company 1')")
    cursor.execute("INSERT INTO products (product_name, category_id, unit_price) VALUES ('Item A', 1, 100.00)")
    cursor.execute("INSERT INTO orders (customer_id) VALUES ('C1')")
    
    with pytest.raises(sqlite3.IntegrityError) as exc_info:
        cursor.execute("INSERT INTO order_items (order_id, product_id, unit_price, quantity, discount) VALUES (1, 1, 100.00, 2, 1.25)")
    assert "CHECK constraint failed" in str(exc_info.value)

def test_foreign_key_on_delete_cascade(db_conn):
    """Verifies ON DELETE CASCADE drops line items if parent order gets purged"""
    cursor = db_conn.cursor()
    cursor.execute("INSERT INTO categories (category_name) VALUES ('Test Cat')")
    cursor.execute("INSERT INTO customers (customer_id, company_name) VALUES ('C1', 'Company 1')")
    cursor.execute("INSERT INTO products (product_name, category_id, unit_price) VALUES ('Item A', 1, 100.00)")
    cursor.execute("INSERT INTO orders (customer_id) VALUES ('C1')")
    cursor.execute("INSERT INTO order_items (order_id, product_id, unit_price, quantity, discount) VALUES (1, 1, 100.00, 1, 0.0)")
    db_conn.commit()
    
    # Delete primary order entry
    cursor.execute("DELETE FROM orders WHERE order_id = 1")
    db_conn.commit()
    
    # Order items targeting that order id should be wiped automatically
    cursor.execute("SELECT COUNT(*) FROM order_items WHERE order_id = 1")
    count = cursor.fetchone()[0]
    assert count == 0

def test_foreign_key_on_delete_restrict(db_conn):
    """Verifies ON DELETE RESTRICT blocks table deletion when children point to it"""
    cursor = db_conn.cursor()
    cursor.execute("INSERT INTO categories (category_name) VALUES ('Protected Cat')")
    cursor.execute("INSERT INTO products (product_name, category_id, unit_price) VALUES ('Item A', 1, 50.00)")
    db_conn.commit()
    
    with pytest.raises(sqlite3.IntegrityError) as exc_info:
        cursor.execute("DELETE FROM categories WHERE category_id = 1")
    assert "FOREIGN KEY constraint failed" in str(exc_info.value)
