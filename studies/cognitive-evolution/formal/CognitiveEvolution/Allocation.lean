import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

/-!
# Exact-real sufficient conditions for the allocation model

For finitely many tasks, maximize
`sum (u i * Real.log (1 + q i) - c i * q i)` over nonnegative allocations
whose sum is at most `budget`. Here `u i = weight i * benefit i` and
`c i = costWeight * cost i` in the Python implementation.

The proofs establish a logarithmic tangent bound, global optimality and
uniqueness under KKT conditions, and the conditions supplied by the formula
`max 0 (u i / (c i + nu) - 1)` when every denominator is positive.

The formula's budget feasibility and budget complementarity are explicit
hypotheses. These are exact-real results, not a verification of Python
floating-point arithmetic, its bisection loop, or any empirical claim about
stress, cognition, emotion, or consciousness.
-/

open scoped BigOperators

namespace CognitiveEvolution.Allocation

noncomputable section

variable {ι : Type*} [Fintype ι]

/-- Utility of one synthetic task, in arbitrary objective units. -/
def payoff (u c q : ℝ) : ℝ := u * Real.log (1 + q) - c * q

/-- The corresponding marginal utility on the nonnegative domain. -/
def marginal (u c q : ℝ) : ℝ := u / (1 + q) - c

/-- Total utility, with no interpretation as measured energy. -/
def objective (u c q : ι → ℝ) : ℝ := ∑ i, payoff (u i) (c i) (q i)

/-- Nonnegative allocations satisfying the total assignment budget. -/
def Feasible (budget : ℝ) (q : ι → ℝ) : Prop :=
  (∀ i, 0 ≤ q i) ∧ (∑ i, q i) ≤ budget

/-- Sufficient first-order and complementarity conditions for this model. -/
structure KKT (u c : ι → ℝ) (budget : ℝ) (q : ι → ℝ) (nu : ℝ) : Prop where
  feasible : Feasible budget q
  dual_nonneg : 0 ≤ nu
  marginal_le : ∀ i, marginal (u i) (c i) (q i) ≤ nu
  coordinate_complementarity : ∀ i, (nu - marginal (u i) (c i) (q i)) * q i = 0
  budget_complementarity : nu * (budget - ∑ i, q i) = 0

