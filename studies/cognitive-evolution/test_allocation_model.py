"""Mathematical checks for the synthetic allocation model, not empirical tests."""

import math
import unittest
from decimal import Decimal, localcontext

from allocation_model import allocate, rows, success_throughput


class AllocationTests(unittest.TestCase):
    def assert_kkt(self, weights, benefits, costs, cost_weight, budget):
        result = allocate(weights, benefits, costs, cost_weight, budget)
        self.assertTrue(all(q >= 0 for q in result.q))
        assigned = math.fsum(result.q)
        self.assertLessEqual(assigned, budget + 1e-13)
        self.assertGreaterEqual(result.multiplier, 0)
        self.assertAlmostEqual(result.multiplier * (budget - assigned), 0, delta=1e-11)
        for q, w, b, k in zip(result.q, weights, benefits, costs):
            marginal = w * b / (1 + q) - cost_weight * k
            if q > 1e-12:
                self.assertAlmostEqual(marginal, result.multiplier, delta=1e-11)
            else:
                self.assertLessEqual(marginal, result.multiplier + 1e-11)
        self.assertGreaterEqual(result.objective, -1e-12)
        return result

    def test_equal_weights_and_zero_cost(self):
        result = self.assert_kkt((1, 1), (1, 1), (1, 1), 0, 1)
        for q in result.q:
            self.assertAlmostEqual(q, 0.5, places=12)
        self.assertAlmostEqual(result.multiplier, 2 / 3, places=12)

    def test_zero_budget(self):
        result = self.assert_kkt((3, 1), (1, 1), (0, 2), 0.5, 0)
        self.assertEqual(result.q, (0, 0))
        self.assertEqual(result.unused_budget, 0)

    def test_high_cost_assigns_nothing(self):
        result = self.assert_kkt((1, 2), (1, 1), (2, 3), 1, 1)
        self.assertEqual(result.q, (0, 0))
        self.assertEqual(result.multiplier, 0)
        self.assertEqual(result.unused_budget, 1)

    def test_interior_solution_can_leave_time_unused(self):
        result = self.assert_kkt((1, 1), (1, 1), (0.8, 0.8), 1, 1)
        self.assertEqual(result.multiplier, 0)
        for q in result.q:
            self.assertAlmostEqual(q, 0.25, places=12)
        self.assertAlmostEqual(result.unused_budget, 0.5, places=12)

    def test_single_task_at_budget_endpoint(self):
        result = self.assert_kkt((4,), (1,), (0,), 0, 0.7)
        self.assertAlmostEqual(result.q[0], 0.7, places=12)

    def test_relative_priority_can_reverse_allocations(self):
        threat = self.assert_kkt((3, 1), (1, 1), (1, 1), 0, 1)
        abstract = self.assert_kkt((1, 3), (1, 1), (1, 1), 0, 1)
        self.assertAlmostEqual(threat.q[0], 1, places=12)
        self.assertEqual(threat.q[1], 0)
        self.assertEqual(threat.q, tuple(reversed(abstract.q)))

    def test_mixed_costs_and_active_sets(self):
        for budget in (0, 0.1, 0.5, 1):
            for cost_weight in (0, 0.2, 1, 5):
                with self.subTest(budget=budget, cost_weight=cost_weight):
                    self.assert_kkt((2, 1, 0.1), (1, 2, 1), (0, 0.7, 4), cost_weight, budget)

    def test_global_objective_against_independent_grid(self):
        weights, benefits, costs = (1.3, 0.7), (0.9, 1.4), (0.3, 0.8)
        cost_weight, budget = 0.5, 0.8
        optimum = allocate(weights, benefits, costs, cost_weight, budget)
        # Independent direct objective over all feasible two-task grid points.
        for first in range(81):
            for second in range(81 - first):
                q = (first / 100, second / 100)
                objective = sum(
                    w * b * math.log1p(part) - cost_weight * k * part
                    for part, w, b, k in zip(q, weights, benefits, costs)
                )
                self.assertGreaterEqual(optimum.objective + 1e-12, objective)

    def test_permutation_equivariance(self):
        base = allocate((2, 0.7, 1), (1, 1.2, 2), (0.1, 1, 0.4), 0.2, 0.9)
        reversed_inputs = allocate((1, 0.7, 2), (2, 1.2, 1), (0.4, 1, 0.1), 0.2, 0.9)
        for left, right in zip(base.q, reversed(reversed_inputs.q)):
            self.assertAlmostEqual(left, right, places=12)

    def test_extreme_common_scales_preserve_allocation(self):
        reference = allocate((2, 1), (1, 1), (0.3, 0.8), 1, 1)
        for scale in (1e-200, 1e200):
            scaled = allocate((2 * scale, scale), (1, 1), (0.3 * scale, 0.8 * scale), 1, 1)
            for left, right in zip(reference.q, scaled.q):
                self.assertAlmostEqual(left, right, places=12)

    def test_wide_exponent_range_does_not_stop_before_budget_is_used(self):
        utility = 1e100
        penalty = math.nextafter(utility, 0.0)
        result = allocate((utility, 1), (1, 1), (penalty, 0), 1, 1)
        # The expensive first task has a tiny unconstrained optimum, so
        # the second task should receive almost all of the available time.
        self.assertGreater(result.q[1], 1 - 1e-12)
        self.assertLessEqual(math.fsum(result.q), 1)
        self.assertLess(result.unused_budget, 1e-12)
        self.assertAlmostEqual(result.multiplier, 0.5, places=12)

    def test_near_linear_objective_matches_independent_decimal_evaluation(self):
        utility = 1e100
        penalty = math.nextafter(utility, 0.0)
        result = allocate((utility, 1), (1, 1), (penalty, 0), 1, 1)
        with localcontext() as ctx:
            ctx.prec = 100
            q0, q1 = map(Decimal.from_float, result.q)
            u, c = map(Decimal.from_float, (utility, penalty))
            expected = float(u * (1 + q0).ln() - c * q0 + (1 + q1).ln())
        self.assertAlmostEqual(result.objective / expected, 1, delta=1e-12)

    def test_throughput_units_and_availability(self):
        self.assertAlmostEqual(success_throughput(2, 0.5, 0.25, 4, 0.8), 0.8)
        self.assertEqual(success_throughput(2, 0, 0.25, 4, 0.8), 0)
        self.assertEqual(success_throughput(0, 0.5, 0.25, 4, 0.8), 0)
        self.assertEqual(success_throughput(2, 0.5, 0, 4, 0.8), 0)

    def test_reject_invalid_parameters(self):
        invalid = (
            ((), (), (), 0, 1),
            ((1,), (1, 2), (1,), 0, 1),
            ((0,), (1,), (1,), 0, 1),
            ((1,), (-1,), (1,), 0, 1),
            ((1,), (1,), (-1,), 0, 1),
            ((1,), (1,), (1,), -1, 1),
            ((1,), (1,), (1,), 0, 1.1),
            ((math.nan,), (1,), (1,), 0, 1),
            ((1,), (1,), (math.inf,), 0, 1),
            ((1e308,), (1e308,), (1,), 0, 1),
        )
        for args in invalid:
            with self.subTest(args=args), self.assertRaises(ValueError):
                allocate(*args)
        for args in ((1.5, 1, 0.5, 1, 1), (1, 1, 1.1, 1, 1), (1, 1, 0.5, 1, math.nan)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                success_throughput(*args)

    def test_example_table_preserves_provenance_and_resource_accounting(self):
        examples = list(rows())
        self.assertEqual(len(examples), 16)
        for row in examples:
            self.assertEqual(row["evidence_type"], "synthetic_assumptions_not_empirical")
            self.assertLessEqual(row["total_assigned_fraction"], row["assignment_budget"] + 1e-13)
            self.assertAlmostEqual(
                row["total_assigned_fraction"] + row["unused_assignment_budget"],
                row["assignment_budget"], places=12,
            )
            self.assertAlmostEqual(
                row["total_assigned_fraction"] + row["unassigned_available_fraction"], 1,
                places=12,
            )


if __name__ == "__main__":
    unittest.main()
