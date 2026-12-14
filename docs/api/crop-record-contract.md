# Crop record API expectations

Crop records must be associated with the authenticated farmer. The server must derive or verify ownership from the authenticated identity rather than trusting a farmer identifier from an untrusted request.

Validate crop name, optional variety, sowing date, land area, and soil fields according to the implemented schema. Reject invalid dates and non-positive area values when area is required.

For each implemented route, document method, path, authentication requirement, request schema, response schema, and common validation errors.

Tests should include ownership isolation, malformed values, empty records, and successful create/read/update flows.