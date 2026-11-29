import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy import sparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sa6_correctives import Solver


class PleatRepairTests(unittest.TestCase):
    def solver(self, active):
        solver = Solver.__new__(Solver)
        solver.r = SimpleNamespace(
            nv=12,
            Q=np.array([[0, 1, 2, 3], [3, 2, 4, 5], [6, 7, 8, 9], [9, 8, 10, 11]]),
        )
        solver._pq = np.array([[0, 1], [2, 3]])
        solver._pe = np.array([0, 1])
        solver._dih = lambda positions: np.array([120.0, 120.0])
        solver._d0 = np.zeros(2)
        solver._pmouth = np.zeros(2, dtype=bool)
        solver.pleat_edges = lambda positions: np.ones(2, dtype=bool)
        solver.tear_edges = lambda positions: (np.array(active, dtype=bool), np.zeros(2))
        solver.protect = np.zeros(12, dtype=bool)
        solver.rigid = np.zeros(12, dtype=bool)
        solver.dilate = lambda mask, rings: mask
        block = sparse.csr_matrix(np.ones((6, 6)) - np.eye(6))
        solver.A1 = sparse.block_diag((block, block), format="csr")
        return solver

    def test_allowed_creases_do_not_seed_a_repair(self):
        positions = np.arange(36.0).reshape(12, 3)
        actual = self.solver([False, False]).unpleat(positions)
        np.testing.assert_array_equal(actual, positions)

    def test_repair_uses_only_the_edges_marked_as_defects(self):
        positions = np.arange(36.0).reshape(12, 3)
        actual = self.solver([True, False]).unpleat(positions, it=1)
        self.assertGreater(np.abs(actual[:6] - positions[:6]).max(), 0)
        np.testing.assert_array_equal(actual[6:], positions[6:])


if __name__ == "__main__":
    unittest.main()
