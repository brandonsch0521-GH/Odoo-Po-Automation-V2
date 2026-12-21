import os
from dotenv import load_dotenv

# read from the process environment
# this is to practise getting info from env file
# for now just stick with this method
load_dotenv()

ODOO_URL = os.getenv("ODOO_URL")
ODOO_API_KEY = os.getenv("ODOO_API_KEY")
ODOO_DB = os.getenv("ODOO_DB")

print(ODOO_URL)
print(ODOO_API_KEY)


# now retrieve
