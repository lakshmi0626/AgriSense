# API rate limit policy

Prioritize login attempts, image diagnosis, consultation creation, and other expensive or abuse-prone endpoints.

Choose limits using expected usage and service capacity. Apply limits by authenticated account where possible and use appropriate safeguards for anonymous traffic.

Return a consistent rate-limit response and, where supported, a retry-after hint. The frontend should explain that the user should wait rather than repeatedly resubmit.

Document configured limits, storage backend, deployment assumptions, and monitoring for false positives. Keep secrets out of rate-limit logs.