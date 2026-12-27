import Std

/- A coordinate of a rigidly mounted point is p_i + a_i, with a_i
   the rotated sensor-to-camera lever. One coordinate at a time.
   Integer units are arbitrary. Rotation computation is a premise. -/
def shift (p q a b : Int) := (q + b) - (p + a)

theorem uniqueCorrection (p q a b k : Int) :
    (q-p)+k = shift p q a b ↔ k = b-a := by
  unfold shift
  omega

theorem omitExactly (p q a b : Int) :
    q-p = shift p q a b ↔ a = b := by
  unfold shift
  omega

-- Any sufficient encoding of the two offsets must separate different
-- differences. Conversely, it suffices to recover just their difference.
theorem minimumEvidence {M : Type} (encode : Int → Int → M) :
    (∃ f : Int → M → Int, ∀ p q a b, f (q-p) (encode a b) = shift p q a b) ↔
    (∃ g : M → Int, ∀ a b, g (encode a b) = b-a) := by
  constructor
  · rintro ⟨f,h⟩
    refine ⟨f 0, ?_⟩
    intro a b
    simpa [shift] using h 0 0 a b
  · rintro ⟨g,h⟩
    refine ⟨fun d m => d + g m, ?_⟩
    intro p q a b
    change (q-p)+g (encode a b) = shift p q a b
    rw [h]
    unfold shift
    omega

-- Same uncorrected distance and same half-turn with lever 100.
-- Opposite translations produce different camera chord lengths.
theorem magnitudesInsufficient :
    ¬ ∃ f : Nat → Nat → Nat, ∀ d a b : Int,
      f d.natAbs (b-a).natAbs = (shift 0 d a b).natAbs := by
  rintro ⟨f,h⟩
  have u := h 200 100 (-100)
  have v := h (-200) 100 (-100)
  rw [show (-200 : Int).natAbs = (200 : Int).natAbs by decide] at v
  rw [show (shift 0 200 100 (-100)).natAbs = 0 by decide] at u
  rw [show (shift 0 (-200) 100 (-100)).natAbs = 400 by decide] at v
  omega

-- Scalar worst case given separate signed residual bounds, with no
-- correlation assumption. This is not a proof of the sensor bounds.
theorem sharp (s t r : Int) (hs : 0 ≤ s) (ht : 0 ≤ t) :
    (∀ x y : Int, -s ≤ x → x ≤ s → -t ≤ y → y ≤ t →
       -r ≤ x+y ∧ x+y ≤ r) ↔ s+t ≤ r := by
  constructor
  · intro h
    exact (h s t (by omega) (by omega) (by omega) (by omega)).2
  · intros
    omega

#print axioms uniqueCorrection
#print axioms omitExactly
#print axioms minimumEvidence
#print axioms magnitudesInsufficient
#print axioms sharp

-- The scalar query is weaker than vector recovery. The missing scalar
-- is twice the projection term plus squared lever change.
def sq (x y : Int) := x*x + y*y
def extra (x y u v : Int) :=
  (x*u + u*x + u*u) + (y*v + v*y + v*v)

theorem scalarIdentity (x y u v : Int) :
    sq (x+u) (y+v) = sq x y + extra x y u v := by
  simp only [sq, extra, Int.add_mul, Int.mul_add]
  omega

theorem scalarMinimum {M : Type} (encode : Int → Int → Int → Int → M) :
    (∃ f : Int → M → Int, ∀ x y u v,
      f (sq x y) (encode x y u v) = sq (x+u) (y+v)) ↔
    (∃ g : Int → M → Int, ∀ x y u v,
      g (sq x y) (encode x y u v) = extra x y u v) := by
  constructor
  · rintro ⟨f,h⟩
    refine ⟨fun d m => f d m - d, ?_⟩
    intro x y u v
    change f (sq x y) (encode x y u v) - sq x y = extra x y u v
    rw [h, scalarIdentity]
    omega
  · rintro ⟨g,h⟩
    refine ⟨fun d m => d + g d m, ?_⟩
    intro x y u v
    change sq x y + g (sq x y) (encode x y u v) = sq (x+u) (y+v)
    rw [h, scalarIdentity]

-- With exact witnesses the old two-source alarm cannot fire in this band.
theorem invisible (err tol w l : Int) :
    (err > tol+w ∧ err > tol+l) ↔ err > tol + max w l := by
  omega

#print axioms scalarIdentity
#print axioms scalarMinimum
#print axioms invisible
