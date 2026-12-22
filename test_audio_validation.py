import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import soundfile as sf

import psychoacoustics as pa


class AudioValidationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "test.wav"
        self.sr = 22050

    def write_tone(self, seconds, amplitude):
        t = np.arange(round(self.sr * seconds)) / self.sr
        sf.write(self.path, amplitude * np.sin(2 * np.pi * 440 * t),
                 self.sr, subtype="FLOAT")

    def test_short_and_silent_cli_errors(self):
        for seconds, amplitude, message in (
            (0.3, 0.5, "too short"),
            (10, 0, "silent"),
        ):
            with self.subTest(seconds=seconds):
                self.write_tone(seconds, amplitude)
                result = subprocess.run(
                    [sys.executable, "semantics.py", str(self.path), "--kompakt"],
                    capture_output=True, text=True,
                    cwd=Path(__file__).resolve().parent,
                )
                self.assertEqual(result.returncode, 1, result.stderr)
                errors = [line for line in result.stderr.splitlines()
                          if line.startswith("ERROR:")]
                self.assertEqual(len(errors), 1, result.stderr)
                self.assertIn(message, errors[0])
                self.assertNotIn("0 BPM", result.stdout)
                self.assertFalse(self.path.with_name("test_llm.json").exists())

    def test_quiet_signal_reaches_analysis(self):
        self.write_tone(2, 1e-4)
        with patch.object(pa, "perceptual_weighted_power",
                          side_effect=RuntimeError("analysis reached")):
            with self.assertRaisesRegex(RuntimeError, "analysis reached"):
                pa.extract_features(self.path, pa.FeatureConfig())


if __name__ == "__main__":
    unittest.main()
