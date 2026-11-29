import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sa6_bake import initialize_motion_keys
from sa6_correctives import Correctives


class MotionResumeTests(unittest.TestCase):
    def setUp(self):
        self.rig = SimpleNamespace(V=np.zeros((2, 3)), nv=2)
        self.layer = Correctives(self.rig)
        self.layer.driver = lambda pose, family: pose[family['bone']]
        self.layer.add('hip', 'thigh_l', [1, 0, 0], [0, 0, 0], 35,
                       np.array([0]), np.array([[1., 0., 0.]]))
        self.layer.add('arm', 'forearm_l', [1, 0, 0], [0, 0, 0], 90,
                       np.array([1]), np.array([[0., 1., 0.]]))
        self.layer.PK['hip_flex70_xpos@0.5000'] = dict(
            drivers=[('thigh_l', [1, 0, 0], 35.)], width=[17.5],
            idx=np.array([0]), d=np.array([[0., 0., 0.5]]))
        self.pose = {'thigh_l': 30., 'forearm_l': 60.}

    def test_checkpoint_resume_preserves_the_fitted_curve_and_width(self):
        expected = self.layer.delta(self.pose)
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / 'checkpoint.json')
            self.layer.save(path, {'ck_round': 2, 'ck_next': 3})
            resumed = Correctives.load(self.rig, path)
            resumed.driver = self.layer.driver
            dropped = initialize_motion_keys(
                resumed, {'hip_flex70_xpos': 0.5}, {'thigh_l'},
                restart=True, resuming=True)
            self.assertEqual(dropped, [])
            self.assertEqual(resumed.PK['hip_flex70_xpos@0.5000']['width'], [17.5])
            np.testing.assert_allclose(resumed.delta(self.pose), expected)

    def test_fresh_restart_clears_only_the_requested_system(self):
        before_arm = self.layer.delta({'thigh_l': 0., 'forearm_l': 60.})
        dropped = initialize_motion_keys(
            self.layer, {'hip_flex70_xpos': 0.5}, {'thigh_l'}, restart=True)
        self.assertEqual(set(dropped), {'hip_flex70_xpos@0.5000', 'family hip'})
        self.assertEqual(set(self.layer.F), {'arm'})
        self.assertEqual(self.layer.PK, {})
        np.testing.assert_array_equal(self.layer.delta(self.pose), before_arm)

    def test_resume_does_not_rewiden_a_refitted_narrower_key(self):
        dropped = initialize_motion_keys(
            self.layer, {'hip_flex70_xpos': 0.5}, {'thigh_l'},
            restart=False, resuming=True)
        self.assertEqual(dropped, [])
        self.assertEqual(self.layer.PK['hip_flex70_xpos@0.5000']['width'], [17.5])


if __name__ == '__main__':
    unittest.main()
