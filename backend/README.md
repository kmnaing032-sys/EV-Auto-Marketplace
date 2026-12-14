# EV Auto Marketplace – Backend

Single-dealer Electric Vehicle (EV) Auto Marketplace backend built with **FastAPI**, **Async SQLAlchemy 2.x**, **PostgreSQL**, and **Alembic**.

## Architecture Overview

```text
backend/
├── app/
│   ├── api/v1/endpoints/   # Versioned API route handlers
│   ├── core/               # Config, security, logging, exceptions
│   ├── database/           # Async engine, session, base, dependencies
│   ├── models/             # SQLAlchemy 2.x ORM models
│   ├── schemas/            # Pydantic v2 request/response schemas
│   ├── crud/               # Data-access layer
│   ├── services/           # Business logic (auth, vehicles, inventory, orders, payments, notifications)
│   ├── middleware/         # Custom ASGI/FastAPI middleware
│   ├── utils/              # Shared utilities
│   ├── tests/              # Pytest async test suite
│   └── main.py             # FastAPI application entry point
├── alembic/                # Database migrations
├── scripts/                # Operational & seed scripts
├── .env.example            # Environment variable template
├── requirements.txt        # Pinned Python dependencies
└── Dockerfile              # Production container image
```
