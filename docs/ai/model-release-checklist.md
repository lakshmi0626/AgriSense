# Crop model release checklist

- [ ] Dataset source and usage permissions are documented.
- [ ] Dataset version and class mapping are recorded.
- [ ] Train, validation, and test splits are isolated.
- [ ] Per-class precision, recall, and F1 are reviewed.
- [ ] Confusion matrix and failure cases are reviewed.
- [ ] Confidence threshold is selected using validation data.
- [ ] Low-confidence behavior is verified.
- [ ] Model artifact and preprocessing configuration are versioned.
- [ ] Rollback path is documented.
- [ ] Farmer-facing limitations are clear.

Do not release a model solely because overall accuracy increased. Review errors that could cause harmful farmer decisions.