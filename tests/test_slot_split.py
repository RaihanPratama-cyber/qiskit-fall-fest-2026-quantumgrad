"""Tests for SlotSplit (run: python -m pytest tests/ -v  or  python -m unittest discover -s tests)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from graph import (EDGES, N_QUBITS, TOTAL_WEIGHT, assignment_to_slots,  # noqa: E402
                   brute_force_optimum, cut_value)
from qaoa import (best_assignment, build_ansatz, build_cost_operator,  # noqa: E402
                  expected_cut, optimise, sample_circuit)


class TestGraph(unittest.TestCase):
    def test_total_weight(self):
        self.assertEqual(TOTAL_WEIGHT, 56)

    def test_cut_value_examples(self):
        # {Calculus, Databases} vs {Networks, Security} = 0101 cuts
        # 0-1 (12) + 0-3 (5) + 2-1 (15) + 2-3 (10) = 42.
        self.assertEqual(cut_value("0101"), 42)
        self.assertEqual(cut_value("1010"), 42)
        # All exams in one slot cuts nothing.
        self.assertEqual(cut_value("0000"), 0)
        self.assertEqual(cut_value("1111"), 0)

    def test_brute_force_optimum(self):
        optimum, assignments = brute_force_optimum()
        self.assertEqual(optimum, 42)
        self.assertIn("0101", assignments)
        self.assertIn("1010", assignments)

    def test_assignment_to_slots(self):
        slots = assignment_to_slots("0101")
        self.assertEqual(slots[0], ["Calculus", "Databases"])
        self.assertEqual(slots[1], ["Networks", "Security"])


class TestQaoa(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cost_op = build_cost_operator()
        cls.ansatz = build_ansatz(cls.cost_op, reps=2)
        cls.params, cls.expectation = optimise(cls.ansatz, cls.cost_op)
        cls.counts = sample_circuit(cls.ansatz, cls.params, shots=4096)

    def test_ansatz_shape(self):
        self.assertEqual(self.ansatz.num_qubits, N_QUBITS)
        self.assertEqual(self.ansatz.num_parameters, 4)  # 2 layers x (gamma, beta)

    def test_optimised_expectation_beats_random(self):
        # Random assignment cuts 28 on average (half of 56); QAOA must
        # clearly beat that: <H_C> is the expected cut.
        self.assertGreater(self.expectation, 33.0)

    def test_sampled_expected_cut_close_to_optimum(self):
        exp_cut = expected_cut(self.counts)
        optimum, _ = brute_force_optimum()
        self.assertGreaterEqual(exp_cut / optimum, 0.75)

    def test_best_sampled_assignment_is_optimal(self):
        bits, cut = best_assignment(self.counts)
        self.assertEqual(cut, 42, f"best sampled {bits} should hit the optimum")


if __name__ == "__main__":
    unittest.main()
