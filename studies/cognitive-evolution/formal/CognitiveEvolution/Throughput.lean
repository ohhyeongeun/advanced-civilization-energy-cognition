import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic

/-!
# Conditional algebra of task-specific cognitive throughput

This file formalizes the real-valued accounting model, not a biological law.
`N` is a nonnegative system count (relaxed to a real number), `a` availability,
`q` the fraction of available time allocated to the task, `r` attempts per
allocated active second, and `p` task success probability. Units and empirical
identifiability are external modelling obligations, not Lean type assertions.
-/

namespace CognitiveEvolution.Throughput

/-- Successful tasks per observation second, under the stated accounting boundary. -/
def rate (N a q r p : ℝ) : ℝ := N * a * q * r * p

/-- The original four-factor expression when allocation is already in `r`. -/
def observedRate (N a r p : ℝ) : ℝ := N * a * r * p

theorem rate_nonneg {N a q r p : ℝ}
    (hN : 0 ≤ N) (ha : 0 ≤ a) (hq : 0 ≤ q) (hr : 0 ≤ r) (hp : 0 ≤ p) :
    0 ≤ rate N a q r p := by
  unfold rate
  positivity

theorem rate_pos {N a q r p : ℝ}
    (hN : 0 < N) (ha : 0 < a) (hq : 0 < q) (hr : 0 < r) (hp : 0 < p) :
    0 < rate N a q r p := by
  unfold rate
  positivity

@[simp] theorem rate_zero_availability (N q r p : ℝ) : rate N 0 q r p = 0 := by
  simp [rate]

@[simp] theorem rate_zero_allocation (N a r p : ℝ) : rate N a 0 r p = 0 := by
  simp [rate]

@[simp] theorem rate_zero_accuracy (N a q r : ℝ) : rate N a q r 0 = 0 := by
  simp [rate]

/-- Availability is monotone only with the other multiplicative factors nonnegative. -/
theorem mono_availability {N a b q r p : ℝ}
    (hN : 0 ≤ N) (hq : 0 ≤ q) (hr : 0 ≤ r) (hp : 0 ≤ p) (hab : a ≤ b) :
    rate N a q r p ≤ rate N b q r p := by
  unfold rate
  gcongr

