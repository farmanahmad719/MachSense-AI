import unittest
from scripts.ranking_contract import validate_output


class OutputTests(unittest.TestCase):
    row = dict(
        model_id="RF-U-F1-1h-A",
        horizon_hours=1,
        score=0.0,
        score_type="positive_class_score",
        data_available=True,
        model_version="v1",
        calibration_status="uncalibrated",
    )

    def test_zero_and_missing(self):
        self.assertTrue(validate_output(self.row))
        self.assertTrue(validate_output(dict(self.row, data_available=False, score=None)))

    def test_invalid_values(self):
        for x in [None, True, float("nan"), float("inf"), -1, 1.1]:
            with self.assertRaises(ValueError):
                validate_output(dict(self.row, score=x))

    def test_metadata(self):
        for changes in [
            dict(data_available=False),
            dict(horizon_hours=6),
            dict(model_version="v2"),
            dict(score_type="probability"),
            dict(calibration_status="calibrated"),
            dict(extra=1),
        ]:
            with self.assertRaises(ValueError):
                validate_output(dict(self.row, **changes))

    def test_signed_margins(self):
        for family, kind in [("LR", "decision_margin"), ("XGB", "raw_margin")]:
            self.assertTrue(
                validate_output(
                    dict(self.row, model_id=family + "-B-F2-1h-B", score=-3.0, score_type=kind)
                )
            )
