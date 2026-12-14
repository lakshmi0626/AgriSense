# Test data management

Use synthetic identities, crop records, and diagnosis examples. Do not copy production farmer data into local development or public test fixtures.

Keep fixtures small, deterministic, and explicit about expected relationships. Create separate accounts for farmer, expert, and administrator authorization tests.

Use images with documented sources and permission for testing. Include representative formats and failure cases without embedding personal metadata.

Reset test databases between suites where appropriate. Do not commit local uploads, database dumps, or generated secrets.