theorem mono_allocation {N a q q' r p : ℝ}
    (hN : 0 ≤ N) (ha : 0 ≤ a) (hr : 0 ≤ r) (hp : 0 ≤ p) (hqq : q ≤ q') :
    rate N a q r p ≤ rate N a q' r p := by
  unfold rate
  gcongr

theorem mono_accuracy {N a q r p p' : ℝ}
    (hN : 0 ≤ N) (ha : 0 ≤ a) (hq : 0 ≤ q) (hr : 0 ≤ r) (hpp : p ≤ p') :
    rate N a q r p ≤ rate N a q r p' := by
  unfold rate
  gcongr

theorem mono_attempt_rate {N a q r r' p : ℝ}
    (hN : 0 ≤ N) (ha : 0 ≤ a) (hq : 0 ≤ q) (hp : 0 ≤ p) (hrr : r ≤ r') :
    rate N a q r p ≤ rate N a q r' p := by
  unfold rate
  gcongr

theorem mono_system_count {N N' a q r p : ℝ}
    (ha : 0 ≤ a) (hq : 0 ≤ q) (hr : 0 ≤ r) (hp : 0 ≤ p) (hNN : N ≤ N') :
    rate N a q r p ≤ rate N' a q r p := by
  unfold rate
  gcongr

/-- The number of successful attempts cannot exceed the number attempted. -/
theorem le_available_attempts {N a q r p : ℝ}
    (hN : 0 ≤ N) (ha : 0 ≤ a) (hq : 0 ≤ q) (hr : 0 ≤ r) (hp : p ≤ 1) :
    rate N a q r p ≤ N * a * q * r := by
  have h := mono_accuracy hN ha hq hr hp
  simpa [rate] using h

/-- Availability, allocation and success factors in `[0,1]` bound capacity by `N*r`. -/
theorem le_capacity {N a q r p : ℝ}
    (hN : 0 ≤ N) (_ha : 0 ≤ a) (ha1 : a ≤ 1)
    (hq : 0 ≤ q) (hq1 : q ≤ 1) (hr : 0 ≤ r) (hp : 0 ≤ p) (hp1 : p ≤ 1) :
    rate N a q r p ≤ N * r := by
  calc
    rate N a q r p ≤ rate N 1 q r p := mono_availability hN hq hr hp ha1
    _ ≤ rate N 1 1 r p := mono_allocation hN (by norm_num) hr hp hq1
    _ ≤ rate N 1 1 r 1 := mono_accuracy hN (by norm_num) (by norm_num) hr hp1
    _ = N * r := by simp [rate]

/-- These linear identities hold with all other inputs fixed; they are not causal claims. -/
theorem add_system_count (N M a q r p : ℝ) :
    rate (N + M) a q r p = rate N a q r p + rate M a q r p := by
  unfold rate
  ring

theorem scale_availability (k N a q r p : ℝ) :
    rate N (k * a) q r p = k * rate N a q r p := by
  unfold rate
  ring

theorem add_allocation (N a q q' r p : ℝ) :
    rate N a (q + q') r p = rate N a q r p + rate N a q' r p := by
  unfold rate
  ring

theorem scale_accuracy (k N a q r p : ℝ) :
    rate N a q r (k * p) = k * rate N a q r p := by
  unfold rate
  ring

/-- Allocation may be absorbed into the attempt rate exactly once. -/
theorem allocation_absorption (N a q r p : ℝ) :
    rate N a q r p = observedRate N a (q * r) p := by
  unfold rate observedRate
  ring

/-- Exact rescaling invariance: a throughput observation alone cannot separate `q` and `r`. -/
theorem allocation_rate_rescaling (N a q r p : ℝ) {k : ℝ} (hk : 0 < k) :
    rate N a (q / k) (k * r) p = rate N a q r p := by
  unfold rate
  field_simp [hk.ne']
  ring

/-- Scaling by `k ≥ 1` preserves the allocation interval and nonnegative attempt rate. -/
theorem rescaling_preserves_ranges {q r k : ℝ}
    (hq : 0 ≤ q) (hq1 : q ≤ 1) (hr : 0 ≤ r) (hk : 1 ≤ k) :
    (0 ≤ q / k ∧ q / k ≤ 1) ∧ 0 ≤ k * r := by
  have hk0 : 0 < k := by linarith
  constructor
  · constructor
    · exact div_nonneg hq hk0.le
    · apply (div_le_iff₀ hk0).2
      linarith
  · exact mul_nonneg hk0.le hr

/-- Two distinct, admissible allocation/rate pairs can give exactly the same throughput.
This is an algebraic non-identifiability witness with all other factors fixed.
-/
theorem nonidentifiable_allocation_rate (N a p : ℝ) {q r : ℝ}
    (hq : 0 < q) (hq1 : q ≤ 1) (hr : 0 < r) :
    ∃ q' r', (0 < q' ∧ q' ≤ 1) ∧ 0 < r' ∧ q' < q ∧ r < r' ∧
      rate N a q' r' p = rate N a q r p := by
  refine ⟨q / 2, 2 * r, ?_, ?_, ?_, ?_, ?_⟩
  · constructor <;> linarith
  · positivity
  · linarith
  · linarith
  · exact allocation_rate_rescaling N a q r p (by norm_num)

/-- When all four factors use the same observation block, throughput reduces to
observed successes per total second. Reproducing this identity is accounting,
not an independent empirical validation of a cognitive mechanism.
-/
theorem same_block_accounting_identity (Ttotal Tavailable Tactive trials successes : ℝ)
    (htotal : 0 < Ttotal) (havailable : 0 < Tavailable)
    (hactive : 0 < Tactive) (htrials : 0 < trials) :
    rate 1 (Tavailable / Ttotal) (Tactive / Tavailable)
      (trials / Tactive) (successes / trials) = successes / Ttotal := by
  unfold rate
  field_simp [htotal.ne', havailable.ne', hactive.ne', htrials.ne']
  ring

/-- Inserting allocation again after normalizing `r` multiplies the result by `q`. -/
theorem duplicate_allocation_identity (N a q r p : ℝ) :
    rate N a q (q * r) p = q * rate N a q r p := by
  unfold rate
  ring

theorem duplicate_allocation_le {N a q r p : ℝ}
    (hN : 0 ≤ N) (ha : 0 ≤ a) (hq : 0 ≤ q) (hq1 : q ≤ 1)
    (hr : 0 ≤ r) (hp : 0 ≤ p) :
    rate N a q (q * r) p ≤ rate N a q r p := by
  rw [duplicate_allocation_identity]
  simpa only [one_mul] using
    mul_le_mul_of_nonneg_right hq1 (rate_nonneg hN ha hq hr hp)

/-- With a positive task rate and genuinely partial allocation, double-counting is strict. -/
theorem duplicate_allocation_lt {N a q r p : ℝ}
    (hN : 0 < N) (ha : 0 < a) (hq : 0 < q) (hq1 : q < 1)
    (hr : 0 < r) (hp : 0 < p) :
    rate N a q (q * r) p < rate N a q r p := by
  rw [duplicate_allocation_identity]
  simpa only [one_mul] using
    mul_lt_mul_of_pos_right hq1 (rate_pos hN ha hq hr hp)

theorem aggregate_nonneg {ι : Type*} (s : Finset ι) (N a q r p : ι → ℝ)
    (hN : ∀ i ∈ s, 0 ≤ N i) (ha : ∀ i ∈ s, 0 ≤ a i)
    (hq : ∀ i ∈ s, 0 ≤ q i) (hr : ∀ i ∈ s, 0 ≤ r i)
    (hp : ∀ i ∈ s, 0 ≤ p i) :
    0 ≤ s.sum (fun i => rate (N i) (a i) (q i) (r i) (p i)) := by
  apply Finset.sum_nonneg
  intro i hi
  exact rate_nonneg (hN i hi) (ha i hi) (hq i hi) (hr i hi) (hp i hi)

theorem aggregate_le_capacity {ι : Type*} (s : Finset ι) (N a q r p : ι → ℝ)
    (hN : ∀ i ∈ s, 0 ≤ N i) (ha : ∀ i ∈ s, 0 ≤ a i ∧ a i ≤ 1)
    (hq : ∀ i ∈ s, 0 ≤ q i ∧ q i ≤ 1) (hr : ∀ i ∈ s, 0 ≤ r i)
    (hp : ∀ i ∈ s, 0 ≤ p i ∧ p i ≤ 1) :
    s.sum (fun i => rate (N i) (a i) (q i) (r i) (p i)) ≤
      s.sum (fun i => N i * r i) := by
  apply Finset.sum_le_sum
  intro i hi
  exact le_capacity (hN i hi) (ha i hi).1 (ha i hi).2
    (hq i hi).1 (hq i hi).2 (hr i hi) (hp i hi).1 (hp i hi).2

/-- A shared time budget bounds summed throughput when task rate and accuracy are fixed. -/
theorem shared_allocation_budget {ι : Type*} (s : Finset ι) (q : ι → ℝ)
    {N a r p : ℝ} (hN : 0 ≤ N) (ha : 0 ≤ a) (hr : 0 ≤ r) (hp : 0 ≤ p)
    (hbudget : s.sum q ≤ 1) :
    s.sum (fun i => rate N a (q i) r p) ≤ N * a * r * p := by
  have heq : s.sum (fun i => rate N a (q i) r p) = (N * a * r * p) * s.sum q := by
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro i hi
    unfold rate
    ring
  rw [heq]
  simpa only [mul_one] using mul_le_mul_of_nonneg_left hbudget
    (show 0 ≤ N * a * r * p by positivity)

/-- A strictly positive measured system power is required for physical efficiency. -/
theorem efficiency_nonneg {N a q r p P : ℝ}
    (hN : 0 ≤ N) (ha : 0 ≤ a) (hq : 0 ≤ q) (hr : 0 ≤ r) (hp : 0 ≤ p)
    (hP : 0 < P) :
    0 ≤ rate N a q r p / P :=
  div_nonneg (rate_nonneg hN ha hq hr hp) hP.le

end CognitiveEvolution.Throughput
