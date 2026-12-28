import Mathlib.Tactic
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Basic

/-!
# CivilizationModel

Lean formalization of the algebraic relations used in
"초고도 문명의 다층적 에너지 공급 체계와 인지 자원 확장에 관한 이론적 연구"
(A Theoretical Study on Hierarchical Energy Supply Systems and Cognitive
Resource Expansion in Advanced Civilizations).

## Scope caveat

This file verifies only the *algebra* of the model: monotonicity, bounds,
and identities that follow from the stated formulas. It does **not** prove
the physical existence or feasibility of magnetic monopoles,
monopole-catalyzed matter conversion, whole-brain emulation, or any other
hypothetical technology assumed in the paper. Those remain unconfirmed
premises of the scenario.
-/

namespace CivilizationModel

open Finset

/-- Matter-conversion power `P = η · ṁ · c²`. -/
noncomputable def matterPower (η mdot c : ℝ) : ℝ := η * mdot * c ^ 2

/-- Dyson-swarm collected power `P = η · f · L`. -/
noncomputable def dysonPower (η f L : ℝ) : ℝ := η * f * L

/-- Lightsail thrust `F = 2P / c`. -/
noncomputable def lightsailForce (P c : ℝ) : ℝ := 2 * P / c

/-- Landauer minimum energy per erased bit `E = k_B · T · ln 2`. -/
noncomputable def landauerEnergy (kB T : ℝ) : ℝ := kB * T * Real.log 2

/-- Radiator area needed to reject power `P` at temperature `T`:
`A = P / (σ · T⁴)` (Stefan–Boltzmann). -/
noncomputable def radiatorArea (P σ T : ℝ) : ℝ := P / (σ * T ^ 4)

/-- Cognitive Resource Index: `CRI = log (C / C₀)`. -/
noncomputable def cri (C C₀ : ℝ) : ℝ := Real.log (C / C₀)

/-! ## Matter conversion -/

theorem matterPower_mono_eta {η₁ η₂ mdot c : ℝ}
    (hη : η₁ ≤ η₂) (hmdot : 0 ≤ mdot) :
    matterPower η₁ mdot c ≤ matterPower η₂ mdot c := by
  unfold matterPower
  have hc : 0 ≤ mdot * c ^ 2 := mul_nonneg hmdot (sq_nonneg c)
  calc η₁ * mdot * c ^ 2 = η₁ * (mdot * c ^ 2) := by ring
    _ ≤ η₂ * (mdot * c ^ 2) := by exact mul_le_mul_of_nonneg_right hη hc
    _ = η₂ * mdot * c ^ 2 := by ring

theorem matterPower_mono_mdot {η mdot₁ mdot₂ c : ℝ}
    (hη : 0 ≤ η) (hmdot : mdot₁ ≤ mdot₂) :
    matterPower η mdot₁ c ≤ matterPower η mdot₂ c := by
  unfold matterPower
  have hc : 0 ≤ η * c ^ 2 := mul_nonneg hη (sq_nonneg c)
  calc η * mdot₁ * c ^ 2 = (η * c ^ 2) * mdot₁ := by ring
    _ ≤ (η * c ^ 2) * mdot₂ := by exact mul_le_mul_of_nonneg_left hmdot hc
    _ = η * mdot₂ * c ^ 2 := by ring

theorem matterPower_nonneg {η mdot c : ℝ} (hη : 0 ≤ η) (hmdot : 0 ≤ mdot) :
    0 ≤ matterPower η mdot c := by
  unfold matterPower
  positivity

/-! ## Dyson swarm -/

/-- With efficiency and coverage fraction in `[0, 1]`, collected power
cannot exceed the star's luminosity. -/
theorem dysonPower_le_luminosity {η f L : ℝ}
    (_hη0 : 0 ≤ η) (hη1 : η ≤ 1) (hf0 : 0 ≤ f) (hf1 : f ≤ 1) (hL : 0 ≤ L) :
    dysonPower η f L ≤ L := by
  unfold dysonPower
  have h1 : η * f ≤ 1 := by
    calc η * f ≤ 1 * 1 := mul_le_mul hη1 hf1 hf0 (by norm_num)
      _ = 1 := one_mul 1
  calc η * f * L ≤ 1 * L := mul_le_mul_of_nonneg_right h1 hL
    _ = L := one_mul L

