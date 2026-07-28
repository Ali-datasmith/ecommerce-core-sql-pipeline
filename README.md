<img width="1024" height="572" alt="image" src="https://github.com/user-attachments/assets/77c737d5-b57a-47e8-91eb-17c674d1fe6a" />


# E-Commerce Relational Database & Analytics Pipeline

Production-grade relational schema implementing the core e-commerce transaction lifecycle with defensive integrity constraints, analytical processing in Polars, and automated schema validation using Pytest.

![PostgreSQL](https://img.shields.io/badge/PostgreSQL-DDL-4169E1?logo=postgresql&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)
![Polars](https://img.shields.io/badge/Polars-DataFrame-CD792C?logo=polars&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-Tested-0A9EDC?logo=pytest&logoColor=white)

---

## Overview

This project implements a production-grade relational database schema for a simplified e-commerce platform. It combines normalized schema design, defensive integrity constraints, analytical processing with Polars, and automated schema validation to demonstrate practical database engineering and analytics workflows.

---

## Highlights

- Normalized five-table relational schema
- Defensive database constraints using `CHECK`
- Referential integrity with explicit deletion policies
- PostgreSQL-compatible DDL executed locally on SQLite
- High-performance analytics with Polars
- Gross and net revenue calculations
- Exploratory Data Analysis (EDA)
- Automated validation using Pytest

---

## Entity Relationship Diagram

```mermaid
erDiagram

    CATEGORIES ||--o{ PRODUCTS : contains
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : purchased_as

    CATEGORIES {
        INT category_id PK
        TEXT category_name
        TEXT description
    }

    PRODUCTS {
        INT product_id PK
        INT category_id FK
        TEXT product_name
        DECIMAL unit_price
        INT units_in_stock
    }

    CUSTOMERS {
        TEXT customer_id PK
        TEXT company_name
        TEXT city
        TEXT country
    }

    ORDERS {
        INT order_id PK
        TEXT customer_id FK
        DATE order_date
    }

    ORDER_ITEMS {
        INT order_id PK, FK
        INT product_id PK, FK
        DECIMAL unit_price
        INT quantity
        DECIMAL discount
    }
```

---

## Database Schema

| Table | Purpose |
|--------|---------|
| **categories** | Stores product categories |
| **products** | Stores product catalog and pricing |
| **customers** | Stores customer information |
| **orders** | Stores customer orders |
| **order_items** | Stores individual line items within each order |

---

## Schema Design

| Table | Key Constraints Enforced | Referential Action |
|--------|--------------------------|--------------------|
| **categories** | Primary Key | `ON DELETE RESTRICT` |
| **products** | Primary Key, Foreign Key, `CHECK(unit_price > 0)` | References `categories` |
| **customers** | Primary Key | `ON DELETE RESTRICT` |
| **orders** | Primary Key, Foreign Key | References `customers` |
| **order_items** | Primary Key, Foreign Keys, `CHECK(quantity > 0)`, `CHECK(discount BETWEEN 0 AND 1)` | `ON DELETE CASCADE` |

---

## Data Integrity

The schema enforces business rules directly at the database layer.

```sql
CHECK (unit_price > 0)

CHECK (quantity > 0)

CHECK (discount BETWEEN 0 AND 1)
```

Referential actions are configured to preserve consistency:

- **ON DELETE CASCADE** removes dependent order items when an order is deleted.
- **ON DELETE RESTRICT** prevents deletion of referenced customers or categories.

---

## Technology Stack

| Component | Implementation |
|-----------|----------------|
| Database Engine | SQLite |
| SQL Dialect | PostgreSQL DDL |
| Data Processing | Polars |
| Programming Language | Python |
| Testing Framework | Pytest |

---

## Project Structure

```text
.
├── schema.sql
├── pipeline.py
├── ecommerce.db
├── test_schema.py
├── requirements.txt
└── README.md
```

---

## Pipeline

```text
SQLite Database
       │
       ▼
Polars Extraction
       │
       ▼
Transform & Join
       │
       ▼
Financial Metrics
       │
       ▼
Exploratory Data Analysis
```

### Pipeline Responsibilities

- Load relational data from SQLite
- Join transactional tables
- Calculate gross revenue
- Calculate net revenue
- Aggregate financial metrics
- Generate exploratory analytics

---

## Financial Metrics

**Gross Revenue**

```text
quantity × unit_price
```

**Net Revenue**

```text
quantity × unit_price × (1 − discount)
```

---

## Quick Start

### Clone the Repository

```bash
git clone https://github.com/Ali-datasmith/ecommerce-core-sql-pipeline.git

cd ecommerce-core-sql-pipeline
```

### Create a Virtual Environment

**Windows**

```bash
python -m venv .venv

.venv\Scripts\activate
```

**Linux / macOS**

```bash
python3 -m venv .venv

source .venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Execute the Analytics Pipeline

```bash
python pipeline.py
```

### Run the Test Suite

```bash
pytest
```

---

## Automated Validation

The schema is validated against common integrity failures to ensure that invalid transactional data cannot be persisted.

### Test Coverage

- Negative product prices
- Zero order quantities
- Invalid discount values
- Foreign key integrity
- Cascade deletion behavior

### Test Results

```console
$ pytest

=============================================================
platform linux -- Python 3.x
collected 5 items

test_schema.py::test_invalid_unit_price_constraint ... PASSED
test_schema.py::test_invalid_quantity_constraint ..... PASSED
test_schema.py::test_invalid_discount_range_constraint PASSED
test_schema.py::test_foreign_key_on_delete_cascade ... PASSED
test_schema.py::test_foreign_key_on_delete_restrict .. PASSED

======================== 5 passed in 0.18s ========================
```

---

## Engineering Principles

- Third Normal Form (3NF) schema design
- Explicit primary and foreign key relationships
- Defensive constraint enforcement
- Production-oriented referential integrity
- Separation of transactional and analytical workloads
- Reproducible analytics pipeline
- Automated regression testing

---

## Author

**Ali-datasmith**

GitHub: https://github.com/Ali-datasmith
