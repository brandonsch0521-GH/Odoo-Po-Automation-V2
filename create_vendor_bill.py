
import requests
from get_purchase_order import ODOO_URL, headers


def create_vendor_bill(payload):
    """
    Generate a draft vendor bill in Odoo
    using the validated purchase order.
    """

    bill_url = (
        f"{ODOO_URL}/json/2/purchase.order/action_create_invoice"
    )

    bill_payload = {
        "ids": [payload["po_id"]]
    }

    bill_response = requests.post(
        bill_url,
        headers=headers,
        json=bill_payload,
        timeout=30
    )

    bill_response.raise_for_status()

    return bill_response.json()