theorem dysonPower_mono_coverage {η f₁ f₂ L : ℝ}
    (hη : 0 ≤ η) (hf : f₁ ≤ f₂) (hL : 0 ≤ L) :
    dysonPower η f₁ L ≤ dysonPower η f₂ L := by
  unfold dysonPower
  have h : 0 ≤ η * L := mul_nonneg hη hL
  calc η * f₁ * L = (η * L) * f₁ := by ring
    _ ≤ (η * L) * f₂ := mul_le_mul_of_nonneg_left hf h
    _ = η * f₂ * L := by ring

/-! ## Lightsail -/

theorem lightsailForce_eq {P c : ℝ} (hc : c ≠ 0) :
    lightsailForce P c * c = 2 * P := by
  unfold lightsailForce
  field_simp

theorem lightsailForce_mono_power {P₁ P₂ c : ℝ} (hc : 0 < c) (hP : P₁ ≤ P₂) :
    lightsailForce P₁ c ≤ lightsailForce P₂ c := by
  unfold lightsailForce
  gcongr

/-! ## Landauer limit -/

theorem landauerEnergy_mono_temp {kB T₁ T₂ : ℝ}
    (hk : 0 ≤ kB) (hT : T₁ ≤ T₂) :
    landauerEnergy kB T₁ ≤ landauerEnergy kB T₂ := by
  unfold landauerEnergy
  have hlog : 0 ≤ Real.log 2 := Real.log_nonneg (by norm_num)
  have h : 0 ≤ kB * Real.log 2 := mul_nonneg hk hlog
  calc kB * T₁ * Real.log 2 = (kB * Real.log 2) * T₁ := by ring
    _ ≤ (kB * Real.log 2) * T₂ := mul_le_mul_of_nonneg_left hT h
    _ = kB * T₂ * Real.log 2 := by ring

theorem landauerEnergy_pos {kB T : ℝ} (hk : 0 < kB) (hT : 0 < T) :
    0 < landauerEnergy kB T := by
  unfold landauerEnergy
  have hlog : 0 < Real.log 2 := Real.log_pos (by norm_num)
  positivity

/-! ## Stefan–Boltzmann radiator -/

/-- The radiator area times the emitted flux equals the rejected power. -/
theorem radiatorArea_mul_flux {P σ T : ℝ} (hσ : σ ≠ 0) (hT : T ≠ 0) :
    radiatorArea P σ T * (σ * T ^ 4) = P := by
  unfold radiatorArea
  field_simp

/-- Hotter radiators need less area for the same rejected power. -/
theorem radiatorArea_antitone_temp {P σ T₁ T₂ : ℝ}
    (hP : 0 ≤ P) (hσ : 0 < σ) (hT₁ : 0 < T₁) (hT : T₁ ≤ T₂) :
    radiatorArea P σ T₂ ≤ radiatorArea P σ T₁ := by
  unfold radiatorArea
  apply div_le_div_of_nonneg_left hP
  · positivity
  · apply mul_le_mul_of_nonneg_left _ (le_of_lt hσ)
    exact pow_le_pow_left₀ (le_of_lt hT₁) hT 4

/-! ## Cognitive resource total -/

/-- Total cognitive resource `C = Σᵢ Nᵢ · qᵢ · sᵢ` over a finite index set. -/
noncomputable def cognitiveTotal {ι : Type*} (s : Finset ι)
    (N q speed : ι → ℝ) : ℝ :=
  ∑ i ∈ s, N i * q i * speed i

theorem cognitiveTotal_nonneg {ι : Type*} (s : Finset ι)
    (N q speed : ι → ℝ)
    (hN : ∀ i ∈ s, 0 ≤ N i) (hq : ∀ i ∈ s, 0 ≤ q i)
    (hs : ∀ i ∈ s, 0 ≤ speed i) :
    0 ≤ cognitiveTotal s N q speed := by
  unfold cognitiveTotal
  apply Finset.sum_nonneg
  intro i hi
  exact mul_nonneg (mul_nonneg (hN i hi) (hq i hi)) (hs i hi)

theorem cognitiveTotal_mono_N {ι : Type*} (s : Finset ι)
    (N₁ N₂ q speed : ι → ℝ)
    (hN : ∀ i ∈ s, N₁ i ≤ N₂ i) (hq : ∀ i ∈ s, 0 ≤ q i)
    (hs : ∀ i ∈ s, 0 ≤ speed i) :
    cognitiveTotal s N₁ q speed ≤ cognitiveTotal s N₂ q speed := by
  unfold cognitiveTotal
  apply Finset.sum_le_sum
  intro i hi
  have h : 0 ≤ q i * speed i := mul_nonneg (hq i hi) (hs i hi)
  calc N₁ i * q i * speed i = N₁ i * (q i * speed i) := by ring
    _ ≤ N₂ i * (q i * speed i) := mul_le_mul_of_nonneg_right (hN i hi) h
    _ = N₂ i * q i * speed i := by ring

