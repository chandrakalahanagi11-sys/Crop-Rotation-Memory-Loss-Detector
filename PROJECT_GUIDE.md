# Demonstration and testing guide

Use fictional/sample data for a classroom demonstration.

## Suggested test sequence

1. Register farmer `Ravi`, field `Field A`.
2. Add crop record: 2023 / Kharif / Rice.
3. Add crop record: 2025 / Rabi / Wheat.
4. Confirm that 2024 appears as a missing year.
5. Save the explanation `Land was left fallow`.
6. Confirm that the gap remains visible with the saved explanation and the unexplained Missing Records count decreases.
7. Open View Crop History and confirm both crop records are listed.
8. Download the crop-history CSV.
9. Open Rotation Analysis and review the basic suggestion and chart.
10. Add another field and repeat the test to verify field-specific gap detection.

## What to explain during the demonstration

- The system maintains crop history for each farmer's field.
- It checks for calendar-year gaps between recorded years.
- It asks the farmer to explain a gap instead of assuming what happened.
- The explanation is stored in the database.
- The dashboard distinguishes unexplained gaps from gaps with a saved explanation.

## Known boundaries

- A year is considered recorded if at least one season has a crop record for that field.
- This prototype does not infer a missing crop name.
- It does not connect to live agricultural or weather datasets.
- Rotation suggestions are simple educational examples, not expert agronomy.
