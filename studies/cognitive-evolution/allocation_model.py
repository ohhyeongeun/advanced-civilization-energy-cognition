"""Synthetic task allocation, not estimated human stress or emotion effects.

Python 3.10+, standard library only. Run ``python allocation_model.py`` to
write the deterministic example table to stdout.

Maximize sum_d [w_d * b_d * log(1 + q_d) - cost_weight * k_d * q_d]
subject to q_d >= 0 and sum(q_d) <= budget <= 1. Positive w_d and b_d
make this objective strictly concave, so the allocation is unique.

The budget multiplier nu obeys the KKT equations
    q_d = max(0, w_d * b_d / (cost_weight * k_d + nu) - 1)
    nu >= 0; nu * (budget - sum(q_d)) = 0.
An unconstrained positive marginal value with a zero denominator means
infinite demand, not division by zero. A feasible upper dual bound and
one-dimensional bisection find the constrained solution.

q is a fraction of AVAILABLE time. Throughput uses trials per ACTIVE task
second. If a trial rate already uses total observation time, multiplying
by q or availability again would count the same adjustment twice.

All example inputs are assumptions. Task names "threat" and "abstract"
are labels, not diagnoses or evidence of actual cognitive effects.
"""

from dataclasses import dataclass
import csv
import math
import sys


@dataclass(frozen=True)
class Allocation:
    """Allocation and KKT diagnostic in the objective's arbitrary units."""

    q: tuple[float, ...]
    multiplier: float
    objective: float
    unused_budget: float


def _parameters(weights, benefits, costs, cost_weight, budget):
    weights = tuple(float(value) for value in weights)
    benefits = tuple(float(value) for value in benefits)
    costs = tuple(float(value) for value in costs)
    cost_weight = float(cost_weight)
    budget = float(budget)
    if not weights or not (len(weights) == len(benefits) == len(costs)):
        raise ValueError("nonempty weights, benefits and costs must have equal length")
    values = weights + benefits + costs + (cost_weight, budget)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("all parameters must be finite")
    if any(value <= 0 for value in weights + benefits):
        raise ValueError("weights and benefits must be positive")
    if any(value < 0 for value in costs) or cost_weight < 0:
        raise ValueError("costs and cost_weight must be nonnegative")
    if not 0 <= budget <= 1:
        raise ValueError("budget is a fraction of available time in [0, 1]")
    utilities = tuple(w * b for w, b in zip(weights, benefits))
    penalties = tuple(cost_weight * k for k in costs)
    if not all(math.isfinite(value) for value in utilities + penalties):
        raise ValueError("derived utility or cost exceeds finite float range")
    if any(value <= 0 for value in utilities):
        raise ValueError("derived utility underflows floating-point precision")
    return utilities, penalties, budget


def _demand(utilities, penalties, multiplier):
    demand = []
    for utility, penalty in zip(utilities, penalties):
        initial_marginal = utility - penalty
        if initial_marginal <= multiplier:
            demand.append(0.0)
        else:
            denominator = penalty + multiplier
            demand.append(
                (initial_marginal - multiplier) / denominator
                if denominator > 0 else math.inf
            )
    return tuple(demand)


def _feasible(demand, budget):
    # Early per-task bounds also avoid summing infinite/overflowing demand.
    return all(q <= budget for q in demand) and math.fsum(demand) <= budget


def _objective_term(utility, penalty, q):
    """Evaluate the same log utility while reducing near-linear cancellation.

    For small q, expand utility * (log1p(q) - q) and add
    (utility - penalty) * q. Scaling before multiplying by q again also
    avoids losing q**2 to underflow when utility is large. This remains
    floating-point arithmetic, not a formally certified interval result.
    """
    if q > 0.125:
        return utility * math.log1p(q) - penalty * q
    term = -(utility * q) * q / 2
    terms = [term]
    for degree in range(3, 65):
        term *= -q * (degree - 1) / degree
        terms.append(term)
        if abs(term) <= sys.float_info.epsilon * abs(math.fsum(terms)):
            break
    return math.fsum([(utility - penalty) * q, *terms])


