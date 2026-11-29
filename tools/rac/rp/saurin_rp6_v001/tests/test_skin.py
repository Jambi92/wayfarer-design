import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sa6_pose import Rig, rot


def original_skin(rig, transforms, points=None, weights=None):
    points = rig.V if points is None else points
    weights = rig.W if weights is None else weights
    result = np.zeros_like(points)
    for i, bone in enumerate(rig.DB):
        mask = weights[:, i] > 0
        if not mask.any():
            continue
        rotation, translation = transforms[bone]
        result[mask] += weights[mask, i:i + 1] * (
            points[mask] @ rotation.T + translation
        )
    return result


class SkinningTests(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(4206)
        self.rig = Rig.__new__(Rig)
        self.rig.DB = ['root', 'arm', 'leg', 'empty']
        self.rig.V = self.rng.normal(100, 30, (8000, 3))
        self.rig.W = self.rng.random((8000, 4))
        self.rig.W[self.rig.W < .45] = 0
        self.rig.W[:, 3] = 0
        self.transforms = {
            bone: (rot(self.rng.normal(size=3), angle), self.rng.normal(size=3))
            for bone, angle in zip(self.rig.DB, [0, 73, -51, 180])
        }

    def test_vertex_positions_match_the_original_operation_order_exactly(self):
        for dtype in (np.float32, np.float64):
            with self.subTest(dtype=dtype):
                points = self.rig.V.astype(dtype)
                weights = self.rig.W.astype(dtype)
                np.testing.assert_array_equal(
                    self.rig.skin(self.transforms, points, weights),
                    original_skin(self.rig, self.transforms, points, weights),
                )

    def test_in_place_weight_changes_are_observed(self):
        self.rig.skin(self.transforms)
        self.rig.W[0] = [0, 0, 1, 0]
        self.rig.W[1, 3] = .25
        np.testing.assert_array_equal(
            self.rig.skin(self.transforms), original_skin(self.rig, self.transforms)
        )

    def test_explicit_weights_and_noncontiguous_points_match(self):
        points = self.rig.V[:, ::-1]
        weights = self.rig.W[:, ::-1]
        np.testing.assert_array_equal(
            self.rig.skin(self.transforms, points, weights),
            original_skin(self.rig, self.transforms, points, weights),
        )


if __name__ == '__main__':
    unittest.main()
