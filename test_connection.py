# Step 1: Import required libraries

# why it only takes record P00006 only?
import os
import requests
from dotenv import load_dotenv

# Step 2: Load environment variables
load_dotenv()

# get the info from the env file
# what information to prove our identity of sending request?
ODOO_URL = os.getenv("ODOO_URL")
ODOO_DB = os.getenv("ODOO_DB")
ODOO_API_KEY = os.getenv("ODOO_API_KEY")

# check all the credentials are input
if not all([ODOO_URL, ODOO_DB, ODOO_API_KEY]):
    raise ValueError("Missing Odoo credentials in .env")

# Step 3: Define the API endpoint
# where do we send the request
url = f"{ODOO_URL.rstrip('/')}/json/2/purchase.order/search_read"

# Step 4: Prepare authentication headers
headers = {
    "Authorization": f"Bearer {ODOO_API_KEY}", # bearer, person who holds the key, bars it
    "X-Odoo-Database": ODOO_DB,
    "Content-Type": "application/json"
}

# Step 5: Prepare the request payload
payload = {
    "domain": [], # this for you to add filtering conditions
    "fields": ["id", "name", "state"],
    "limit": 10
}


# Step 6: Send the request and check the response.
# headers: the every document
# json = payload, 
# can I post more than one record?
response = requests.post(
    url,
    headers=headers,
    json=payload,
    timeout=30 # give time limit
) # these are the four arguments we paste it

print("Status Code:", response.status_code)

if response.status_code == 200:
    print("Connection successful!")
    print(response.json())
else:
    print("Connection failed!")
    print(response.text)
