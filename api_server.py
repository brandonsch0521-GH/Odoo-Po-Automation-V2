
# Step 1: Import required libraries and modules
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, AliasChoices
import requests
from get_purchase_order import get_purchase_order
from build_payload import build_payload
from validate_po import ensure_po_is_ready_for_billing
from create_vendor_bill import create_vendor_bill
import os
import secrets
from dotenv import load_dotenv

load_dotenv()

WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"]

# Step 2: Create the FastAPI application
app = FastAPI(
    title="Odoo PO Automation V2",
    version="2.0"
)


# Step 3: Define the expected request structure
class PORequest(BaseModel):
    po_number: str = Field(
        validation_alias=AliasChoices("po_number", "name")
    )


# Step 4: Define the root endpoint
@app.get("/")
def root():
    return {
        "message": "Odoo PO Automation V2 API is running"
    }


# Step 5: Define the health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# Step 6: Define the POST endpoint

@app.post("/process-po")
def process_po(request: PORequest, token: str = ""):
    # to check if the secret token matches?
    if not secrets.compare_digest(token, WEBHOOK_SECRET):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized request"
        )

    try:
        # Step 1: Retrieve purchase order
        po, lines = get_purchase_order(request.po_number)

        # Step 2: Validate purchase order
        ensure_po_is_ready_for_billing(po, lines)

        # Step 3: Construct unified payload
        payload = build_payload(po, lines)

        # Step 4: Generate vendor bill (trigger the vendor bill generation)
        bill_result = create_vendor_bill(payload)

        # Step 5: Return automation result
        return {
            "status": "success",
            "message": "Vendor Bill generation request completed",
            "po_number": payload["po_number"],
            "bill_result": bill_result
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except requests.exceptions.RequestException as e:
        raise HTTPException(
            status_code=502,
            detail="Failed to communicate with Odoo"
        )
