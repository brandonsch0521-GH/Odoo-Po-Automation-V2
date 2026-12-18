# the purchasing order is many-to-one relationship to the order-line. 
# Step 1: Import required libraries
import os
import requests
import json
from dotenv import load_dotenv

# Step 2: Load environment variables
load_dotenv()

ODOO_URL = os.getenv("ODOO_URL")
ODOO_DB = os.getenv("ODOO_DB")
ODOO_API_KEY = os.getenv("ODOO_API_KEY")

# Step 3: Prepare authentication headers
headers = {
    "Authorization": f"Bearer {ODOO_API_KEY}",
    "X-Odoo-Database": ODOO_DB,
    "Content-Type": "application/json"
}

# Step 4: Specify the target Purchase Order
po_number = "P00006"

# Step 5: Retrieve the Purchase Order header
po_url = f"{ODOO_URL}/json/2/purchase.order/search_read"

po_payload = {
    "domain": [["name", "=", po_number]],
    "fields": [
        "id",
        "name",
        "partner_id",
        "state",
        "currency_id",
        "amount_total",
        "invoice_status",
        "order_line"
    ],
    "limit": 1
}

# This answers how you want to post it
po_response = requests.post(
    po_url,
    headers=headers,
    json=po_payload,
    timeout=30
)

po_response.raise_for_status()

purchase_orders = po_response.json()

# condition to check the purchase order
if not purchase_orders:
    print("Purchase Order not found.")
    exit()

purchase_order = purchase_orders[0]

print("Purchase Order Header:")
print(json.dumps(purchase_order, indent=4))

# Step 6: Retrieve the related product line IDs
line_ids = purchase_order["order_line"]

# Step 7: Retrieve the Purchase Order product lines
line_url = f"{ODOO_URL}/json/2/purchase.order.line/search_read"

line_payload = {
    "domain": [["id", "in", line_ids]],
    "fields": [
        "id",
        "product_id",
        "product_qty",
        "qty_received",
        "qty_invoiced",
        "price_unit",
        "price_subtotal"
    ]
}

line_response = requests.post(
    line_url,
    headers=headers,
    json=line_payload,
    timeout=30
)

line_response.raise_for_status()

purchase_order_lines = line_response.json()

print("\nPurchase Order Lines:")
print(json.dumps(purchase_order_lines, indent=4))
