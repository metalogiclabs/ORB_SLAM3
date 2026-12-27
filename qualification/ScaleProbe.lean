import Std
-- Units are quarter millimetres. lo and hi are integer mm.
def possible (lo hi y : Int) : Prop :=
  lo - 200 ≤ y ∧ y ≤ hi + 200
def normal (lo hi y : Int) : Prop :=
  4*lo - 200 ≤ y ∧ y ≤ 4*hi + 200
theorem separation (lo hi : Int) (h : lo ≤ hi) (pos : 0 ≤ lo) :
    (¬ ∃ y, possible lo hi y ∧ normal lo hi y) ↔ 4*lo > hi + 400 := by
  unfold possible normal
  constructor
  · intro hn
    by_cases g : 4*lo > hi + 400
    · exact g
    · exact False.elim (hn ⟨4*lo-200, by omega⟩)
  · rintro h ⟨y,hy⟩
    omega
theorem minimum (d : Int) (h : 0 ≤ d) :
    (¬ ∃ y, possible d d y ∧ normal d d y) ↔ 134 ≤ d := by
  rw [separation d d (by omega) h]
  omega
theorem cheapest (a b : Int) (p q : Prop) (ha : p)
    (order : q → a ≤ b) : ∀ c, (c = a ∧ p ∨ c = b ∧ q) → a ≤ c := by
  rintro c (⟨rfl,_⟩ | ⟨rfl,h⟩)
  · omega
  · exact order h
#print axioms separation
#print axioms minimum
#print axioms cheapest
theorem uncertainMinimum (d e : Int) (h : 0 ≤ e) (p : e ≤ d) :
    (¬ ∃ y, possible (d-e) (d+e) y ∧ normal (d-e) (d+e) y) ↔
    3*d > 400 + 5*e := by
  rw [separation (d-e) (d+e) (by omega) (by omega)]
  omega
#print axioms uncertainMinimum
