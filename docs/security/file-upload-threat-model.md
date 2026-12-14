# Image upload threat model

## Assets
Uploaded leaf photographs, temporary upload files, model preprocessing buffers, and diagnosis results.

## Threats
- Oversized uploads exhaust memory or storage.
- Corrupt or crafted files trigger parser vulnerabilities.
- Path traversal or unsafe filenames affect storage.
- Private images leak through logs or public URLs.
- Repeated inference requests consume service capacity.

## Mitigations
Validate content and size, decode using maintained libraries, generate server-side filenames, store outside public static paths, restrict access, and rate-limit expensive operations.

## Verification
Test malformed files, large files, repeated requests, unauthorized retrieval, and cleanup of temporary files.