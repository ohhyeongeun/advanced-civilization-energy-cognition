import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic

/-!
# Exact real optimization of the illustrative investment model

The objective is the one in PAPER.md and `model.py`:
`A * log (1 + x) - c * x - d * x^2 / 2` on `0 ≤ x ≤ B`.
The proofs use the real logarithm's tangent inequality. No empirical premise
about evolution, intelligence, energy measurement or consciousness is asserted.
Real arithmetic does not certify the floating-point implementation of Python.
-/

namespace CognitiveEvolution.Investment

/-- Dimensionless illustrative objective; `x ≥ 0` is imposed in theorems. -/
noncomputable def fitness (A c d x : ℝ) : ℝ :=
  A * Real.log (1 + x) - c * x - d * x ^ 2 / 2

/-- The analytic first-order expression. Its optimality role is proved by a tangent bound. -/
noncomputable def slope (A c d x : ℝ) : ℝ := A / (1 + x) - c - d * x

def Feasible (B x : ℝ) : Prop := 0 ≤ x ∧ x ≤ B

@[simp] theorem fitness_zero (A c d : ℝ) : fitness A c d 0 = 0 := by
  simp [fitness]

/-- The logarithmic supporting-line inequality on the nonnegative domain. -/
theorem log_tangent_le {x y : ℝ} (hx : 0 ≤ x) (hy : 0 ≤ y) :
    Real.log (1 + y) - Real.log (1 + x) ≤ (y - x) / (1 + x) := by
  have hx1 : 0 < 1 + x := by linarith
  have hy1 : 0 < 1 + y := by linarith
  have h := Real.log_le_sub_one_of_pos (div_pos hy1 hx1)
  rw [Real.log_div hy1.ne' hx1.ne'] at h
  have heq : (1 + y) / (1 + x) - 1 = (y - x) / (1 + x) := by
    field_simp [hx1.ne']
  rwa [heq] at h

theorem log_tangent_lt {x y : ℝ} (hx : 0 ≤ x) (hy : 0 ≤ y) (hne : y ≠ x) :
    Real.log (1 + y) - Real.log (1 + x) < (y - x) / (1 + x) := by
  have hx1 : 0 < 1 + x := by linarith
  have hy1 : 0 < 1 + y := by linarith
  have hratio : (1 + y) / (1 + x) ≠ 1 := by
    intro h
    have h' := (div_eq_one_iff_eq hx1.ne').mp h
    exact hne (by linarith)
  have h := Real.log_lt_sub_one_of_pos (div_pos hy1 hx1) hratio
  rw [Real.log_div hy1.ne' hx1.ne'] at h
  have heq : (1 + y) / (1 + x) - 1 = (y - x) / (1 + x) := by
    field_simp [hx1.ne']
  rwa [heq] at h

/-- Exact tangent upper bound, retaining the quadratic remainder (nonpositive if `d ≥ 0`). -/
theorem fitness_tangent_le {A c d x y : ℝ}
    (hA : 0 ≤ A) (hx : 0 ≤ x) (hy : 0 ≤ y) :
    fitness A c d y ≤ fitness A c d x + slope A c d x * (y - x)
      - d * (y - x) ^ 2 / 2 := by
  have h := mul_le_mul_of_nonneg_left (log_tangent_le hx hy) hA
  unfold fitness slope
  simp only [div_eq_mul_inv] at h ⊢
  nlinarith

/-- A positive log coefficient makes the tangent inequality strict off its contact point. -/
theorem fitness_tangent_lt {A c d x y : ℝ}
    (hA : 0 < A) (hx : 0 ≤ x) (hy : 0 ≤ y) (hne : y ≠ x) :
    fitness A c d y < fitness A c d x + slope A c d x * (y - x)
      - d * (y - x) ^ 2 / 2 := by
  have h := mul_lt_mul_of_pos_left (log_tangent_lt hx hy hne) hA
  unfold fitness slope
  simp only [div_eq_mul_inv] at h ⊢
  nlinarith

/-- If initial marginal benefit does not cover linear cost, zero is globally optimal. -/
theorem zero_is_global_max {A c d y : ℝ}
    (hA : 0 ≤ A) (hAc : A ≤ c) (hd : 0 ≤ d) (hy : 0 ≤ y) :
    fitness A c d y ≤ fitness A c d 0 := by
  have h := fitness_tangent_le (c := c) (d := d) hA (show (0 : ℝ) ≤ 0 by rfl) hy
  have hlin : (A - c) * y ≤ 0 := mul_nonpos_of_nonpos_of_nonneg (by linarith) hy
  have hquad : 0 ≤ d * y ^ 2 / 2 := by positivity
  simp [slope] at h
  simpa only [fitness_zero] using (show fitness A c d y ≤ 0 by linarith)

theorem zero_is_strict_global_max {A c d y : ℝ}
    (hA : 0 ≤ A) (hc : 0 < c) (hAc : A ≤ c) (hd : 0 ≤ d) (hy : 0 < y) :
    fitness A c d y < fitness A c d 0 := by
  have hquad : 0 ≤ d * y ^ 2 / 2 := by positivity
  rcases hA.eq_or_lt with hA0 | hApos
  · have hcost : 0 < c * y := mul_pos hc hy
    simp only [← hA0, fitness, zero_mul, zero_sub, fitness_zero]
    linarith
  · have h := fitness_tangent_lt (c := c) (d := d) hApos
      (show (0 : ℝ) ≤ 0 by rfl) hy.le hy.ne'
    have hlin : (A - c) * y ≤ 0 := mul_nonpos_of_nonpos_of_nonneg (by linarith) hy.le
    simp [slope] at h
    simpa only [fitness_zero] using (show fitness A c d y < 0 by linarith)

/-- A nonnegative stationary point is a global maximizer when `A,d ≥ 0`. -/
theorem stationary_is_global_max {A c d x y : ℝ}
    (hA : 0 ≤ A) (hd : 0 ≤ d) (hx : 0 ≤ x) (hy : 0 ≤ y)
    (hstationary : slope A c d x = 0) :
    fitness A c d y ≤ fitness A c d x := by
  have h := fitness_tangent_le (c := c) (d := d) hA hx hy
  rw [hstationary, zero_mul, add_zero] at h
  have hquad : 0 ≤ d * (y - x) ^ 2 / 2 := by positivity
  linarith

/-- The stationary maximizer is unique when `A > 0` (including the case `d = 0`). -/
theorem stationary_is_strict_global_max {A c d x y : ℝ}
    (hA : 0 < A) (hd : 0 ≤ d) (hx : 0 ≤ x) (hy : 0 ≤ y)
    (hstationary : slope A c d x = 0) (hne : y ≠ x) :
    fitness A c d y < fitness A c d x := by
  have h := fitness_tangent_lt (c := c) (d := d) hA hx hy hne
  rw [hstationary, zero_mul, add_zero] at h
  have hquad : 0 ≤ d * (y - x) ^ 2 / 2 := by positivity
  linarith

/-- The budget endpoint is optimal if its first-order expression is nonnegative. -/
theorem budget_is_max {A c d B y : ℝ}
    (hA : 0 ≤ A) (hd : 0 ≤ d) (hB : 0 ≤ B) (hy : Feasible B y)
    (hslope : 0 ≤ slope A c d B) :
    fitness A c d y ≤ fitness A c d B := by
  have h := fitness_tangent_le (c := c) (d := d) hA hB hy.1
  have hlin : slope A c d B * (y - B) ≤ 0 :=
    mul_nonpos_of_nonneg_of_nonpos hslope (by linarith [hy.2])
  have hquad : 0 ≤ d * (y - B) ^ 2 / 2 := by positivity
  linarith

theorem budget_is_strict_max {A c d B y : ℝ}
    (hA : 0 < A) (hd : 0 ≤ d) (hB : 0 ≤ B) (hy : Feasible B y)
    (hslope : 0 ≤ slope A c d B) (hne : y ≠ B) :
    fitness A c d y < fitness A c d B := by
  have h := fitness_tangent_lt (c := c) (d := d) hA hB hy.1 hne
  have hlin : slope A c d B * (y - B) ≤ 0 :=
    mul_nonpos_of_nonneg_of_nonpos hslope (by linarith [hy.2])
  have hquad : 0 ≤ d * (y - B) ^ 2 / 2 := by positivity
  linarith

theorem slope_antitone {A c d x y : ℝ}
    (hA : 0 ≤ A) (hd : 0 ≤ d) (hx : 0 ≤ x) (hxy : x ≤ y) :
    slope A c d y ≤ slope A c d x := by
  have hx1 : 0 < 1 + x := by linarith
  have hy1 : 0 < 1 + y := by linarith
  have hdiv : A / (1 + y) ≤ A / (1 + x) := by
    apply (div_le_div_iff₀ hy1 hx1).2
    nlinarith
  have hmul : d * x ≤ d * y := mul_le_mul_of_nonneg_left hxy hd
  unfold slope
  linarith

/-- Clipping a nonnegative stationary maximizer at a nonnegative budget is valid. -/
theorem clipped_stationary_is_max {A c d u B : ℝ}
    (hA : 0 ≤ A) (hd : 0 ≤ d) (hu : 0 ≤ u) (hB : 0 ≤ B)
    (hroot : slope A c d u = 0) :
    Feasible B (min B u) ∧
      ∀ y, Feasible B y → fitness A c d y ≤ fitness A c d (min B u) := by
  constructor
  · exact ⟨le_min hB hu, min_le_left B u⟩
  · intro y hy
    by_cases hBu : B ≤ u
    · rw [min_eq_left hBu]
      apply budget_is_max hA hd hB hy
      have h := slope_antitone (c := c) hA hd hB hBu
      simpa only [hroot] using h
    · have huB : u ≤ B := le_of_lt (lt_of_not_ge hBu)
      rw [min_eq_right huB]
      exact stationary_is_global_max hA hd hu hy.1 hroot

theorem clipped_stationary_is_strict_max {A c d u B y : ℝ}
    (hA : 0 < A) (hd : 0 ≤ d) (hu : 0 ≤ u) (hB : 0 ≤ B)
    (hroot : slope A c d u = 0) (hy : Feasible B y) (hne : y ≠ min B u) :
    fitness A c d y < fitness A c d (min B u) := by
  by_cases hBu : B ≤ u
  · rw [min_eq_left hBu] at hne ⊢
    apply budget_is_strict_max hA hd hB hy _ hne
    have h := slope_antitone (c := c) hA.le hd hB hBu
    simpa only [hroot] using h
  · have huB : u ≤ B := le_of_lt (lt_of_not_ge hBu)
    rw [min_eq_right huB] at hne ⊢
    exact stationary_is_strict_global_max hA hd hu hy.1 hroot hne

/-- This algebraic condition is equivalent to vanishing of the first-order expression. -/
theorem stationary_of_product {A c d u : ℝ} (hu : 0 ≤ u)
    (hproduct : (1 + u) * (c + d * u) = A) :
    slope A c d u = 0 := by
  have hu1 : 1 + u ≠ 0 := by positivity
  have hdiv : A / (1 + u) = c + d * u := by
    apply (div_eq_iff hu1).2
    nlinarith [hproduct]
  simp [slope, hdiv]

theorem linear_root_nonneg {A c : ℝ} (hc : 0 < c) (hAc : c ≤ A) :
    0 ≤ A / c - 1 := by
  have h : 1 ≤ A / c := (le_div_iff₀ hc).2 (by simpa using hAc)
  linarith

theorem linear_root_stationary {A c : ℝ} (hc : 0 < c) (hAc : c < A) :
    slope A c 0 (A / c - 1) = 0 := by
  apply stationary_of_product (linear_root_nonneg hc hAc.le)
  field_simp [hc.ne']

/-- The rationalized positive root used by the Python implementation. -/
noncomputable def positiveRoot (A c d : ℝ) : ℝ :=
  2 * (A - c) / (c + d + Real.sqrt ((c + d) ^ 2 + 4 * d * (A - c)))

theorem positive_root_denominator_pos {A c d : ℝ} (hc : 0 < c) (hd : 0 ≤ d) :
    0 < c + d + Real.sqrt ((c + d) ^ 2 + 4 * d * (A - c)) := by
  have hs := Real.sqrt_nonneg ((c + d) ^ 2 + 4 * d * (A - c))
  linarith

theorem positive_root_pos {A c d : ℝ}
    (hc : 0 < c) (hd : 0 ≤ d) (hAc : c < A) :
    0 < positiveRoot A c d := by
  unfold positiveRoot
  exact div_pos (by linarith) (positive_root_denominator_pos hc hd)

/-- Rationalization changes neither the exact real root nor its optimality certificate. -/
theorem positive_root_eq_quadratic_formula {A c d : ℝ}
    (hc : 0 < c) (hd : 0 < d) (hAc : c < A) :
    positiveRoot A c d =
      (Real.sqrt ((c + d) ^ 2 + 4 * d * (A - c)) - (c + d)) / (2 * d) := by
  have hΔ : 0 ≤ (c + d) ^ 2 + 4 * d * (A - c) := by
    have hAc0 : 0 ≤ A - c := sub_nonneg.mpr hAc.le
    positivity
  have hs := Real.sq_sqrt hΔ
  have hden := positive_root_denominator_pos (A := A) hc hd.le
  unfold positiveRoot
  apply (div_eq_div_iff hden.ne' (show (2 : ℝ) * d ≠ 0 by positivity)).2
  nlinarith [hs]

theorem positive_root_product {A c d : ℝ}
    (hc : 0 < c) (hd : 0 < d) (hAc : c < A) :
    (1 + positiveRoot A c d) * (c + d * positiveRoot A c d) = A := by
  have hΔ : 0 ≤ (c + d) ^ 2 + 4 * d * (A - c) := by
    have hAc0 : 0 ≤ A - c := sub_nonneg.mpr hAc.le
    positivity
  have hs := Real.sq_sqrt hΔ
  rw [positive_root_eq_quadratic_formula hc hd hAc]
  field_simp [hd.ne']
  nlinarith [hs, congrArg (fun z : ℝ => d * z) hs]

theorem positive_root_stationary {A c d : ℝ}
    (hc : 0 < c) (hd : 0 < d) (hAc : c < A) :
    slope A c d (positiveRoot A c d) = 0 :=
  stationary_of_product (positive_root_pos hc hd.le hAc).le
    (positive_root_product hc hd hAc)

/-- Exact real version of the valid-parameter branches of `model.py/optimum`. -/
noncomputable def optimum (A c d B : ℝ) : ℝ :=
  if A ≤ c then 0 else
    if d = 0 then min B (A / c - 1) else min B (positiveRoot A c d)

/-- The complete piecewise closed form is feasible and globally optimal on `[0,B]`. -/
theorem optimum_correct {A c d B : ℝ}
    (hA : 0 ≤ A) (hc : 0 < c) (hd : 0 ≤ d) (hB : 0 ≤ B) :
    Feasible B (optimum A c d B) ∧
      ∀ y, Feasible B y → fitness A c d y ≤ fitness A c d (optimum A c d B) := by
  by_cases hAc : A ≤ c
  · simp only [optimum, if_pos hAc]
    exact ⟨⟨le_rfl, hB⟩, fun y hy => zero_is_global_max hA hAc hd hy.1⟩
  · have hAc' : c < A := lt_of_not_ge hAc
    by_cases hd0 : d = 0
    · subst d
      simpa only [optimum, if_neg hAc, if_pos rfl] using
        clipped_stationary_is_max hA (show (0 : ℝ) ≤ 0 by rfl)
          (linear_root_nonneg hc hAc'.le) hB (linear_root_stationary hc hAc')
    · have hd' : 0 < d := lt_of_le_of_ne hd (Ne.symm hd0)
      simpa only [optimum, if_neg hAc, if_neg hd0] using
        clipped_stationary_is_max hA hd (positive_root_pos hc hd hAc').le hB
          (positive_root_stationary hc hd' hAc')

theorem zero_budget_forces_zero {x : ℝ} (hx : Feasible 0 x) : x = 0 :=
  le_antisymm hx.2 hx.1

theorem optimum_zero_budget {A c d : ℝ}
    (hA : 0 ≤ A) (hc : 0 < c) (hd : 0 ≤ d) : optimum A c d 0 = 0 :=
  zero_budget_forces_zero (optimum_correct hA hc hd (by rfl)).1

/-- Strict optimality also covers the zero-investment and budget-boundary branches. -/
theorem optimum_strict {A c d B y : ℝ}
    (hA : 0 ≤ A) (hc : 0 < c) (hd : 0 ≤ d) (hB : 0 ≤ B)
    (hy : Feasible B y) (hne : y ≠ optimum A c d B) :
    fitness A c d y < fitness A c d (optimum A c d B) := by
  by_cases hAc : A ≤ c
  · simp only [optimum, if_pos hAc] at hne ⊢
    have hypos : 0 < y := lt_of_le_of_ne hy.1 (Ne.symm hne)
    exact zero_is_strict_global_max hA hc hAc hd hypos
  · have hAc' : c < A := lt_of_not_ge hAc
    have hApos : 0 < A := lt_trans hc hAc'
    by_cases hd0 : d = 0
    · subst d
      simp only [optimum, if_neg hAc, if_pos rfl] at hne ⊢
      exact clipped_stationary_is_strict_max hApos (show (0 : ℝ) ≤ 0 by rfl)
        (linear_root_nonneg hc hAc'.le) hB (linear_root_stationary hc hAc') hy hne
    · have hd' : 0 < d := lt_of_le_of_ne hd (Ne.symm hd0)
      simp only [optimum, if_neg hAc, if_neg hd0] at hne ⊢
      exact clipped_stationary_is_strict_max hApos hd (positive_root_pos hc hd hAc').le hB
        (positive_root_stationary hc hd' hAc') hy hne

theorem optimum_unique {A c d B y : ℝ}
    (hA : 0 ≤ A) (hc : 0 < c) (hd : 0 ≤ d) (hB : 0 ≤ B)
    (hy : Feasible B y) (heq : fitness A c d y = fitness A c d (optimum A c d B)) :
    y = optimum A c d B := by
  by_contra hne
  have h := optimum_strict hA hc hd hB hy hne
  linarith

end CognitiveEvolution.Investment
