# Prompts Used for Customer CRUD API Project

## Prompt 1: Create CRUD API with FastAPI and Pydantic

**Date:** May 17, 2026

"have to create a CRUD API on customer details using python3.14.3 and fastapi. Here are the customer details - firstname, lastname, email, phone, address, city, state, zip. Here firstname, email, phone are mandatory values. create a pydantic model for the customer and use this data model to perform all the CRUD operations."

**Outcome:**
- Created Pydantic data models (CustomerBase, CustomerCreate, CustomerUpdate, CustomerResponse)
- Implemented complete CRUD service layer with business logic
- Built FastAPI router with 5 endpoints (Create, Read All, Read One, Update, Delete)
- Pre-populated mock data store with sample customers
- Added validation for mandatory fields and email/phone formats

---

## Prompt 2: Server Setup and Postman Testing

**Date:** May 17, 2026

"how to start the fastapi server and test all operations locally using postman"

**Outcome:**
- Provided step-by-step instructions to start the uvicorn server
- Listed all 5 CRUD endpoints with example payloads
- Included validation test cases for error handling
- Documented expected status codes and response formats

---

## Prompt 3: Create .gitignore File

**Date:** May 17, 2026

"create a .gitignore file. Add all the common gitigore statements in the file"

**Outcome:**
- Created comprehensive .gitignore with patterns for:
  - Python artifacts (__pycache__, *.pyc, *.egg-info)
  - Virtual environments (.venv, venv, env)
  - IDE settings (.vscode, .idea)
  - Testing & coverage (.pytest_cache, .coverage)
  - Environment files (.env)
  - Database files (*.db, *.sqlite)
  - OS files (.DS_Store)

---

## Prompt 4: Create API Setup and Testing Documentation

**Date:** May 17, 2026

"create a .md file and add instructions on how to start the server and test all operations locally using postman"

**Outcome:**
- Created API_SETUP_AND_TESTING.md with comprehensive guide
- Included dependency installation steps
- Documented all 5 CRUD operations with request/response examples
- Added validation and error handling test cases
- Included mock data reference and troubleshooting section
- Created API endpoints summary table

---

## Prompt 5: Add Quick Links to Documentation

**Date:** May 17, 2026

"add the swagger doc and health check link in the .md file as well"

**Outcome:**
- Added "Quick Links" section to API_SETUP_AND_TESTING.md
- Created convenient table with direct links to:
  - Swagger UI: http://127.0.0.1:8000/docs
  - ReDoc: http://127.0.0.1:8000/redoc
  - Health Check: http://127.0.0.1:8000/health
- Enhanced Step 3 with detailed descriptions of each resource

---

## Prompt 6: Document All Prompts

**Date:** May 17, 2026

"add the prompts that i used so far in the prompts.md file"

**Outcome:**
- Created comprehensive prompts.md documenting all user requests
- Listed chronological order of prompts with outcomes
- Provided reference for project evolution and requirements

---

## Project Summary

**Customer CRUD API** built with:
- **Framework:** FastAPI 0.104+
- **Python Version:** 3.14.3+
- **Data Validation:** Pydantic with email validation
- **Testing:** pytest with 19 unit tests (all passing)
- **Mock Data:** Pre-populated with 3 sample customers
- **Documentation:** Swagger UI, ReDoc, and setup guide

**Key Files:**
- `app/models/customer.py` – Pydantic data models
- `app/services/customer_service.py` – Business logic
- `app/routers/customers.py` – API endpoints
- `app/data/mock_store.py` – In-memory data store
- `tests/test_customers.py` – 19 comprehensive unit tests
- `API_SETUP_AND_TESTING.md` – Complete setup and testing guide
- `.gitignore` – Git ignore patterns