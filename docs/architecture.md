# Architecture Overview

## Goals

The system is designed for 100k daily consultations with p95 read latency below 200ms, write latency below 500ms, 99.95% availability, and strict auditability for clinical workflows. The implementation uses a modular FastAPI service with PostgreSQL as the source of truth and optional observability/export pipelines for metrics, logs, and traces.

## High-level architecture

```mermaid
flowchart LR
  Client[Web / Mobile Clients] --> Edge[API Gateway / Ingress]
  Edge --> API[FastAPI App]
  API --> DB[(PostgreSQL)]
  API --> Metrics[Prometheus]
  API --> Logs[Structured Logs]
  API --> Traces[OpenTelemetry]
  API --> Jobs[Background Jobs / Outbox]
  Jobs --> DB
  Jobs --> Notifications[Email / SMS / Push]
```

The API layer contains authentication, doctor management, booking, consultation, prescription, payment, search, and analytics routers. PostgreSQL stores transactional data and the audit trail. Prometheus scrapes `/metrics`; OpenTelemetry is enabled through environment flags; logs are emitted as JSON for downstream aggregation.

## Data flow

1. The client authenticates and receives a JWT.
2. A patient selects an available slot and sends a booking request with an idempotency key.
3. The booking service locks the slot row, checks availability, writes the consultation, updates slot state, and records the idempotency response.
4. The doctor completes the consultation and adds prescriptions or payment records.
5. All write operations emit audit records.
6. Analytics queries aggregate from the operational tables for near-real-time reporting.

## Booking sequence

```mermaid
sequenceDiagram
  autonumber
  participant P as Patient
  participant API as FastAPI
  participant DB as PostgreSQL

  P->>API: POST /bookings (Idempotency-Key)
  API->>DB: BEGIN; SELECT slot FOR UPDATE
  DB-->>API: slot available
  API->>DB: INSERT consultation
  API->>DB: UPDATE slot status = booked
  API->>DB: INSERT idempotency_record
  API->>DB: INSERT audit_log
  API-->>P: 201 consultation
```

## ER model

```mermaid
erDiagram
  users ||--o| profiles : has
  users ||--o| doctors : is
  doctors ||--o{ availability_slots : owns
  users ||--o{ consultations : books
  doctors ||--o{ consultations : performs
  consultations ||--o{ prescriptions : includes
  consultations ||--o| payments : settles
  users ||--o{ audit_logs : generates
  users ||--o{ idempotency_records : submits
```

## Retry and backoff

Non-idempotent workflows use at-most-once handling by default. External integrations, reminders, and exports should use exponential backoff with jitter: 100ms, 250ms, 500ms, 1s, 2s, capped at 5 attempts. Booking requests are idempotent and safe to retry using the same idempotency key.

## Partitioning and caching

The system keeps write-heavy transactional records in PostgreSQL with partitioning candidates by time for consultations, audit logs, and metrics rollups. Doctors and availability are read-heavy and good candidates for Redis caching with short TTLs and cache invalidation on slot mutations. Search queries should use indexed filters and, if needed later, a denormalized search index.

## Concurrency and transactions

Booking uses a row lock on the selected availability slot, then writes the consultation and updates the slot in the same transaction. This avoids double booking and keeps the booking state consistent. The idempotency record is committed in the same transaction so repeated submissions return the same response.

## Saga and async jobs

Long-running side effects such as reminder delivery, receipt generation, and analytics export should be handled by an outbox-backed worker. The API writes an outbox event in the same transaction as the business change, and the worker retries delivery independently with backoff.

## Backup and disaster recovery

PostgreSQL backups should use daily full backups with continuous WAL archiving. Target RPO is 15 minutes and RTO is 1 hour. Restore drills should be automated and run periodically in staging. Object and artifact backups should be stored in a separate region.

## Security notes

The design assumes TLS everywhere, least-privilege service credentials, RBAC at the API layer, encrypted secrets in environment variables or managed secret stores, password hashing with bcrypt, and audit logging for all mutating operations. MFA support is represented in the data model and can be enabled per account.
