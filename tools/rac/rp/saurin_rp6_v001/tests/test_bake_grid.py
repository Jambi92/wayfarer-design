import sys
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sa6_bake as bake
from sa6_correctives import Correctives
from sa6_pose import rot


class SmallRig:
    V = np.zeros((2, 3))
    nv = 2
    par = {"thigh_l": None}

    def pose(self, spec):
        return {"thigh_l": (rot([1, 0, 0], spec[0][3]), np.zeros(3))}

    def scaled(self, spec, fraction):
        return [(bone, pivot, axis, angle * fraction) for bone, pivot, axis, angle in spec]

    def expand(self, spec):
        return spec

    def bones_of(self, spec):
        return {entry[0] for entry in spec}


class BakeGridTests(unittest.TestCase):
    def setUp(self):
        self.rig = SmallRig()
        self.layer = Correctives(self.rig)
        self.proxy = bake.BakeProxy(None, self.layer)
        self.pose_name = "hip_flex70_xpos"
        self.spec = [("thigh_l", np.zeros(3), np.array([1, 0, 0]), 70.0)]
        self.expected = np.array([[0.1, -0.2, 0.3]])
        self.patchers = [
            mock.patch.object(bake, "PS", {self.pose_name: self.spec}, create=True),
            mock.patch.multiple(
                bake, PK_GRID={self.pose_name: [0.25, 0.5, 0.75, 1.0]},
                PK_FLOOR={self.pose_name: 0.25}, GAPS={}, STEP=0.25,
                CUR=[self.pose_name], MOT_SNAP=True, PK_GRID_ALL=False,
            ),
        ]
        for patcher in self.patchers:
            patcher.start()
            self.addCleanup(patcher.stop)
        self.proxy.fit_pose = self.rig.pose(self.rig.scaled(self.spec, 0.65))

    def add_pose_correction(self):
        self.proxy.add_pose_key(
            self.pose_name + "@0.7500", [("thigh_l", [1, 0, 0], 45.5)],
            np.array([0]), self.expected,
        )

    def test_snapped_pose_key_uses_its_grid_angle_and_applies_the_full_increment(self):
        self.add_pose_correction()
        key = self.layer.PK[self.pose_name + "@0.7500"]
        self.assertAlmostEqual(key["drivers"][0][2], 52.5)
        self.assertAlmostEqual(key["width"][0], 17.5)
        np.testing.assert_allclose(self.layer.delta(self.proxy.fit_pose)[0], self.expected[0])

    def test_equivalent_key_keeps_its_width_and_applies_the_full_increment(self):
        self.layer.PK["same_driver"] = dict(
            drivers=[("thigh_l", [1, 0, 0], 52.5)], width=[35.0],
            idx=np.zeros(0, dtype=int), d=np.zeros((0, 3)),
        )
        self.add_pose_correction()
        self.assertEqual(list(self.layer.PK), ["same_driver"])
        self.assertEqual(self.layer.PK["same_driver"]["width"], [35.0])
        np.testing.assert_allclose(self.layer.delta(self.proxy.fit_pose)[0], self.expected[0])

    def test_snapped_family_applies_the_full_increment_at_the_current_angle(self):
        self.proxy.add(
            "thigh_l|1.00000,0.00000,0.00000", "thigh_l", [1, 0, 0], [0, 0, 0],
            45.5, np.array([0]), self.expected,
        )
        family = next(iter(self.layer.F.values()))
        self.assertAlmostEqual(family["samples"][0], 52.5)
        np.testing.assert_allclose(self.layer.delta(self.proxy.fit_pose)[0], self.expected[0])


if __name__ == "__main__":
    unittest.main()
