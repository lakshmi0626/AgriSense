# Photo diagnosis API contract

Document the implemented multipart upload route, accepted image formats, maximum upload size, and authentication requirement from the AI service and backend routers.

Describe the actual response fields for predicted class, confidence, and guidance. Do not invent fields that are not returned by the current service.

Specify responses for unsupported format, corrupt image, oversized file, model unavailable, and low-confidence output.

Do not include raw image bytes or private farmer details in logs. Use synthetic examples in API documentation.