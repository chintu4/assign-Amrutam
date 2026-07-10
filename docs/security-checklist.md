# Security Checklist

- Passwords are hashed with bcrypt.
- JWTs are signed with a secret from environment variables.
- MFA fields are present in the data model and can be enabled per user.
- Role-based access control is enforced by dependency injection.
- Booking requests require an idempotency key.
- All mutating operations write audit logs.
- Request bodies are validated with Pydantic.
- ORM parameterization is used for database access.
- Secrets are loaded from environment variables, not committed to source.
- Container images run from an official base image and install dependencies reproducibly.
- CI runs tests and linting on every push and pull request.
- Production should terminate TLS at the ingress or load balancer.
- Production should enable secret rotation and dependency scanning.
