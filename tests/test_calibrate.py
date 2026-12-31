import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "estimate-vs-actual" / "scripts" / "calibrate.py"
sys.path.insert(0, str(SCRIPT.parent))
import calibrate  # noqa: E402

FIELDS = ["id", "tier", "est_hours", "act_hours", "est_tokens", "act_tokens"]


def rows(*items):
    return [dict(zip(FIELDS, map(str, item))) for item in items]


class Calibrate(unittest.TestCase):
    def test_median_ratio_per_tier(self):
        out = calibrate.calibrate(
            rows(
                (1, "small", 1, 2, 100, 100),
                (2, "small", 2, 2, 100, 300),
                (3, "small", 1, 3, 100, 200),
            )
        )
        self.assertEqual(out["small"]["hours"]["median_ratio"], 2.0)
        self.assertEqual(out["small"]["tokens"]["median_ratio"], 2.0)
        self.assertEqual(out["small"]["hours"]["rows"], 3)

    def test_tiers_are_separate(self):
        out = calibrate.calibrate(
            rows((1, "small", 1, 1, 1, 1), (2, "large", 1, 4, 1, 4))
        )
        self.assertEqual(out["small"]["hours"]["median_ratio"], 1.0)
        self.assertEqual(out["large"]["hours"]["median_ratio"], 4.0)

    def test_missing_or_zero_values_are_skipped_not_guessed(self):
        out = calibrate.calibrate(
            rows(
                (1, "small", 1, 2, 1, 1),
                (2, "small", "", 5, 1, 1),
                (3, "small", 0, 5, 1, 1),
                (4, "small", "x", 5, 1, 1),
            )
        )
        self.assertEqual(out["small"]["hours"]["rows"], 1)
        self.assertEqual(out["small"]["hours"]["skipped"], 3)
        self.assertEqual(out["small"]["hours"]["median_ratio"], 2.0)

    def test_blank_tier_is_unknown(self):
        out = calibrate.calibrate(rows((1, "", 1, 2, 1, 2)))
        self.assertIn("unknown", out)

    def test_cli_prints_and_exits_zero(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "s.csv"
            with path.open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(FIELDS)
                w.writerow([1, "medium", 2, 3, 10, 20])
            r = subprocess.run(
                [sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True
            )
        self.assertEqual(r.returncode, 0)
        self.assertIn("medium", r.stdout)
        self.assertIn("x1.5", r.stdout)

    def test_cli_usage_and_unreadable_file(self):
        self.assertEqual(
            subprocess.run(
                [sys.executable, str(SCRIPT)], capture_output=True
            ).returncode,
            3,
        )
        self.assertEqual(
            subprocess.run(
                [sys.executable, str(SCRIPT), "/nonexistent.csv"], capture_output=True
            ).returncode,
            3,
        )


if __name__ == "__main__":
    unittest.main()
