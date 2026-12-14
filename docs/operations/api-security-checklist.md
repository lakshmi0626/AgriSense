# API security checklist

## Authentication and authorization
- Require authentication for private farmer, expert, and administrator data.
- Enforce role checks on the server for every privileged operation.
- Verify ownership before returning or modifying a farmer's crop and diagnosis records.
- Reject expired, malformed, or incorrectly signed tokens.

## Request handling
- Validate request bodies and query parameters with schemas.
- Apply upload limits and rate limits to expensive endpoints.
- Use parameterized database access through the ORM.
- Return safe error messages without tracebacks.

## Operational controls
Use HTTPS in deployed environments, restrict CORS to trusted origins, rotate credentials after suspected exposure, and review security-sensitive changes before merging.
