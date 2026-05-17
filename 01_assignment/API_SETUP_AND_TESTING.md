# FastAPI Customer CRUD API - Local Setup and Testing Guide

This guide walks you through starting the FastAPI server and testing all CRUD operations using Postman.

---

## Prerequisites

- Python 3.14.3 or higher
- Postman (download from [postman.com](https://www.postman.com/downloads/))
- Project dependencies installed

---

## Quick Links (After Server Starts)

Once the server is running on `http://127.0.0.1:8000`, access these immediately:

| Link | Purpose |
|------|---------|
| [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) | 📚 Swagger UI – Interactive API documentation with "Try it out" |
| [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc) | 📖 ReDoc – Clean, readable documentation |
| [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health) | 💓 Health Check – Verify API is running |

---

## Step 1: Install Dependencies

From the project root directory, run:

```bash
python -m pip install -r requirements.txt
```

This installs:
- `fastapi[standard]`
- `uvicorn[standard]`
- `pydantic[email]`
- `pytest`
- `httpx`
- `requests`

---

## Step 2: Start the FastAPI Server

From the project root directory, run:

```bash
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Expected output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

The server runs with auto-reload enabled, so code changes automatically restart it.

---

## Step 3: Verify Server is Running

Open a browser and navigate to any of the following:

- **Swagger UI (Interactive API docs):** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
  - Full interactive documentation with "Try it out" feature
  - Test all endpoints directly from the browser
  
- **ReDoc (Alternative docs):** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
  - Clean, readable alternative documentation view
  
- **Health Check:** [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)
  - Quick status check of the API

**Health check response:**
```json
{"status": "ok"}
```

---

## Step 4: Import Postman Collection (Optional)

If you want to use a pre-built collection, you can import it directly into Postman, or manually create requests using the instructions below.

**Base URL for all requests:**
```
http://127.0.0.1:8000
```

---

## Step 5: Test All CRUD Operations in Postman

### A. Create Customer (POST)

**Request:**
- **Method:** POST
- **URL:** `http://127.0.0.1:8000/customers/`
- **Headers:** `Content-Type: application/json`
- **Body (raw JSON):**
```json
{
  "firstname": "John",
  "lastname": "Doe",
  "email": "john.doe@example.com",
  "phone": "+1-555-1234",
  "address": "10 Main St",
  "city": "Austin",
  "state": "TX",
  "zip_code": "73301"
}
```

**Expected Response:**
- **Status:** 201 Created
- **Response body:**
```json
{
  "id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "firstname": "John",
  "lastname": "Doe",
  "email": "john.doe@example.com",
  "phone": "+1-555-1234",
  "address": "10 Main St",
  "city": "Austin",
  "state": "TX",
  "zip_code": "73301"
}
```

**💡 Tip:** Copy the returned `id` for use in subsequent requests.

---

### B. List All Customers (GET)

**Request:**
- **Method:** GET
- **URL:** `http://127.0.0.1:8000/customers/`

**Expected Response:**
- **Status:** 200 OK
- **Response body:** Array of all customers
```json
[
  {
    "id": "a1b2c3d4-0001-0001-0001-000000000001",
    "firstname": "Alice",
    "lastname": "Smith",
    "email": "alice.smith@example.com",
    "phone": "+1-555-0101",
    "address": "100 Maple Street",
    "city": "Springfield",
    "state": "IL",
    "zip_code": "62701"
  },
  ...
]
```

---

### C. Get Customer by ID (GET)

**Request:**
- **Method:** GET
- **URL:** `http://127.0.0.1:8000/customers/{id}`
  - Replace `{id}` with an actual customer ID (e.g., from Step A)

**Expected Response (Valid ID):**
- **Status:** 200 OK
- **Response body:** Single customer record

**Expected Response (Invalid ID):**
- **Status:** 404 Not Found
- **Response body:**
```json
{"detail": "Customer with id 'invalid-id' not found."}
```

---

### D. Update Customer (PUT)

**Request:**
- **Method:** PUT
- **URL:** `http://127.0.0.1:8000/customers/{id}`
  - Replace `{id}` with an actual customer ID
- **Headers:** `Content-Type: application/json`
- **Body (raw JSON):**
```json
{
  "firstname": "Johnny",
  "lastname": "Doe",
  "email": "johnny.doe@example.com",
  "phone": "+1-555-8888",
  "address": "20 Main St",
  "city": "Dallas",
  "state": "TX",
  "zip_code": "75001"
}
```

⚠️ **Important:** The `firstname`, `email`, and `phone` fields are mandatory even during updates.

**Expected Response:**
- **Status:** 200 OK
- **Response body:** Updated customer record with same ID

---

### E. Delete Customer (DELETE)

**Request:**
- **Method:** DELETE
- **URL:** `http://127.0.0.1:8000/customers/{id}`
  - Replace `{id}` with an actual customer ID

**Expected Response:**
- **Status:** 204 No Content
- **Response body:** (empty)

**Verify deletion:** Perform a GET request on the same ID—it should return 404.

---

## Step 6: Test Validation and Error Handling

### Test Missing Mandatory Fields

**Create without `firstname`:**
```json
{
  "lastname": "Doe",
  "email": "test@example.com",
  "phone": "+1-555-1234"
}
```
**Expected:** 422 Unprocessable Entity

**Create without `email`:**
```json
{
  "firstname": "John",
  "lastname": "Doe",
  "phone": "+1-555-1234"
}
```
**Expected:** 422 Unprocessable Entity

**Create without `phone`:**
```json
{
  "firstname": "John",
  "lastname": "Doe",
  "email": "test@example.com"
}
```
**Expected:** 422 Unprocessable Entity

---

### Test Invalid Email

**Create with malformed email:**
```json
{
  "firstname": "John",
  "lastname": "Doe",
  "email": "not-an-email",
  "phone": "+1-555-1234"
}
```
**Expected:** 422 Unprocessable Entity

---

### Test Invalid Phone

**Create with illegal phone characters:**
```json
{
  "firstname": "John",
  "lastname": "Doe",
  "email": "john@example.com",
  "phone": "abc-PHONE"
}
```
**Expected:** 422 Unprocessable Entity

Valid phone formats include: digits, spaces, `+`, `-`, `.`, `(`, `)`

---

### Test Non-Existent ID

**PUT on non-existent ID:**
- **Method:** PUT
- **URL:** `http://127.0.0.1:8000/customers/ghost-id`
- **Body:** Valid customer JSON

**Expected:** 404 Not Found

**DELETE on non-existent ID:**
- **Method:** DELETE
- **URL:** `http://127.0.0.1:8000/customers/ghost-id`

**Expected:** 404 Not Found

---

## Mock Data

The API pre-populates with three sample customers on startup:

1. **Alice Smith** - Full details
2. **Bob Johnson** - Full details
3. **Carol** - Minimal details (no lastname, address, zip)

These are available immediately via the GET `/customers/` endpoint.

---

## Running Unit Tests

To verify the entire API locally with automated tests:

```bash
python -m pytest tests/ -v
```

**Expected output:**
```
tests/test_customers.py::test_health_check PASSED
tests/test_customers.py::test_create_customer_success PASSED
...
======================== 19 passed in 1.05s ========================
```

All 19 tests cover CRUD operations, validation, and error handling.

---

## API Endpoints Summary

| Method | Endpoint | Purpose | Status |
|--------|----------|---------|--------|
| POST | `/customers/` | Create customer | 201 |
| GET | `/customers/` | List all customers | 200 |
| GET | `/customers/{id}` | Get by ID | 200 / 404 |
| PUT | `/customers/{id}` | Update customer | 200 / 404 |
| DELETE | `/customers/{id}` | Delete customer | 204 / 404 |
| GET | `/health` | Health check | 200 |

---

## Troubleshooting

**Server won't start:**
- Ensure port 8000 is not in use: `netstat -ano | findstr :8000` (Windows)
- Kill the process if needed: `taskkill /PID <PID> /F`

**Import errors in Postman:**
- Verify all dependencies are installed: `pip list | grep -E 'fastapi\|uvicorn\|pydantic'`
- Ensure Python version ≥ 3.14.3: `python --version`

**Validation errors (422):**
- Check that `firstname`, `email`, `phone` are present and valid
- Email must be a valid format (name@domain.com)
- Phone must contain only digits, spaces, and `+ - . ( )`

---

## Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Postman Documentation](https://learning.postman.com/)
