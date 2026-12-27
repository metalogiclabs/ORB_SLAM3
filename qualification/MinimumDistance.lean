import Std
-- One of two nonempty integer intervals contains the truth, with no
-- information about which one. Centers use doubled units for half steps.
def Possible (a b c d x : Int) := (a ≤ x ∧ x ≤ b) ∨ (c ≤ x ∧ x ≤ d)
def Covers (a b c d center2 radius2 : Int) :=
  ∀ x, Possible a b c d x → center2 - radius2 ≤ 2*x ∧ 2*x ≤ center2 + radius2

theorem endpoints (a b c d y r : Int) (ab : a ≤ b) (cd : c ≤ d) :
    Covers a b c d y r ↔ y - r ≤ 2 * min a c ∧ 2 * max b d ≤ y + r := by
  constructor
  · intro h
    have ha := h a (.inl ⟨by omega,ab⟩)
    have hb := h b (.inl ⟨ab,by omega⟩)
    have hc := h c (.inr ⟨by omega,cd⟩)
    have hd := h d (.inr ⟨cd,by omega⟩)
    omega
  · intro h x hx
    unfold Possible at hx
    omega

theorem minimum (a b c d r : Int) (ab : a ≤ b) (cd : c ≤ d) :
    (∃ y, Covers a b c d y r) ↔ max b d - min a c ≤ r := by
  constructor
  · rintro ⟨y,h⟩
    have h' := (endpoints a b c d y r ab cd).mp h
    omega
  · intro h
    exact ⟨min a c + max b d, (endpoints _ _ _ _ _ _ ab cd).mpr (by omega)⟩

theorem uniqueOptimal (a b c d y : Int) (ab : a ≤ b) (cd : c ≤ d) :
    Covers a b c d y (max b d - min a c) ↔ y = min a c + max b d := by
  rw [endpoints _ _ _ _ _ _ ab cd]
  omega

-- A fixed midpoint of the two readings is not automatically minimax.
theorem equalRadius (w l e t : Int) (he : 0 ≤ e) :
    Covers (w-e) (w+e) (l-e) (l+e) (w+l) (2*t) ↔
      max w l - min w l + 2*e ≤ 2*t := by
  rw [endpoints _ _ _ _ _ _ (by omega) (by omega)]
  omega

-- More evidence must remove at least one endpoint of every over-wide pair.
theorem obstruction (P : Int → Prop) (x y t : Int) (hx : P x) (hy : P y)
    (gap : 2*t < y-x) :
    ¬ ∃ z : Int, ∀ u, P u → z-2*t ≤ 2*u ∧ 2*u ≤ z+2*t := by
  rintro ⟨z,h⟩
  have A := h x hx
  have B := h y hy
  omega

-- Even perfect agreement of the readings cannot substitute for the bounds.
theorem readingsAlone :
    ¬ ∃ f : Int → Int → Prop, ∀ w l e : Int, 0 ≤ e →
      (f w l ↔ ∃ z, Covers (w-e) (w+e) (l-e) (l+e) z 100) := by
  rintro ⟨f,h⟩
  have A := h 200 200 50 (by decide)
  have B := h 200 200 51 (by decide)
  rw [minimum _ _ _ _ _ (by decide) (by decide)] at A B
  exact (show ¬ (max (200+51 : Int) (200+51) - min (200-51) (200-51) ≤ 100) by decide)
    (B.mp (A.mpr (by decide)))

#print axioms endpoints
#print axioms minimum
#print axioms uniqueOptimal
#print axioms equalRadius
#print axioms obstruction
#print axioms readingsAlone
