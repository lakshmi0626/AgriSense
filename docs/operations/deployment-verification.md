# Deployment verification checklist

## Before deployment
- Confirm required environment variables are configured.
- Build the frontend and verify the production bundle.
- Run backend and AI-service test suites.
- Apply database migrations using the release procedure.
- Review dependency and container changes.

## After deployment
- Check the backend health endpoint.
- Confirm the frontend loads over HTTPS.
- Verify database connectivity.
- Test login and role-based navigation with non-production accounts.
- Upload a permitted sample image and verify the expected AI response path.
- Review logs for startup errors without exposing user data.

Document the previous release identifier and database migration compatibility plan before deployment.
