# Threat Model

## Assets

- Patient identity and contact data
- Consultation notes, prescriptions, and payment status
- Doctor credentials and availability
- Audit logs and analytics data
- JWT signing secrets and encryption keys

## Attack surface

- Public REST endpoints
- Authentication and authorization flows
- Booking and prescription write paths
- Metrics and readiness endpoints
- Container images and dependency supply chain

## Key threats and mitigations

- Credential stuffing and brute force: rate limiting, strong password policy, MFA-ready accounts, account lockout policies.
- Broken access control: role-based dependencies and ownership checks on write endpoints.
- Replay of booking requests: idempotency keys and request-hash comparison.
- Double booking: row locking on slot selection and transactional slot state updates.
- Injection attacks: ORM parameterization, schema validation, and strict request models.
- Sensitive data exposure: TLS, encrypted secrets, least-privilege DB access, and audit logs.
- Dependency compromise: CI scanning via pinned dependency installation and repeatable builds.
- Observability abuse: protect metrics endpoints at the ingress layer in production.

## Data classification

- Public: health checks, service metadata
- Internal: doctor availability summaries, service metrics
- Confidential: patient profiles, consultations, prescriptions, payments
- Restricted: JWT secrets, encryption keys, any MFA secret material
