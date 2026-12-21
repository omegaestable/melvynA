import Mathlib.Algebra.Field.Basic
import Mathlib.Data.Set.Basic
import Mathlib.Tactic.Ring

/- Quotient hyperfields only. We work with sets of representatives in the field.
   The proof only uses closure under products, the identity and nonvanishing.
   These hold for the image of every subgroup of the multiplicative group. -/
namespace QuotientExample

variable {K : Type*} [Field K]

def orbit (G : Set K) (x : K) : Set K :=
  {a | ∃ g ∈ G, a = x * g}

-- All representatives of all classes in the binary hypersum.
def hsum (G A B : Set K) : Set K :=
  {c | ∃ a ∈ A, ∃ b ∈ B, ∃ g ∈ G, c = (a + b) * g}

variable {G : Set K}

lemma add_mem (one : (1 : K) ∈ G) {A B : Set K} {a b : K}
    (ha : a ∈ A) (hb : b ∈ B) : a + b ∈ hsum G A B :=
  ⟨a, ha, b, hb, 1, one, (mul_one _).symm⟩

lemma lift_zero (mul : ∀ r ∈ G, ∀ s ∈ G, r * s ∈ G) (nz : ∀ r ∈ G, r ≠ 0)
    {x y z : K}
    (h : 0 ∈ hsum G (hsum G (orbit G x) (orbit G y)) (orbit G z)) :
    ∃ a ∈ orbit G x, ∃ b ∈ orbit G y, ∃ c ∈ orbit G z, a + b + c = 0 := by
  rcases h with ⟨u, hu, c, hc, w, hw, he⟩
  have e := (mul_eq_zero.mp he.symm).resolve_right (nz w hw)
  rcases hu with ⟨a, ⟨r, hr, rfl⟩, b, ⟨s, hs, rfl⟩, t, ht, rfl⟩
  rw [add_mul, mul_assoc, mul_assoc] at e
  exact ⟨_, ⟨_, mul r hr t ht, rfl⟩, _, ⟨_, mul s hs t ht, rfl⟩, c, hc, e⟩

theorem quotient_cubic (one : (1 : K) ∈ G)
    (mul : ∀ r ∈ G, ∀ s ∈ G, r * s ∈ G) (nz : ∀ r ∈ G, r ≠ 0) (x y z : K)
    (h : 0 ∈ hsum G (hsum G (orbit G x) (orbit G y)) (orbit G z)) :
    0 ∈ hsum G (hsum G (hsum G
        (hsum G (hsum G (orbit G (x^3)) (orbit G (y^3))) (orbit G (z^3)))
        (orbit G (-(x*y*z)))) (orbit G (-(x*y*z)))) (orbit G (-(x*y*z))) := by
  obtain ⟨a, ha, b, hb, c, hc, habc⟩ := lift_zero mul nz h
  have cube {x a : K} (hx : a ∈ orbit G x) : a^3 ∈ orbit G (x^3) := by
    obtain ⟨r, hr, rfl⟩ := hx
    exact ⟨r*r*r, mul _ (mul _ hr _ hr) _ hr, by ring⟩
  have negprod : -(a*b*c) ∈ orbit G (-(x*y*z)) := by
    obtain ⟨r, hr, rfl⟩ := ha
    obtain ⟨s, hs, rfl⟩ := hb
    obtain ⟨t, ht, rfl⟩ := hc
    exact ⟨r*s*t, mul _ (mul _ hr _ hs) _ ht, by ring⟩
  have total : a^3 + b^3 + c^3 + -(a*b*c) + -(a*b*c) + -(a*b*c) = 0 := by
    have eq : c = -(a+b) := eq_neg_of_add_eq_zero_right habc
    rw [eq]
    ring
  rw [← total]
  have three := add_mem one (add_mem one (cube ha) (cube hb)) (cube hc)
  exact add_mem one (add_mem one (add_mem one three negprod) negprod) negprod

#print axioms lift_zero
#print axioms quotient_cubic
end QuotientExample
