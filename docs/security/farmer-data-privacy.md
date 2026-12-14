# Farmer data privacy safeguards

## Data minimization
Collect only the profile and crop information needed for the application's features. Explain why optional information is requested.

## Access
Enforce farmer ownership in backend queries. Experts should access only consultation information they are authorized to see. Administrator privileges should be scoped and auditable.

## Storage and transport
Use HTTPS in deployed environments, protect database credentials, and restrict access to stored images and backups.

## Logging and retention
Avoid logging passwords, tokens, raw images, and unnecessary personal details. Define retention and deletion behavior before production use.