
# Step 1: Import the reusable function
import json
from get_purchase_order import get_purchase_order


# Step 2: Define the payload builder
# purchase_order_lines



def build_payload(purchase_order, purchase_order_lines):
    """ 
    Function purpose: 
    - 

    Input:
    - 

    Output: 
    - 
    """

    payload = {
        "po_id": purchase_order["id"],
        "po_number": purchase_order["name"],
        "company_id": purchase_order["company_id"][0],
        "vendor_id": purchase_order["partner_id"][0],
        "vendor_name": purchase_order["partner_id"][1],
        "currency": purchase_order["currency_id"][1],
        "state": purchase_order["state"],
        "invoice_status": purchase_order["invoice_status"],
        "total_amount": purchase_order["amount_total"],
        "lines": []
    }

    # Step 3: Process each product line
    for line in purchase_order_lines:

        if line["display_type"] or not line["product_id"]:
            continue

        product_line = {
            "line_id": line["id"],
            "product_id": line["product_id"][0],
            "product_name": line["product_id"][1],
            "ordered_qty": line["product_qty"],
            "received_qty": line["qty_received"],
            "billed_qty": line["qty_invoiced"],
            "qty_to_invoice": line["qty_to_invoice"],
            "unit_price": line["price_unit"],
            "subtotal": line["price_subtotal"]
        }

        payload["lines"].append(product_line)

    # Step 4: Return the unified payload
    return payload


# Step 5: Test the payload builder
if __name__ == "__main__":

    po, lines = get_purchase_order("P00006")

    payload = build_payload(po, lines)

    print(json.dumps(payload, indent=4))
