
from src.document_processor import extract_text_from_pdf
from src.llm_extractor import extract_purchase_details

from src.database import (
    initialize_database,
    save_purchase,
    get_all_purchases
)

# Step 1: Extract text from PDF
text = extract_text_from_pdf("documents/sample_invoice.pdf")

print("\n--- EXTRACTED PDF TEXT ---")
print(text)

# Step 2: Extract details using Gemini
details = extract_purchase_details(text)

print("\n--- GEMINI EXTRACTED DETAILS ---")
print(details.model_dump_json(indent=4))

# Step 3: Initialize SQLite database
initialize_database()

# Step 4: Save extracted details
purchase_id = save_purchase(details)

print(f"\nPurchase saved successfully! ID: {purchase_id}")

# Step 5: Retrieve saved purchases
print("\n--- SAVED PURCHASES ---")

for purchase in get_all_purchases():
    print(purchase)
