# Step 1: Import required libraries
import os
import requests
from dotenv import load_dotenv

# Step 2: Load environment variables
load_dotenv()

# get the info from the env file
ODOO_URL = os.getenv("ODOO_URL")
ODOO_DB = os.getenv("ODOO_DB")
ODOO_API_KEY = os.getenv("ODOO_API_KEY")

# check all the credentials are input
if not all([ODOO_URL, ODOO_DB, ODOO_API_KEY]):
    raise ValueError("Missing Odoo credentials in .env")

# Step 3: Define the API endpoint
# This answers "where are you requesting?"
url = f"{ODOO_URL.rstrip('/')}/json/2/purchase.order/search_read"

# Step 4: Prepare authentication headers
# This answers: "What is the identity trying to request API?"
headers = {
    "Authorization": f"Bearer {ODOO_API_KEY}",
    "X-Odoo-Database": ODOO_DB,
    "Content-Type": "application/json"
}

# Step 5: Prepare the request payload
# Answers: "What you're requesting?"
payload = {
    "domain": [],
    "fields": ["id", "name", "state"],
    "limit": 1
}


# Step 6: Send the request and check the response
# so this step can 
response = requests.post(
    url,
    headers=headers,
    json=payload,
    timeout=30
)

print("Status Code:", response.status_code)

if response.status_code == 200:
    print("Connection successful!")
    print(response.json())
else:
    print("Connection failed!")
    print(response.text)
