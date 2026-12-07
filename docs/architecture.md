# Architecture - Bank Fraud Detection System

## Overview
Greenfield full-stack application for real-time bank fraud detection, built with Angular (frontend), FastAPI (backend), PostgreSQL (persistence), scikit-learn (ML), and Docker Compose (infra).

The repository was empty except for OpenCode agent definitions; all application code is created under this architecture.

## High-level components
- **frontend/**: Angular SPA (standalone components) consuming FastAPI REST API.
- **backend/**: FastAPI app with layered architecture:
  - `app/api/` routers (auth, transactions, fraud, alerts, ml, dashboard, audit, users)
  - `app/core/` config, security, db session, logging
  - `app/schemas/` Pydantic DTOs
  - `app/services/` business logic
  - `app/models/` SQLAlchemy ORM (owned by DB engineer)
  - `app/ml/` ML engine (owned by ML engineer)
  - `app/repositories/` data access
- **database**: PostgreSQL 16 with Alembic migrations.
- **ml artifacts**: persisted model files under `backend/models/` (volume-mounted).

## Communication
- Frontend <-> Backend: REST over HTTP, JSON, JWT Bearer auth.
- Backend <-> DB: SQLAlchemy + psycopg (async not required; sync session).
- ML inference runs in-process within backend.

## Key flows
1. Receive transaction -> validate -> fetch history -> feature engineering -> inference -> risk score -> classify -> persist FraudAnalysis -> alert if needed -> update dashboard.

## Classifications
- APROBADA (approved)
- SOSPECHOSA (suspicious)
- FRAUDULENTA (fraudulent)

Thresholds configurable via env/settings.

## Security
- JWT auth, role-based authorization (admin, analyst, viewer).
- bcrypt password hashing.
- Input validation via Pydantic.
- SQL injection protection via ORM.
- Audit logging.

## Docker
Services: frontend (nginx), backend (uvicorn), database (postgres). Internal network. Persistent volumes for pgdata and ml models.