/-- The tangent line to `log (1 + x)` is an upper bound on `[0, infinity)`. -/
theorem log_one_add_tangent (x y : ℝ) (hx : 0 ≤ x) (hy : 0 ≤ y) :
    Real.log (1 + x) ≤ Real.log (1 + y) + (x - y) / (1 + y) := by
  have hx' : 0 < 1 + x := by linarith
  have hy' : 0 < 1 + y := by linarith
  have hratio : 0 < (1 + x) / (1 + y) := div_pos hx' hy'
  have hlog := Real.log_le_sub_one_of_pos hratio
  rw [Real.log_div (ne_of_gt hx') (ne_of_gt hy')] at hlog
  have hid : (1 + x) / (1 + y) - 1 = (x - y) / (1 + y) := by
    field_simp [ne_of_gt hy']
  rw [hid] at hlog
  linarith

/-- Distinct nonnegative arguments give a strict tangent inequality. -/
theorem log_one_add_tangent_strict (x y : ℝ) (hx : 0 ≤ x) (hy : 0 ≤ y)
    (hne : x ≠ y) :
    Real.log (1 + x) < Real.log (1 + y) + (x - y) / (1 + y) := by
  have hx' : 0 < 1 + x := by linarith
  have hy' : 0 < 1 + y := by linarith
  have hratio : 0 < (1 + x) / (1 + y) := div_pos hx' hy'
  have hratio_ne : (1 + x) / (1 + y) ≠ 1 := by
    intro h
    have hnum : 1 + x = 1 + y := (div_eq_one_iff_eq (ne_of_gt hy')).mp h
    exact hne (by linarith)
  have hlog := Real.log_lt_sub_one_of_pos hratio hratio_ne
  rw [Real.log_div (ne_of_gt hx') (ne_of_gt hy')] at hlog
  have hid : (1 + x) / (1 + y) - 1 = (x - y) / (1 + y) := by
    field_simp [ne_of_gt hy']
  rw [hid] at hlog
  linarith

/-- Weighted tangent upper bound, with an arbitrary linear cost. -/
theorem payoff_tangent (u c x y : ℝ) (hu : 0 ≤ u) (hx : 0 ≤ x) (hy : 0 ≤ y) :
    payoff u c x ≤ payoff u c y + marginal u c y * (x - y) := by
  have h := mul_le_mul_of_nonneg_left (log_one_add_tangent x y hx hy) hu
  calc
    payoff u c x ≤ u * (Real.log (1 + y) + (x - y) / (1 + y)) - c * x := by
      exact sub_le_sub_right h (c * x)
    _ = payoff u c y + marginal u c y * (x - y) := by
      unfold payoff marginal
      ring

/-- Positive utility weights make the tangent bound strict off its base point. -/
theorem payoff_tangent_strict (u c x y : ℝ) (hu : 0 < u)
    (hx : 0 ≤ x) (hy : 0 ≤ y) (hne : x ≠ y) :
    payoff u c x < payoff u c y + marginal u c y * (x - y) := by
  have h := mul_lt_mul_of_pos_left (log_one_add_tangent_strict x y hx hy hne) hu
  calc
    payoff u c x < u * (Real.log (1 + y) + (x - y) / (1 + y)) - c * x := by
      exact sub_lt_sub_right h (c * x)
    _ = payoff u c y + marginal u c y * (x - y) := by
      unfold payoff marginal
      ring

/-- Under KKT, every feasible direction has a nonpositive linearized gain. -/
theorem kkt_linear_nonpos {u c q x : ι → ℝ} {budget nu : ℝ}
    (hk : KKT u c budget q nu) (hx : Feasible budget x) :
    (∑ i, marginal (u i) (c i) (q i) * (x i - q i)) ≤ 0 := by
  have hcoord (i : ι) :
      marginal (u i) (c i) (q i) * (x i - q i) ≤ nu * (x i - q i) := by
    have hmul := mul_le_mul_of_nonneg_right (hk.marginal_le i) (hx.1 i)
    have hcomp := hk.coordinate_complementarity i
    nlinarith
  have hsum :
      (∑ i, marginal (u i) (c i) (q i) * (x i - q i)) ≤
        nu * ((∑ i, x i) - ∑ i, q i) := by
    calc
      (∑ i, marginal (u i) (c i) (q i) * (x i - q i)) ≤
          ∑ i, nu * (x i - q i) := Finset.sum_le_sum (fun i _ => hcoord i)
      _ = nu * ((∑ i, x i) - ∑ i, q i) := by
        rw [← Finset.mul_sum, Finset.sum_sub_distrib]
  have hbudget := mul_le_mul_of_nonneg_left hx.2 hk.dual_nonneg
  have hcomp := hk.budget_complementarity
  nlinarith

/-- KKT conditions are sufficient for global optimality in the exact-real model. -/
theorem objective_le_of_kkt {u c q x : ι → ℝ} {budget nu : ℝ}
    (hu : ∀ i, 0 ≤ u i) (hk : KKT u c budget q nu) (hx : Feasible budget x) :
    objective u c x ≤ objective u c q := by
  have hsum : objective u c x ≤ objective u c q +
      ∑ i, marginal (u i) (c i) (q i) * (x i - q i) := by
    unfold objective
    rw [← Finset.sum_add_distrib]
    exact Finset.sum_le_sum (fun i _ =>
      payoff_tangent (u i) (c i) (x i) (q i) (hu i) (hx.1 i) (hk.feasible.1 i))
  have hlinear := kkt_linear_nonpos hk hx
  linarith

/-- An exact-real a posteriori bound when marginal and complementarity residuals remain.

The hypotheses concern exact real numbers. Evaluating the displayed right-hand side
with ordinary floating-point arithmetic is a diagnostic, not an interval certificate.
-/
theorem objective_gap_le_of_approximate_kkt {u c q x delta : ι → ℝ}
    {budget nu epsilon : ℝ} (hu : ∀ i, 0 ≤ u i)
    (hq : Feasible budget q) (hx : Feasible budget x)
    (hnu : 0 ≤ nu) (hepsilon : 0 ≤ epsilon)
    (hmarginal : ∀ i, marginal (u i) (c i) (q i) ≤ nu + epsilon)
    (hcoordinate : ∀ i, (nu - marginal (u i) (c i) (q i)) * q i ≤ delta i) :
    objective u c x - objective u c q ≤
      nu * (budget - ∑ i, q i) + epsilon * budget + ∑ i, delta i := by
  have htangent : objective u c x ≤ objective u c q +
      ∑ i, marginal (u i) (c i) (q i) * (x i - q i) := by
    unfold objective
    rw [← Finset.sum_add_distrib]
    exact Finset.sum_le_sum (fun i _ =>
      payoff_tangent (u i) (c i) (x i) (q i) (hu i) (hx.1 i) (hq.1 i))
  have hcoord (i : ι) :
      marginal (u i) (c i) (q i) * (x i - q i) ≤
        nu * (x i - q i) + epsilon * x i + delta i := by
    have hmul := mul_le_mul_of_nonneg_right (hmarginal i) (hx.1 i)
    have hcomp := hcoordinate i
    nlinarith
  have hsum :
      (∑ i, marginal (u i) (c i) (q i) * (x i - q i)) ≤
        nu * ((∑ i, x i) - ∑ i, q i) + epsilon * (∑ i, x i) + ∑ i, delta i := by
    calc
      (∑ i, marginal (u i) (c i) (q i) * (x i - q i)) ≤
          ∑ i, (nu * (x i - q i) + epsilon * x i + delta i) :=
        Finset.sum_le_sum (fun i _ => hcoord i)
      _ = nu * ((∑ i, x i) - ∑ i, q i) + epsilon * (∑ i, x i) + ∑ i, delta i := by
        simp only [Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_sub_distrib]
  have hbudget_nu := mul_le_mul_of_nonneg_left hx.2 hnu
  have hbudget_epsilon := mul_le_mul_of_nonneg_left hx.2 hepsilon
  nlinarith

/-- With positive utility weights, every distinct feasible allocation is worse. -/
theorem objective_lt_of_ne_of_kkt {u c q x : ι → ℝ} {budget nu : ℝ}
    (hu : ∀ i, 0 < u i) (hk : KKT u c budget q nu)
    (hx : Feasible budget x) (hne : x ≠ q) :
    objective u c x < objective u c q := by
  classical
  have hex : ∃ i, x i ≠ q i := by
    by_contra h
    apply hne
    funext i
    by_contra hi
    exact h ⟨i, hi⟩
  obtain ⟨j, hj⟩ := hex
  have hsum : objective u c x < objective u c q +
      ∑ i, marginal (u i) (c i) (q i) * (x i - q i) := by
    unfold objective
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_lt_sum
    · intro i _
      exact payoff_tangent (u i) (c i) (x i) (q i) (le_of_lt (hu i))
        (hx.1 i) (hk.feasible.1 i)
    · exact ⟨j, Finset.mem_univ j,
        payoff_tangent_strict (u j) (c j) (x j) (q j) (hu j)
          (hx.1 j) (hk.feasible.1 j) hj⟩
  have hlinear := kkt_linear_nonpos hk hx
  linarith

/-- Equal objective value under positive weights forces equality of allocations. -/
theorem allocation_eq_of_objective_eq_of_kkt {u c q x : ι → ℝ} {budget nu : ℝ}
    (hu : ∀ i, 0 < u i) (hk : KKT u c budget q nu)
    (hx : Feasible budget x) (heq : objective u c x = objective u c q) : x = q := by
  by_contra hne
  have hlt := objective_lt_of_ne_of_kkt hu hk hx hne
  linarith

/-- Closed allocation formula, interpreted only with a positive denominator. -/
def closedAllocation (u c nu : ℝ) : ℝ := max 0 (u / (c + nu) - 1)

theorem closedAllocation_nonneg (u c nu : ℝ) : 0 ≤ closedAllocation u c nu :=
  le_max_left 0 (u / (c + nu) - 1)

/-- A task receives no time exactly when its initial benefit is below its price. -/
theorem closedAllocation_eq_zero_iff {u c nu : ℝ} (hden : 0 < c + nu) :
    closedAllocation u c nu = 0 ↔ u ≤ c + nu := by
  unfold closedAllocation
  rw [max_eq_left_iff]
  constructor
  · intro h
    have hdiv : u / (c + nu) ≤ 1 := by linarith
    have hmul := (div_le_iff₀ hden).mp hdiv
    simpa using hmul
  · intro h
    have hdiv : u / (c + nu) ≤ 1 := (div_le_iff₀ hden).mpr (by simpa using h)
    linarith

/-- Strictly greater initial benefit is exactly the active-task condition. -/
theorem closedAllocation_pos_iff {u c nu : ℝ} (hden : 0 < c + nu) :
    0 < closedAllocation u c nu ↔ c + nu < u := by
  have hzero := closedAllocation_eq_zero_iff (u := u) hden
  have hnonneg := closedAllocation_nonneg u c nu
  constructor
  · intro hpos
    by_contra h
    have heq := hzero.mpr (le_of_not_gt h)
    linarith
  · intro hlt
    by_contra h
    have heq : closedAllocation u c nu = 0 := le_antisymm (le_of_not_gt h) hnonneg
    have hle := hzero.mp heq
    linarith

/-- The formula satisfies the coordinate KKT conditions, including zero tasks. -/
theorem closedAllocation_stationarity {u c nu : ℝ} (hu : 0 < u)
    (hden : 0 < c + nu) :
    marginal u c (closedAllocation u c nu) ≤ nu ∧
      (nu - marginal u c (closedAllocation u c nu)) * closedAllocation u c nu = 0 := by
  by_cases hactive : c + nu < u
  · have hdiv : 1 < u / (c + nu) :=
      (lt_div_iff₀ hden).mpr (by simpa using hactive)
    have hpositive : 0 ≤ u / (c + nu) - 1 := by linarith
    have hq : closedAllocation u c nu = u / (c + nu) - 1 :=
      max_eq_right hpositive
    have hsum : 1 + closedAllocation u c nu = u / (c + nu) := by
      rw [hq]
      ring
    have hquot : u / (1 + closedAllocation u c nu) = c + nu := by
      rw [hsum]
      field_simp [ne_of_gt hu, ne_of_gt hden]
    have hm : marginal u c (closedAllocation u c nu) = nu := by
      unfold marginal
      rw [hquot]
      ring
    exact ⟨le_of_eq hm, by rw [hm]; simp⟩
  · have hbound : u ≤ c + nu := le_of_not_gt hactive
    have hq : closedAllocation u c nu = 0 :=
      (closedAllocation_eq_zero_iff hden).mpr hbound
    constructor
    · simp only [hq, marginal, add_zero, div_one]
      linarith
    · rw [hq]
      ring

/-- Budget feasibility and complementarity complete the KKT certificate. -/
theorem closedAllocation_kkt {u c : ι → ℝ} {budget nu : ℝ}
    (hu : ∀ i, 0 < u i) (hnu : 0 ≤ nu) (hden : ∀ i, 0 < c i + nu)
    (hbudget : (∑ i, closedAllocation (u i) (c i) nu) ≤ budget)
    (hcomp : nu * (budget - ∑ i, closedAllocation (u i) (c i) nu) = 0) :
    KKT u c budget (fun i => closedAllocation (u i) (c i) nu) nu := by
  exact {
    feasible := ⟨fun i => closedAllocation_nonneg (u i) (c i) nu, hbudget⟩
    dual_nonneg := hnu
    marginal_le := fun i => (closedAllocation_stationarity (hu i) (hden i)).1
    coordinate_complementarity := fun i =>
      (closedAllocation_stationarity (hu i) (hden i)).2
    budget_complementarity := hcomp
  }

/-- The positive-denominator formula is globally optimal under its stated budget conditions. -/
theorem closedAllocation_optimal {u c x : ι → ℝ} {budget nu : ℝ}
    (hu : ∀ i, 0 < u i) (hnu : 0 ≤ nu) (hden : ∀ i, 0 < c i + nu)
    (hbudget : (∑ i, closedAllocation (u i) (c i) nu) ≤ budget)
    (hcomp : nu * (budget - ∑ i, closedAllocation (u i) (c i) nu) = 0)
    (hx : Feasible budget x) :
    objective u c x ≤ objective u c (fun i => closedAllocation (u i) (c i) nu) :=
  objective_le_of_kkt (fun i => le_of_lt (hu i))
    (closedAllocation_kkt hu hnu hden hbudget hcomp) hx

/-- Positive weights also give uniqueness of the formula's certified solution. -/
theorem closedAllocation_unique {u c x : ι → ℝ} {budget nu : ℝ}
    (hu : ∀ i, 0 < u i) (hnu : 0 ≤ nu) (hden : ∀ i, 0 < c i + nu)
    (hbudget : (∑ i, closedAllocation (u i) (c i) nu) ≤ budget)
    (hcomp : nu * (budget - ∑ i, closedAllocation (u i) (c i) nu) = 0)
    (hx : Feasible budget x)
    (heq : objective u c x = objective u c (fun i => closedAllocation (u i) (c i) nu)) :
    x = fun i => closedAllocation (u i) (c i) nu :=
  allocation_eq_of_objective_eq_of_kkt hu
    (closedAllocation_kkt hu hnu hden hbudget hcomp) hx heq

/-- A zero multiplier covers the unconstrained optimum with unused budget. -/
theorem closedAllocation_zero_multiplier_optimal {u c x : ι → ℝ} {budget : ℝ}
    (hu : ∀ i, 0 < u i) (hc : ∀ i, 0 < c i)
    (hbudget : (∑ i, closedAllocation (u i) (c i) 0) ≤ budget)
    (hx : Feasible budget x) :
    objective u c x ≤ objective u c (fun i => closedAllocation (u i) (c i) 0) := by
  apply closedAllocation_optimal hu (le_refl 0) _ hbudget _ hx
  · intro i
    simpa using hc i
  · simp

/-- If every initial marginal benefit is nonpositive, assigning no time is optimal. -/
theorem zero_allocation_optimal {u c x : ι → ℝ} {budget : ℝ}
    (hu : ∀ i, 0 ≤ u i) (hc : ∀ i, u i ≤ c i) (hbudget : 0 ≤ budget)
    (hx : Feasible budget x) : objective u c x ≤ objective u c (fun _ => 0) := by
  have hk : KKT u c budget (fun _ => 0) 0 := {
    feasible := ⟨fun _ => le_refl 0, by simpa using hbudget⟩
    dual_nonneg := le_refl 0
    marginal_le := by
      intro i
      simp only [marginal, add_zero, div_one]
      linarith [hc i]
    coordinate_complementarity := by intro i; simp
    budget_complementarity := by simp
  }
  exact objective_le_of_kkt hu hk hx

/-- Exact certificate for the two-task, zero-cost, equal-weight synthetic scenario. -/
theorem equal_two_task_kkt :
    KKT (fun _ : Fin 2 => (1 : ℝ)) (fun _ => 0) 1 (fun _ => 1 / 2) (2 / 3) := by
  constructor
  · constructor
    · intro i
      norm_num
    · norm_num [Fin.sum_univ_two]
  · norm_num
  · intro i
    norm_num [marginal]
  · intro i
    norm_num [marginal]
  · norm_num [Fin.sum_univ_two]

/-- The exact balanced scenario is a genuine instance of the optimality theorem. -/
theorem equal_two_task_optimal (x : Fin 2 → ℝ) (hx : Feasible 1 x) :
    objective (fun _ => 1) (fun _ => 0) x ≤
      objective (fun _ : Fin 2 => 1) (fun _ => 0) (fun _ => 1 / 2) := by
  exact objective_le_of_kkt (by intro i; norm_num) equal_two_task_kkt hx

end

end CognitiveEvolution.Allocation
