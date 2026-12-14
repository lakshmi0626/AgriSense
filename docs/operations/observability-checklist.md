# Service observability checklist

## Backend
Monitor request volume, latency, error rate, database connectivity, and dependency failures.

## AI service
Monitor inference latency, failure rate, low-confidence rate, and unsupported input frequency. Avoid logging raw images or personal data.

## Frontend
Capture client-side errors without collecting unnecessary form content or authentication tokens.

## Alerts
Set thresholds based on observed baselines and service objectives. Route alerts to a responsible maintainer and document the first-response action.

Use request IDs to correlate service logs while avoiding user-identifying values.