# Crop image input validation

## Validation stages
1. Check that an upload exists and is a supported image format.
2. Enforce a documented maximum upload size.
3. Decode the image safely and reject corrupt files.
4. Normalize orientation before image processing.
5. Check dimensions and reject images too small for reliable preprocessing.
6. Apply project image-quality checks before inference.

## Failure responses
Return a clear validation error that tells the client whether to choose another file or retry. Do not expose stack traces or internal filesystem paths.

## Privacy
Process only the image required for diagnosis. Do not log raw image bytes, authentication tokens, or unnecessary personal information.
