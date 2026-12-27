import Std

-- Let e be the positive separation of the estimate and truth. Orient
-- the axis from the estimate to the truth. x and y are signed measurement
-- errors on that axis. The test requires each reading to rule out the
-- entire tolerance interval. Units may be scaled for fixed point.
def rejects (e t b x : Int) := e+x > t+b ∨ e+x < -(t+b)

theorem singleComplete (e t b : Int) (he : e > t) (ht : t ≥ 0) (hb : b ≥ 0) :
    (∀ x, -b ≤ x → x ≤ b → rejects e t b x) ↔ e > t+2*b := by
  constructor
  · intro all
    have h := all (-b) (by omega) (by omega)
    unfold rejects at h
    omega
  · intro h x xl xh
    exact Or.inl (by omega)

theorem guarantee (e t a b : Int) (he : e > t) (ht : t ≥ 0)
    (ha : a ≥ 0) (hb : b ≥ 0) :
    (∀ x y, -a ≤ x → x ≤ a → -b ≤ y → y ≤ b →
      rejects e t a x ∧ rejects e t b y) ↔ e > t+2*max a b := by
  constructor
  · intro all
    have h := all (-a) (-b) (by omega) (by omega) (by omega) (by omega)
    unfold rejects at h
    omega
  · intro h x y xl xh yl yh
    exact ⟨Or.inl (by omega),Or.inl (by omega)⟩

-- If the second source is arbitrary it can agree with the estimate,
-- even when the first is perfect.
theorem veto (e t a b : Int) (ht : t ≥ 0) (hb : b ≥ 0) :
    ∃ y, ¬ (rejects e t a 0 ∧ rejects e t b y) := by
  refine ⟨-e, ?_⟩
  unfold rejects
  omega

#print axioms singleComplete
#print axioms guarantee
#print axioms veto
