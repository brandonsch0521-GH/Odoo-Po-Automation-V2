# Odoo PO Automation V2

Odoo PO Automation V2 is a Python-based API integration that generates draft vendor bills from eligible purchase orders in Odoo. It allows purchasing users to trigger bill generation through a custom Odoo button, reducing manual processing while validating stock receipt and remaining billable quantities.

## Architecture Overview

```mermaid
flowchart TD
    A[Odoo: Generate Vendor Bill button] --> B[Odoo Server Action / Webhook]
    B -->|HTTP POST| C[ngrok HTTPS tunnel]
    C --> D[FastAPI / Uvicorn]
    D --> E[Authenticate request]
    E --> F[Retrieve purchase order and lines]
    F --> G[Validate billing eligibility]
    G --> H[Build standardized payload]
    H --> I[Request native Odoo bill creation]
    F <-->|JSON-2 API| J[Odoo Backend]
    I -->|JSON-2 API| J
    J --> K[Draft vendor bill linked to PO]
```

The application uses Odoo's native `action_create_invoice` method to generate vendor bills. It does not post bills or register payments automatically.

## Prerequisites

- Python 3.12 or later (developed using Python 3.12.1)
- pip and Git
- Odoo 19 instance with Purchase, Inventory and Accounting/Invoicing functionality, and access to the external JSON-2 API
- Odoo database name and API key with permission to read purchase orders and create vendor bills
- Odoo Studio access and permissions to configure Server Actions for button integration
- ngrok account and CLI for connecting Odoo Online to a local development server

## Installation

### 1. Obtain the project

```bash
git clone <repository-url>
cd Odoo-Po-Automation-V2
```

Replace `<repository-url>` with the actual Git repository URL. If using the ZIP archive, extract it and open the project directory instead.

### 2. Create a virtual environment and install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1` instead.

### 3. Configure environment variables

Create a `.env` file in the project root using the following template. Replace all placeholder values with your own configuration.

```dotenv
ODOO_URL=https://your-instance.odoo.com
ODOO_DB=your_database_name
ODOO_API_KEY=your_odoo_api_key
WEBHOOK_SECRET=your_generated_secret
```

Generate a webhook secret using:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

`ODOO_USERNAME` may also be present in older configurations but is not required by the current implementation. Never commit `.env`, API keys or webhook secrets to version control.

## Usage / Quick Start

### 1. Start the API server

```bash
python -m uvicorn api_server:app --reload
```

Verify that the server is running:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"healthy"}
```

Interactive API documentation is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

### 2. Generate a vendor bill manually

In Swagger UI, expand `POST /process-po`, click **Try it out**, and enter your configured webhook secret in the `token` query parameter. Provide an eligible purchase order reference in the request body:

```json
{
  "po_number": "P00017"
}
```

Replace the example reference with a confirmed, fully received purchase order that has remaining billable quantities in your test database. Click **Execute** once and verify the draft vendor bill in Odoo.

**Warning:** This endpoint creates actual accounting records in the configured Odoo database. Use a test database during development.

### 3. Connect Odoo to the API

For local development with Odoo Online, install ngrok using its [official setup guide](https://ngrok.com/docs/getting-started/), configure your ngrok account token, and run the following in a separate terminal while Uvicorn is running:

```bash
ngrok http 8000
```

In Odoo, enable developer mode and navigate to **Settings → Technical → Server Actions**. Create a Server Action with the following configuration:

| Field | Value |
| --- | --- |
| Action Name | Generate Vendor Bill (API) |
| Model | Purchase Order (`purchase.order`) |
| Type | Send Webhook Notification |
| URL | `https://<ngrok-domain>/process-po?token=<webhook-secret>` |
| Fields | Order Reference (`name`) |

Create the contextual action if needed to make the action selectable in Studio. In the Purchase Order form, use Odoo Studio to add or configure a **Generate Vendor Bill (API)** button, select **Run a Server Action**, and assign the action created above. Restrict the action to authorized groups.

Click the button on an eligible purchase order and refresh the record to verify the new draft bill. Keep Uvicorn and ngrok running throughout the test.

### API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | Check API availability |
| GET | `/health` | Check application health |
| POST | `/process-po` | Retrieve, validate and generate a draft vendor bill |

The POST endpoint accepts either `po_number` (manual API requests) or `name` (Odoo webhook requests) in its JSON body. A valid `token` query parameter is required.

### Billing Validation

A purchase order is eligible when:

- Its state is `purchase` or `done`.
- It contains at least one actual product line.
- Every product line has received at least its ordered quantity.
- At least one product line has a positive `qty_to_invoice`.

These checks reject fully billed orders during sequential requests. They do not provide transactional duplicate protection for simultaneous requests.

### Project Structure

```text
Odoo-Po-Automation-V2/
├── api_server.py                         # API routes and workflow coordination
├── get_purchase_order.py                 # Odoo purchase order and line retrieval
├── validate_po.py                        # Billing eligibility checks
├── build_payload.py                      # Standardized purchase order data
├── create_vendor_bill.py                 # Native Odoo bill creation request
├── test_connection.py                    # Live Odoo API connection check
├── Odoo-Connection.postman_collection.json # Postman collection
├── requirements.txt                     # Python dependencies
├── project_tracker.md                    # Development notes
├── .gitignore
└── README.md
```

### Monitoring and limitations

Use the Uvicorn terminal and the [ngrok Traffic Inspector](http://localhost:4040) to inspect incoming requests and responses. Verify the resulting bill and purchase order relationship in Odoo.

The current implementation is a development proof of concept. It uses a query-string webhook secret, which can appear in request logs and Odoo chatter. Redact secrets, rotate exposed credentials, and stop the tunnel when not in use. Production deployment requires secure authentication, persistent hosting, access controls, concurrency protection and improved logging. Conditional button visibility should be configured separately in Odoo Studio; backend validation remains necessary regardless of visibility.

## Running Tests

Run the existing live connection check after configuring `.env`:

```bash
python test_connection.py
```

This script sends a read-only request to Odoo and displays the HTTP status and purchase order records. The repository also includes a Postman collection for API testing. No automated pytest suite or linter configuration is included in the current version.

Use Swagger UI to perform the following manual integration tests against a test database:

| Scenario | Expected result |
| --- | --- |
| Health check | `200 OK` |
| Missing or incorrect token with valid request body | `401 Unauthorized` |
| Invalid request body | `422 Unprocessable Entity` |
| Non-existent, unconfirmed or partially received PO | `400 Bad Request` |
| Fully billed PO | `400 Bad Request` |
| Eligible PO with valid token | `200 OK` and draft bill created in Odoo |
| Odoo HTTP request failure | `502 Bad Gateway` |

After a successful bill creation, verify the vendor, product quantities, prices, taxes, total amount and PO relationship. Repeat the request sequentially to confirm that no additional bill is created once all quantities are billed.

## Contributing

Proposed workflow: create a feature branch, keep changes focused, test against a development Odoo database, and submit a pull request describing the changes and test results. Never include credentials, private accounting data or local virtual environments in commits.

## License

No license file is included in the current project archive. Contact the project owner before redistributing or reusing the code. A license should be selected and added before public distribution.
