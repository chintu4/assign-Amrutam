# Amrutam Telemedicine Backend

Production-grade backend for Amrutam's telemedicine workflows with FastAPI, PostgreSQL, structured observability, and containerized deployment.

## What is included

- User lifecycle with JWT auth, role-based authorization, and MFA-ready user records
- Doctor availability, booking, consultation completion, prescriptions, and payments
- Search/filtering and admin analytics
- Audit logs and idempotent writes for critical operations
- Prometheus metrics, structured logs, and optional OpenTelemetry traces
- Docker, Docker Compose, Kubernetes manifests, and CI workflow

## Quick start

1. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

2. Configure environment variables:

```bash
cp .env.example .env
```

3. Start the API locally:

```bash
uvicorn app.main:app --reload
```

4. Run tests:

```bash
pytest
```

## Docker

```bash
docker compose up --build
```

## Documentation

- [Architecture](docs/architecture.md)
- [Threat Model](docs/threat-model.md)
- [Security Checklist](docs/security-checklist.md)
- [OpenAPI schema](docs/openapi.yaml)
- [GraphQL schema](schema.graphql)

## API surface

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `POST /api/v1/doctors`
- `POST /api/v1/doctors/{doctor_id}/availability`
- `GET /api/v1/search/doctors`
- `POST /api/v1/bookings`
- `POST /api/v1/consultations/{consultation_id}/complete`
- `POST /api/v1/consultations/{consultation_id}/prescriptions`
- `POST /api/v1/consultations/{consultation_id}/payments`
- `GET /api/v1/admin/analytics`

## Observability

- Metrics: `GET /api/v1/metrics`
- Health: `GET /api/v1/healthz`
- Readiness: `GET /api/v1/readyz`