/-! ## Cognitive Resource Index -/

theorem cri_mono {C₁ C₂ C₀ : ℝ} (hC₀ : 0 < C₀) (hC₁ : 0 < C₁) (hC : C₁ ≤ C₂) :
    cri C₁ C₀ ≤ cri C₂ C₀ := by
  unfold cri
  apply Real.log_le_log (by positivity)
  exact div_le_div_of_nonneg_right hC (le_of_lt hC₀)

/-! ## Multi-constraint population bound -/

/-- `N_max` as the minimum of finitely many constraint bounds is below
each individual bound. -/
theorem nmax_le_each {ι : Type*} [Nonempty ι] (s : Finset ι) (hs : s.Nonempty)
    (bound : ι → ℝ) {i : ι} (hi : i ∈ s) :
    s.inf' hs bound ≤ bound i :=
  Finset.inf'_le bound hi

/-- Two-constraint version: `min a b ≤ a` and `min a b ≤ b`. -/
theorem nmax_two_le (a b : ℝ) : min a b ≤ a ∧ min a b ≤ b :=
  ⟨min_le_left a b, min_le_right a b⟩

/-! ## Logistic growth -/

/-- Logistic growth rate `r · N · (1 - N / K)`. -/
noncomputable def logisticRate (r N K : ℝ) : ℝ := r * N * (1 - N / K)

theorem logisticRate_pos {r N K : ℝ}
    (hr : 0 < r) (hN : 0 < N) (hK : 0 < K) (hNK : N < K) :
    0 < logisticRate r N K := by
  unfold logisticRate
  have h : N / K < 1 := (div_lt_one hK).mpr hNK
  exact mul_pos (mul_pos hr hN) (sub_pos.mpr h)

theorem logisticRate_neg {r N K : ℝ}
    (hr : 0 < r) (hN : 0 < N) (hK : 0 < K) (hNK : K < N) :
    logisticRate r N K < 0 := by
  unfold logisticRate
  have h : 1 < N / K := (one_lt_div hK).mpr hNK
  have h1 : (1 - N / K) < 0 := by linarith
  have h2 : 0 < r * N := mul_pos hr hN
  exact mul_neg_of_pos_of_neg h2 h1

theorem logisticRate_eq_zero_at_capacity {r K : ℝ} (hK : K ≠ 0) :
    logisticRate r K K = 0 := by
  unfold logisticRate
  rw [div_self hK]
  simp

/-! ## Carnot heat-pump cancellation -/

/-- Cooling the computer to `T_c` lowers the Landauer energy to
`k_B T_c ln 2`, but an ideal (Carnot) heat pump rejecting heat at `T_r`
multiplies the total energy cost by `T_r / T_c`. The product is exactly
`k_B T_r ln 2`: the apparent gain cancels. -/
theorem carnot_cancellation {kB Tc Tr : ℝ} (hTc : Tc ≠ 0) :
    landauerEnergy kB Tc * (Tr / Tc) = kB * Tr * Real.log 2 := by
  unfold landauerEnergy
  field_simp
  ring

/-! ## Operations per radiator area ∝ T³ -/

/-- Bit erasures per unit radiator area per unit time: emitted flux
`σ T⁴` divided by Landauer energy `k_B T ln 2` equals
`(σ / (k_B ln 2)) · T³`. -/
theorem opsPerArea_eq {σ kB T : ℝ} (hk : kB ≠ 0) (hT : T ≠ 0)
    (_hlog : Real.log 2 ≠ 0) :
    (σ * T ^ 4) / landauerEnergy kB T = (σ / (kB * Real.log 2)) * T ^ 3 := by
  unfold landauerEnergy
  field_simp
  ring

/-- Hence operations per unit area are monotone in radiator temperature. -/
theorem opsPerArea_mono_temp {σ kB T₁ T₂ : ℝ}
    (hσ : 0 ≤ σ) (hk : 0 < kB) (hT₁ : 0 ≤ T₁) (hT : T₁ ≤ T₂) :
    (σ / (kB * Real.log 2)) * T₁ ^ 3 ≤ (σ / (kB * Real.log 2)) * T₂ ^ 3 := by
  have hlog : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hcoef : 0 ≤ σ / (kB * Real.log 2) := by positivity
  exact mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hT₁ hT 3) hcoef

end CivilizationModel
