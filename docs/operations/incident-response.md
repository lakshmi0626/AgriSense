# Incident response runbook

## Triage
Classify the incident as availability, data integrity, security/privacy, or AI-result quality. Record start time, affected service, symptoms, and current impact.

## Containment
- For credential exposure, revoke and rotate affected credentials.
- For suspicious traffic, apply the approved rate-limit or access-control response.
- For unsafe model behavior, disable or roll back the affected model path using deployment controls.
- Preserve relevant logs while avoiding unnecessary personal data.

## Recovery
Restore service from a known-good release, validate health checks, and verify data integrity.

## Follow-up
Write a blameless review with timeline, root cause, user impact, corrective actions, owners, and due dates.
