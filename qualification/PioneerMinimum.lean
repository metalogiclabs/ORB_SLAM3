import Std
-- Values 0 unknown, 1 inside, 2 outside. A source may be arbitrary.
abbrev V := Fin 3
def verdict (a b : V) : V := if a = b then a else 0
def enough (a b : V) (w l : Bool) : Prop :=
  ∀ x y : V, (w = true → x = a) → (l = true → y = b) →
    verdict x y = verdict a b
theorem soundPair (a b t : V) (h : a = t ∨ b = t) :
    verdict a b = 0 ∨ verdict a b = t := by
  unfold verdict
  split <;> grind
theorem exactMenu : ∀ a b : V, ∀ w l : Bool,
    enough a b w l ↔ ((w = true ∧ l = true) ∨
    (w = true ∧ a = 0) ∨ (l = true ∧ b = 0)) := by
  unfold enough verdict
  decide +kernel
theorem wheelFirst : ∀ a b : V,
    enough a b true (a != 0) ∧
    (a ≠ 0 → ¬ enough a b true false) := by
  simp only [exactMenu]
  decide
#print axioms exactMenu
#print axioms wheelFirst
#print axioms soundPair
