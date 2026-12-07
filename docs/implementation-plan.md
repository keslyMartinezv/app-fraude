# Implementation Plan

## Phases
1. Analysis (done): repo empty/greenfield.
2. Contracts (done): docs/*.
3. Parallel implementation:
   - Database Engineer: SQLAlchemy models + Alembic migrations.
   - ML Engineer: synthetic data, training, inference, artifacts.
   - DevOps Engineer: Dockerfiles, compose, env.
   - Backend Developer: services, endpoints, auth, integration.
   - Frontend Developer: Angular app, components, services.
4. Integration: wire contracts, resolve incompatibilities.
5. QA: tests, review.
6. Delivery: docs, final.

## Task ownership
- backend/: Backend Developer (services/api/schemas/core), Database Engineer (models/migrations), ML Engineer (app/ml, models artifacts).
- frontend/: Frontend Developer.
- docker-compose.yml, Dockerfiles, .env.example, .dockerignore: DevOps Engineer.
- docs/: Software Architect.

## Dependencies
- Backend depends on DB models and ML inference interface.
- Frontend depends on API contracts.
- DevOps depends on service commands.

## Risk notes
- No local Docker/node/git; verification limited to Python syntax and unit tests where possible.
- Python 3.15 local; Docker will use Python 3.11 for compatibility.
- ML metrics must be computed, not invented.
