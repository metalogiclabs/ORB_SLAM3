import Std
-- A pose maps camera coordinates to map coordinates. This proof works for
-- arbitrary invertible coordinate changes; rigid transforms are a special case.
structure Change (X : Type) where
  toMap : X → X
  fromMap : X → X
  cancel : ∀ p, fromMap (toMap p) = p
  undo : ∀ p, toMap (fromMap p) = p

variable {X : Type}
def rel (a b : Change X) (p : X) := a.fromMap (b.toMap p)
def move (g a : Change X) : Change X where
  toMap := fun p => g.toMap (a.toMap p)
  fromMap := fun p => a.fromMap (g.fromMap p)
  cancel := by intro p; simp [Change.cancel]
  undo := by intro p; simp [Change.undo]

theorem common (g a b : Change X) : rel (move g a) (move g b) = rel a b := by
  funext p
  simp [rel,move,Change.cancel]

theorem compose (a b c : Change X) (p : X) :
    rel a b (rel b c p) = rel a c p := by
  simp [rel, Change.undo]

-- With different updates the same relative transform on every point is
-- recovered iff the two updates agree everywhere.
theorem required (g h a b : Change X) :
    rel (move g a) (move h b) = rel a b ↔ g.toMap = h.toMap := by
  constructor
  · intro H
    funext x
    have E := congrFun H (b.fromMap x)
    simp only [rel, move, b.undo] at E
    have K := congrArg (fun z => g.toMap (a.toMap z)) E
    simp only [a.undo, g.undo] at K
    exact K.symm
  · intro E
    funext x
    simp only [rel, move, ← E, g.cancel]

-- Even knowing that a correction occurred does not determine the step.
-- Worlds with old camera positions 0 and current reports 4.
theorem insufficient :
    ¬ ∃ d : Int → Int → Bool → Int, ∀ (x y k : Int), k ≠ 0 →
        d x (y+k) true = y-x := by
  rintro ⟨d,h⟩
  have u : d 0 4 true = 0 := h 0 0 4 (by decide)
  have v : d 0 4 true = 1 := h 0 1 3 (by decide)
  omega

#print axioms common
#print axioms compose
#print axioms required
#print axioms insufficient

-- Recover the exact change from the two reported steps. Neither translation
-- lengths nor angles alone are the input. The current pose cancels.
theorem recover (a b c : Change X) :
    (rel a c) ∘ (rel c b) = rel a b := by
  funext p
  exact compose a c b p

theorem uniqueBridge (a b c : Change X) (u : X → X) :
    (∀ p, u (rel b c p) = rel a c p) ↔ u = rel a b := by
  constructor
  · intro h
    funext x
    have H := h (rel c b x)
    rw [compose, compose] at H
    simpa only [rel, b.cancel] using H
  · intro h p
    rw [h]
    exact compose a b c p

-- A gate on the bridge is independent of the current camera pose.
theorem invariantGate (test : (X → X) → Bool) (a b c d : Change X) :
    test ((rel a c) ∘ (rel c b)) = test ((rel a d) ∘ (rel d b)) := by
  rw [recover, recover]

#print axioms recover
#print axioms uniqueBridge
#print axioms invariantGate
