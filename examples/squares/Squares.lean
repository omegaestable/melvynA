import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

theorem squares_bound (x y : ℝ) : (x + y)^2 ≤ 2 * (x^2 + y^2) := by
  nlinarith [sq_nonneg (x - y)]

theorem squares_eq (x y : ℝ) : (x + y)^2 = 2 * (x^2 + y^2) ↔ x = y := by
  constructor
  · intro h
    have hz : (x - y)^2 = 0 := by nlinarith
    exact sub_eq_zero.mp (sq_eq_zero_iff.mp hz)
  · rintro rfl
    ring

#print axioms squares_bound
#print axioms squares_eq
