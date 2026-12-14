# Crop registration workflow

## Information to collect
Capture only information requested by the crop form: crop name, variety when available, sowing date, land area, and soil type.

## Recommended flow
1. Open **My Crops**.
2. Start a new crop record.
3. Select a supported crop or use the available custom option if the UI provides one.
4. Enter dates and area using the displayed units.
5. Review the details before saving.
6. Confirm that the saved crop appears in the crop list.

## Validation expectations
- Reject an empty crop name.
- Reject impossible or malformed dates.
- Prevent negative land area.
- Preserve entered values when server validation fails.
- Explain network failures and allow a safe retry.

Do not silently convert area units. Show the unit beside the field and preserve it consistently in the UI and API.
