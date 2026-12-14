# Confidence and abstention policy

## Principle
The model must be allowed to say that an image is inconclusive. A forced top-class answer can mislead farmers.

## Expected behavior
- Define and version the confidence threshold using validation data.
- Treat the threshold as a product safety setting, not an arbitrary UI constant.
- When confidence is below threshold, show an inconclusive state.
- Offer a retake suggestion and expert-verification path where available.
- Preserve the raw score for evaluation while explaining it carefully to users.

## Monitoring
Track low-confidence rates by crop class and image-quality category. Investigate shifts after model or preprocessing changes.

Confidence is not the probability that a treatment will work and must never be presented as a guarantee.
