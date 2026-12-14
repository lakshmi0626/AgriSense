# API error response guidelines

Errors should be predictable, actionable, and safe to display. Avoid leaking stack traces, SQL details, filesystem paths, tokens, or environment values.

Document validation, authentication, authorization, not-found, rate-limit, dependency-unavailable, and unexpected-server errors according to the application's actual response format.

Show a useful message, preserve recoverable form input, and offer retry only when retrying is safe. Avoid infinite retries for invalid requests.

When changing error schemas, update frontend handling, API documentation, and tests in the same change.