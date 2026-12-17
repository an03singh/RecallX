
import sqlite3
from datetime import date
from dateutil.relativedelta import relativedelta

from src.database import DB_PATH


def investigate_warranty(purchase_id: int):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, product_name, seller, purchase_date,
               purchase_price, warranty_months
        FROM purchases
        WHERE id = ?
    """, (purchase_id,))

    purchase = cursor.fetchone()
    connection.close()

    if purchase is None:
        return {
            "found": False,
            "message": f"No purchase found with ID {purchase_id}"
        }

    (
        id,
        product_name,
        seller,
        purchase_date,
        purchase_price,
        warranty_months
    ) = purchase

    if not purchase_date or warranty_months is None:
        return {
            "found": True,
            "product_name": product_name,
            "status": "Unknown",
            "message": "Purchase date or warranty duration is missing."
        }

    purchase_date = date.fromisoformat(purchase_date)

    expiry_date = purchase_date + relativedelta(
        months=warranty_months
    )

    today = date.today()

    if today <= expiry_date:
        status = "Active"
        remaining_days = (expiry_date - today).days
    else:
        status = "Expired"
        remaining_days = 0

    return {
        "found": True,
        "purchase_id": id,
        "product_name": product_name,
        "seller": seller,
        "purchase_date": str(purchase_date),
        "warranty_months": warranty_months,
        "expiry_date": str(expiry_date),
        "status": status,
        "remaining_days": remaining_days,
        "purchase_price": purchase_price
    }

