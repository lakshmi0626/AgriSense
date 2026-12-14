# Crop image AI test cases

## Input coverage
Test valid JPEG and PNG images, unsupported extensions, corrupt bytes, empty uploads, oversized files, tiny dimensions, and unusual image orientation.

## Prediction coverage
Test known supported classes, ambiguous images, low-confidence samples, and model-unavailable behavior.

## Safety coverage
Ensure uncertain predictions are not presented as confirmed diagnoses. Confirm that the response does not invent pesticide dosage instructions.

Store test image provenance and permitted-use notes. Keep a fixed evaluation set separate from training data.