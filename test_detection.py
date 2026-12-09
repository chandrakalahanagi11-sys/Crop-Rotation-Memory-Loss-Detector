import unittest
from detection import detect_missing_years, analyse_rotation

class DetectionTests(unittest.TestCase):
    def test_detects_gap_and_uses_saved_explanation(self):
        fields = [{"field_id": 1, "farmer_name": "Ravi", "field_name": "Field A"}]
        records = [
            {"field_id": 1, "year": 2023},
            {"field_id": 1, "year": 2025},
        ]
        self.assertEqual(detect_missing_years(fields, records, [])[0]["missing_year"], 2024)
        confirmations = [{"field_id": 1, "missing_year": 2024, "reason": "Land was left fallow"}]
        self.assertEqual(
            detect_missing_years(fields, records, confirmations)[0]["reason"],
            "Land was left fallow",
        )

    def test_no_gap_for_consecutive_years(self):
        fields = [{"field_id": 1, "farmer_name": "Ravi", "field_name": "Field A"}]
        records = [{"field_id": 1, "year": 2023}, {"field_id": 1, "year": 2024}]
        self.assertEqual(detect_missing_years(fields, records, []), [])

    def test_repeated_crop(self):
        records = [
            {"year": 2023, "season": "Kharif", "crop_name": "Rice"},
            {"year": 2024, "season": "Kharif", "crop_name": "Rice"},
        ]
        self.assertEqual(analyse_rotation(records)["repeated_crops"], ["Rice"])

if __name__ == "__main__":
    unittest.main()
