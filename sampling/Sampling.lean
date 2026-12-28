/-
Copyright 2026 Ran Baixin
Released under the Apache 2.0 license.
Developed with OpenAI Codex (GPT-6).
-/
import Std

/-! Integer checks for the conditional bounds, parity cuts and convex loss.
Rational quantities in the first two lemmas are scaled to common units.
The matching-polytope theorem and its reduction are handled in the paper. -/
namespace FieldAudit

structure Box where
  loPlus : Int
  hiPlus : Int
  loMinus : Int
  hiMinus : Int
  loZero : Int
  hiZero : Int

def inside (b : Box) (r p n : Int) : Prop :=
  b.loPlus ≤ p ∧ p ≤ b.hiPlus ∧ b.loMinus ≤ n ∧ n ≤ b.hiMinus ∧
  b.loZero ≤ r-p-n ∧ r-p-n ≤ b.hiZero

def most (b : Box) (r : Int) := min b.hiPlus (r - b.loMinus - b.loZero)
def least (b : Box) (r : Int) := max b.loMinus (r - b.hiPlus - b.hiZero)

/-- Fill favorable mass first. The two coordinate optima are jointly attainable. -/
theorem favorable (b : Box) (r p n : Int) (ok : inside b r p n) :
    inside b r (most b r) (least b r) ∧ p ≤ most b r ∧ least b r ≤ n := by
  unfold inside at *
  unfold most least
  omega

/-- A loss of at most one distance unit per changed boundary coordinate
is paid for by the increase in the signed score. -/
theorem dominate (r p n p' n' h h' : Int)
    (a : p ≤ p') (b : n' ≤ n)
    (penalty : h-h' ≤ (p'-p)+(n-n') ∨
      h-h' ≤ max ((r-p-n)-(r-p'-n')) ((r-p'-n')-(r-p-n))) :
    p-n+h ≤ p'-n'+h' := by omega

/-- Selected counts inside and outside an arbitrary group subset.
f is the size of a proposed boundary pattern and j its overlap
with the observed boundary selection. -/
theorem oddCut (u v z a b f j t : Int)
    (win : t ≤ u - v + a - b)
    (odd : (t + (u+v+z) + f) % 2 = 1)
    (hf : j ≤ f) (hB : j ≤ z+a+b) :
    1 ≤ (u-v+a-b-t) + (z+a+b + f - 2*j) := by omega

/-- A pair of residual edges carries complementary values. -/
theorem subdivision (x d : Int) (hx : 0 ≤ x) (hd : x ≤ d) :
    x + (d-x) = d ∧ 0 ≤ (d-x) + (d-x) ∧ 0 ≤ x+x := by omega

/-- All dummy edges have boundary value 1−r/m. Excluding at least one
gives a distance at least one when 2r ≤ m. Units have been scaled by m. -/
theorem slackEdges (m r k : Int) (hm : 2 ≤ m) (hr : 0 ≤ r)
    (cap : 2*r ≤ m) (hk : 1 ≤ k) :
    m ≤ m*r + k*(m-2*r) := by
  have h1 := Int.mul_nonneg (show 0 ≤ m-2 by omega) hr
  have h2 := Int.mul_nonneg (show 0 ≤ k-1 by omega) (show 0 ≤ m-2*r by omega)
  rw [Int.sub_mul] at h1 h2
  rw [Int.one_mul] at h2
  omega

/-- Two former zero sites become opposite scores. -/
theorem neutralSpread (s t : Int) :
    2 * max 0 (s-t) ≤ max 0 (s-1-t) + max 0 (s+1-t) := by omega

/-- Uncrossing two score pairs cannot reduce the positive part of their sum. -/
theorem align (a b x y t : Int) (hab : a ≤ b) (hxy : x ≤ y) :
    max 0 (a+y-t) + max 0 (b+x-t) ≤ max 0 (a+x-t) + max 0 (b+y-t) := by omega

#print axioms favorable
#print axioms dominate
#print axioms oddCut
#print axioms subdivision
#print axioms slackEdges
#print axioms neutralSpread
#print axioms align

end FieldAudit
