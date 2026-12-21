import os
from dotenv import load_dotenv

# read from the process environment
# this is to practise getting info from env file
# for now just stick with this method
load_dotenv()

ODOO_URL = os.getenv("ODOO_URL")
ODOO_API_KEY = os.getenv("ODOO_API_KEY")

print(ODOO_URL)
print(ODOO_API_KEY)

x = 7
y = 8
z = 9
if not all([x, y, z]):
  print(False)