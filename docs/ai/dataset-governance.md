# Crop image dataset governance

## Dataset record
For each dataset version, record its source, collection date, permitted use, crop classes, label process, image count, and known limitations.

## Label quality
- Use a documented label taxonomy.
- Record who reviewed labels and how disagreements were resolved.
- Keep uncertain samples marked as uncertain rather than inventing labels.
- Recheck labels for classes with frequent model errors.

## Privacy and rights
Use only images the project is permitted to process and use for model development. Remove identifying metadata when unnecessary. Respect deletion requests and applicable data-retention requirements.

## Reproducibility
Store dataset version identifiers and preprocessing configuration with each model evaluation.
