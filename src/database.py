
import sqlite3
from pathlib import Path

# Database location
DB_PATH = Path("data/recallx.db")


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS purchases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT,
            seller TEXT,
            purchase_date TEXT,
            purchase_price REAL,
            warranty_months INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def save_purchase(details):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO purchases (
            product_name,
            seller,
            purchase_date,
            purchase_price,
            warranty_months
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        details.product_name,
        details.seller,
        details.purchase_date.isoformat() if details.purchase_date else None,
        details.purchase_price,
        details.warranty_duration_months
    ))

    purchase_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return purchase_id


def get_all_purchases():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM purchases ORDER BY id DESC")
    purchases = cursor.fetchall()

    connection.close()
    return purchases
