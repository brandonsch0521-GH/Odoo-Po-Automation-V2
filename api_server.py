
# Step 1: Import required libraries and modules
from validate_po import ensure_po_is_ready_for_billing
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
from get_purchase_order import get_purchase_order
from build_payload import build_payload


# Step 2: Create the FastAPI application
app = FastAPI(
    title="Odoo PO Automation V2",
    version="2.0"
)


# Step 3: Define the expected request structure
class PORequest(BaseModel):
    po_number: str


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
def process_po(request: PORequest):

    try:
        # Retrieve PO information from Odoo
        po, lines = get_purchase_order(request.po_number)

        ensure_po_is_ready_for_billing(po, lines)

        # Construct the unified payload
        payload = build_payload(po, lines)

        # Return the processed information
        return {
            "status": "success",
            "message": "Purchase Order retrieved successfully",
            "data": payload
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except requests.exceptions.RequestException:
        raise HTTPException(
            status_code=502,
            detail="Failed to communicate with Odoo"
        )

