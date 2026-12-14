# Environment configuration guide

Start from the repository's `.env.example` and create a local `.env`. Never commit real credentials.

## Configuration rules
- Generate a unique, high-entropy JWT secret for each environment.
- Use a dedicated database account with only required permissions.
- Keep optional AI-provider credentials unset unless intentionally enabled.
- Configure allowed frontend origins explicitly for deployed environments.
- Keep development, staging, and production values separate.

## Verification
Confirm required variables are present and placeholder secrets are not used outside local development. Do not print secret values in logs or support tickets.
