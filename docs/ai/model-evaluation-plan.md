# Crop image model evaluation plan

## Evaluation objective
Measure whether the image classifier provides useful and appropriately cautious crop-health predictions across supported crop classes.

## Dataset separation
- Keep training, validation, and test images separated.
- Avoid near-duplicate images across splits.
- Record dataset version and class mapping for every evaluation.
- Document class imbalance and missing crop/disease combinations.

## Metrics
Report overall accuracy together with per-class precision, recall, and F1. Include a confusion matrix and test sample counts per class. Review false negatives and high-confidence incorrect predictions separately.

## Release gate
Do not promote a model based on accuracy alone. Require reproducible evaluation, documented limitations, and manual review of failure cases.
