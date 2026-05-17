"""FastAPI application entry point.

Run the server with::

    uvicorn app.main:app --reload

The API documentation is available at:
- Swagger UI : http://127.0.0.1:8000/docs
- ReDoc       : http://127.0.0.1:8000/redoc
"""

from __future__ import annotations

import logging
import logging.config

from fastapi import FastAPI

from app.routers.customers import router as customers_router

# ---------------------------------------------------------------------------
# Logging configuration
# ---------------------------------------------------------------------------

LOGGING_CONFIG: dict = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "default",
        },
    },
    "root": {
        "level": "INFO",
        "handlers": ["console"],
    },
}

logging.config.dictConfig(LOGGING_CONFIG)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Application factory
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Customer CRUD API",
    description=(
        "A RESTful API for managing customer records. "
        "Supports Create, Read, Update, and Delete operations."
    ),
    version="1.0.0",
)

app.include_router(customers_router)


@app.get("/health", tags=["health"], summary="Health check")
def health_check() -> dict[str, str]:
    """Return the health status of the API.

    Returns:
        A dictionary with a ``status`` key set to ``"ok"``.
    """
    return {"status": "ok"}


logger.info("Customer CRUD API started.")