def allocate(weights, benefits, costs, cost_weight=0.0, budget=1.0):
    """Return the unique optimum up to floating-point precision.

    A budget smaller than one limits how much available time may be assigned
    to these tasks. Time outside this budget is not implicitly reallocated.
    The objective is illustrative and has no measured energy unit.
    """
    utilities, penalties, budget = _parameters(
        weights, benefits, costs, cost_weight, budget
    )
    upper = max(0.0, max(u - c for u, c in zip(utilities, penalties)))
    if budget == 0:
        return Allocation(tuple(0.0 for _ in utilities), upper, 0.0, 0.0)

    unconstrained = _demand(utilities, penalties, 0.0)
    if _feasible(unconstrained, budget):
        q, multiplier = unconstrained, 0.0
    else:
        lower = 0.0
        # upper is feasible (all demands zero); lower is infeasible.
        # A fixed 256 steps can stop far from a root when parameters span
        # many binary exponents. Allow the full binary64 exponent range,
        # and only accept adjacent representable bracket endpoints.
        for _ in range(2200):
            midpoint = lower / 2 + upper / 2
            if midpoint == lower or midpoint == upper:
                break
            demand = _demand(utilities, penalties, midpoint)
            if _feasible(demand, budget):
                upper = midpoint
            else:
                lower = midpoint
        else:
            raise ArithmeticError("dual bisection did not reach adjacent floats")
        multiplier = upper
        q = _demand(utilities, penalties, multiplier)

    objective = math.fsum(
        _objective_term(u, c, part)
        for part, u, c in zip(q, utilities, penalties)
    )
    return Allocation(q, multiplier, objective, max(0.0, budget - math.fsum(q)))


def success_throughput(n_systems, availability, q, active_rate, success_probability):
    """Successful tasks / observation second, for the stated system boundary.

    This is neither a utility score nor an energy-efficiency measurement.
    active_rate means trials / second actually allocated to this task.
    """
    values = (n_systems, availability, q, active_rate, success_probability)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("throughput inputs must be finite")
    if n_systems < 0 or n_systems != int(n_systems) or active_rate < 0:
        raise ValueError("system count must be a nonnegative integer and rate nonnegative")
    if any(not 0 <= value <= 1 for value in (availability, q, success_probability)):
        raise ValueError("availability, allocation and success probability must be in [0, 1]")
    result = n_systems * availability * q * active_rate * success_probability
    if not math.isfinite(result):
        raise ValueError("throughput exceeds finite float range")
    return result


def rows():
    """Eight assumed scenarios, two synthetic task labels per scenario."""
    scenarios = (
        ("equal_priority", (1.0, 1.0), (1.0, 1.0), 0.0, 1.0, 1.0),
        ("threat_weight_tripled", (3.0, 1.0), (1.0, 1.0), 0.0, 1.0, 1.0),
        ("abstract_weight_tripled", (1.0, 3.0), (1.0, 1.0), 0.0, 1.0, 1.0),
        ("cost_leaves_time_unused", (1.0, 1.0), (0.8, 0.8), 1.0, 1.0, 1.0),
        ("cost_exceeds_initial_benefit", (1.0, 1.0), (2.0, 2.0), 1.0, 1.0, 1.0),
        ("smaller_assignment_budget", (1.0, 1.0), (1.0, 1.0), 0.0, 0.4, 1.0),
        ("zero_assignment_budget", (1.0, 1.0), (1.0, 1.0), 0.0, 0.0, 1.0),
        ("half_time_available", (1.0, 1.0), (1.0, 1.0), 0.0, 1.0, 0.5),
    )
    benefits = (1.0, 1.0)
    active_rates = (4.0, 2.0)
    probabilities = (0.9, 0.8)
    task_names = ("threat", "abstract")
    for name, weights, costs, cost_weight, budget, availability in scenarios:
        result = allocate(weights, benefits, costs, cost_weight, budget)
        total_assigned = math.fsum(result.q)
        for task_index, task_name in enumerate(task_names):
            q = result.q[task_index]
            yield {
                "evidence_type": "synthetic_assumptions_not_empirical",
                "scenario": name,
                "task": task_name,
                "weight": weights[task_index],
                "benefit": benefits[task_index],
                "cost": costs[task_index],
                "cost_weight": cost_weight,
                "assignment_budget": budget,
                "n_systems": 1,
                "availability": availability,
                "active_trials_per_second": active_rates[task_index],
                "success_probability": probabilities[task_index],
                "allocation": q,
                "successful_tasks_per_observation_second": success_throughput(
                    1, availability, q, active_rates[task_index], probabilities[task_index]
                ),
                "total_assigned_fraction": total_assigned,
                "unused_assignment_budget": result.unused_budget,
                "unassigned_available_fraction": max(0.0, 1.0 - total_assigned),
                "budget_multiplier": result.multiplier,
                "total_objective_arbitrary_units": result.objective,
            }


def main():
    examples = list(rows())
    writer = csv.DictWriter(sys.stdout, fieldnames=examples[0], lineterminator="\n")
    writer.writeheader()
    for row in examples:
        writer.writerow({
            key: format(value, ".15g") if isinstance(value, float) else value
            for key, value in row.items()
        })


if __name__ == "__main__":
    main()
