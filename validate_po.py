
def ensure_po_is_ready_for_billing(
    purchase_order, purchase_order_lines
):
    """
    Validate whether a purchase order is eligible
    for vendor bill generation.
    """

    # Rule 1: Purchase order must be confirmed
    if purchase_order["state"] not in {"purchase", "done"}:
        raise ValueError(
            "Purchase Order must be confirmed before billing."
        )

    # Rule 2: Identify actual product lines
    product_lines = [
        line for line in purchase_order_lines
        if not line.get("display_type")
        and line.get("product_id")
    ]

    if not product_lines:
        raise ValueError(
            "No product lines found."
        )

    # Rule 3: All products must be fully received
    not_fully_received = [
        line for line in product_lines
        if line["qty_received"] < line["product_qty"]
    ]

    if not_fully_received:
        raise ValueError(
            "All products must be fully received before billing."
        )

    # Rule 4: Check remaining billable quantity
    billable_lines = [
        line for line in product_lines
        if line["qty_to_invoice"] > 0
    ]

    if not billable_lines:
        raise ValueError(
            "No remaining quantity to bill."
        )
