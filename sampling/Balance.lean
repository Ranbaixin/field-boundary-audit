/-
Copyright 2026 Ran Baixin
Released under the Apache 2.0 license.
Developed with OpenAI Codex (GPT-6).
-/
import Std

/-! Arithmetic behind the least-dispersed law.
Numerators refer to a common probability denominator that can be doubled.
These lemmas condition on the parity fees in the paper. -/
namespace FieldAudit

/-- Failure at one integer makes the other parity sufficient.
n is total weight, d is the displacement from the lower integer in scaled
units, a and b are the two adjacent parity fees. -/
theorem deficits (n d a b : Int) (h : a + b ≥ n)
    (ha : 0 ≤ a) (hb : 0 ≤ b) :
    (n-d ≤ a ∧ d ≤ b) ∨
    (d < n-a ∧ n-a ≤ n ∧ n-a ≤ b) ∨
    (n-d < n-b ∧ n-b ≤ n ∧ n-b ≤ a) := by omega

/-- Given displacement d from the failed integer and r equal to
one minus its scaled fee, the three masses have the prescribed sum,
first moment about the center and absolute first moment. -/
theorem masses (n r d : Int) (hr : r ≤ n) (l : -r < d) (u : d < r) :
    let a := r-d
    let b := 2*(n-r)
    let c := r+d
    0 < a ∧ 0 ≤ b ∧ 0 < c ∧ a+b+c = 2*n ∧ c-a = 2*d ∧ a+c = 2*r := by
  dsimp
  omega

/-- On the final common scale take two leaf values n-c and a.
Every choice of boundary pattern passes its corresponding parity test.
The first fee is b. The opposite one is f. -/
theorem bothLeaves (a b c n f : Int) (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c)
    (hn : a+b+c=n) (hf : a+c ≤ f) :
    let x := n-c
    let y := a
    0 ≤ x ∧ x ≤ n ∧ 0 ≤ y ∧ y ≤ n ∧
    x+y = n-(c-a) ∧
    n ≤ (n-x)+y+b ∧ n ≤ x+(n-y)+b ∧
    n ≤ x+y+f ∧ n ≤ (n-x)+(n-y)+f := by
  dsimp
  omega

/-- The integral terminal edge indicators bound the absolute centered score. -/
theorem residual (x y : Int) (hx : 0 ≤ x) (hx' : x ≤ 1)
    (hy : 0 ≤ y) (hy' : y ≤ 1) :
    let s := 1-x-y
    max s (-s) ≤ 1-x+y := by dsimp; omega

/-- Every absolute-distance lower bound gives a hinge lower bound at the center. -/
theorem centeredHinge (s : Int) :
    2 * max 0 s = s + max s (-s) := by omega

def threeHinge (a b c h : Int) : Int :=
  a * max 0 (h-1) + b * max 0 h + c * max 0 (h+1)

/-- h is the integer center minus the hinge location.
A competitor has slope lower bounds by its mass n and mean displacement c-a.
At h=0 its absolute displacement is at least n-b by the parity cut.
It cannot improve the three-point hinge value at any integer location. -/
theorem leastHinge (a b c n h competitor : Int) (m : a+b+c=n)
    (nonneg : 0 ≤ competitor) (slope : n*h+c-a ≤ competitor)
    (cut : h=0 → c-a+(n-b) ≤ 2*competitor) :
    threeHinge a b c h ≤ competitor := by
  unfold threeHinge
  by_cases left : h ≤ -1
  · rw [show max 0 (h-1) = 0 by omega, show max 0 (h) = 0 by omega,
        show max 0 (h+1) = 0 by omega]
    simpa using nonneg
  by_cases right : 1 ≤ h
  · rw [show max 0 (h-1) = h-1 by omega, show max 0 (h) = h by omega,
        show max 0 (h+1) = h+1 by omega]
    rw [Int.mul_sub, Int.mul_add, Int.mul_one, Int.mul_one]
    rw [← m, Int.add_mul, Int.add_mul] at slope
    omega
  have z : h = 0 := by omega
  have pc := cut z
  rw [show max 0 (h-1) = 0 by omega, show max 0 h = 0 by omega,
      show max 0 (h+1) = 1 by omega, Int.mul_zero, Int.mul_zero, Int.mul_one]
  omega

#print axioms deficits
#print axioms masses
#print axioms bothLeaves
#print axioms residual
#print axioms centeredHinge
#print axioms leastHinge

end FieldAudit
