# Turn this into reusable function
import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

ODOO_URL = os.getenv("ODOO_URL").rstrip("/")
ODOO_DB = os.getenv("ODOO_DB")
ODOO_API_KEY = os.getenv("ODOO_API_KEY")

headers = {
    "Authorization": f"Bearer {ODOO_API_KEY}",
    "X-Odoo-Database": ODOO_DB,
    "Content-Type": "application/json" #tells the receiver that JSON data is being sent
}


def get_purchase_order(po_number):
    """ 
    Purpose of the Function: 

    """
    po_url = f"{ODOO_URL}/json/2/purchase.order/search_read" # request endpoint

    # dictionary type
    po_payload = {
        "domain": [["name", "=", po_number]],
        "fields": [
            "id",
            "name",
            "partner_id",
            "company_id", 
            "state",
            "currency_id",
            "amount_total",
            "invoice_status",
            "order_line"
        ],
        "limit": 2
    }

    # this part need revision
    po_response = requests.post(
        po_url,
        headers=headers,
        json=po_payload,
        timeout=30
    ) # here, we return the object. Can imagine the post() returns the object lah, after calling

    po_response.raise_for_status()
    purchase_orders = po_response.json()

    if not purchase_orders:
        raise ValueError("Purchase Order not found.")

    if len(purchase_orders) > 1:
        raise ValueError("Multiple matching Purchase Orders.")

    # Dictionary type
    purchase_order = purchase_orders[0]


    # Step 2: Retrieve related line IDs
    line_ids = purchase_order["order_line"]

    # Step 3: Retrieve PO product lines
    line_url = f"{ODOO_URL}/json/2/purchase.order.line/search_read"

    # dictionary                                        
    line_payload = {
        "domain": [["id", "in", line_ids]],
        "fields": [
            "id",
            "product_id",
            "product_qty",
            "qty_received",
            "qty_invoiced",
            "qty_to_invoice",
            "price_unit",
            "price_subtotal",
            "display_type"
        ]
    }


    # Object type: requests.models.Response
    line_response = requests.post(
        line_url,
        headers=headers,
        json=line_payload,
        timeout=30
    )

    line_response.raise_for_status()
    purchase_order_lines = line_response.json() # list type
    # type testing
    print(type(purchase_orders))
    print(type(purchase_order))
    print(type(purchase_order_lines))
    print(type(line_response))
    print(type(line_payload))
    
    

    # Step 4: Return both results
    return purchase_order, purchase_order_lines


# Standalone testing
if __name__ == "__main__":

    po, lines = get_purchase_order("P00006")

    print("Purchase Order Header:")
    print(json.dumps(po, indent=4))

    print("\nPurchase Order Lines:")
    print(json.dumps(lines, indent=4))
