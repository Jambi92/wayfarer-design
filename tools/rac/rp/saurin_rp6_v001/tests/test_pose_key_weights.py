import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sa6_correctives import Correctives


class PoseKeyWeightTests(unittest.TestCase):
    def setUp(self):
        self.rig = SimpleNamespace(V=np.zeros((2, 3)))
        self.layer = Correctives(self.rig)
        self.layer.driver = lambda pose, family: pose[family["bone"]]

    def key(self, sample, width):
        return {
            "drivers": [("joint", [1.0, 0.0, 0.0], sample)],
            "width": [width],
        }

    def test_widened_keys_ramp_from_neutral_for_both_signs(self):
        for sign in (-1.0, 1.0):
            key = self.key(sign * 7.0, 17.5)
            for angle, expected in ((0, 0), (3.5, 0.5), (7, 1), (15.75, 0.5), (24.5, 0)):
                with self.subTest(sign=sign, angle=angle):
                    self.assertAlmostEqual(
                        self.layer.pk_weight({"joint": sign * angle}, key), expected
                    )

    def test_keys_are_inactive_on_the_opposite_side_of_neutral(self):
        for sample in (-7.0, 7.0):
            self.assertEqual(
                self.layer.pk_weight({"joint": -sample}, self.key(sample, 100.0)), 0.0
            )

    def test_existing_narrow_tents_keep_their_values(self):
        key = self.key(70.0, 17.5)
        for angle, expected in ((0, 0), (52.5, 0), (61.25, 0.5), (70, 1), (78.75, 0.5), (87.5, 0)):
            with self.subTest(angle=angle):
                self.assertAlmostEqual(self.layer.pk_weight({"joint": angle}, key), expected)

    def test_any_resting_driver_disables_a_multi_joint_key(self):
        key = self.key(7.0, 17.5)
        key["drivers"].append(("other_joint", [0.0, 1.0, 0.0], 20.0))
        key["width"].append(40.0)
        self.assertEqual(self.layer.pk_weight({"joint": 7.0, "other_joint": 0.0}, key), 0.0)
        self.assertEqual(self.layer.pk_weight({"joint": 0.0, "other_joint": 20.0}, key), 0.0)

    def test_saved_wide_key_preserves_neutral_after_readback(self):
        key = self.key(7.0, 17.5)
        key.update(idx=np.array([0]), d=np.array([[0.1, 0.2, 0.3]]))
        self.layer.PK["hip@0.1000"] = key
        with tempfile.TemporaryDirectory() as directory:
            artifact = str(Path(directory) / "correctives.json")
            self.layer.save(artifact, {})
            reopened = Correctives.load(self.rig, artifact)
            reopened.driver = self.layer.driver
            np.testing.assert_array_equal(reopened.delta({"joint": 0.0}), self.rig.V)
            np.testing.assert_allclose(
                reopened.delta({"joint": 7.0})[0], [0.1, 0.2, 0.3], atol=1e-8
            )


if __name__ == "__main__":
    unittest.main()
