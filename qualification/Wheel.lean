import Std

-- Integer units. A world w is the true displacement. Claim c is acceptable
-- on the closed tolerance interval. A trusted witness z has error at most e.
def Near (c t w : Int) := c - t ≤ w ∧ w ≤ c + t

theorem noWitness (c t : Int) (ht : 0 ≤ t) :
    (∃ w, Near c t w) ∧ ∃ w, ¬ Near c t w := by
  unfold Near
  exact ⟨⟨c, by omega⟩, ⟨c+t+1, by omega⟩⟩

theorem oneWitness (c t z e : Int) (ht : 0 ≤ t) (he : 0 ≤ e) :
    (∀ w, Near z e w → ¬ Near c t w) ↔
    (c+t < z-e ∨ z+e < c-t) := by
  unfold Near
  constructor
  · intro h
    specialize h (max (c-t) (z-e))
    omega
  · intros
    omega

theorem inside (c t z e : Int) (he : 0 ≤ e) :
    (∀ w, Near z e w → Near c t w) ↔
    (c-t ≤ z-e ∧ z+e ≤ c+t) := by
  unfold Near
  constructor
  · intro h
    have l := h (z-e) (by omega)
    have r := h (z+e) (by omega)
    omega
  · intros
    omega

-- A report is a set of possible worlds. Multiple reports based on the
-- same fallible source should be grouped before applying a fault budget.
def misses {W : Type} (rows : List (W → Bool)) (w : W) :=
  (rows.filter (fun r => !(r w))).length

theorem exactAlarm {W : Type} (rows : List (W → Bool)) (allowed : W → Prop)
    (f : Nat) :
    (∀ w, misses rows w ≤ f → ¬ allowed w) ↔
    ∀ w, allowed w → f+1 ≤ misses rows w := by
  constructor
  · intro h w hw
    have hn : ¬ misses rows w ≤ f := fun le => h w le hw
    omega
  · intro h w le hw
    have := h w hw
    omega

theorem minimum {W : Type} (rows : List (W → Bool)) (allowed : W → Prop)
    (possible : ∃ w, allowed w) (f : Nat)
    (alarm : ∀ w, misses rows w ≤ f → ¬ allowed w) :
    f+1 ≤ rows.length := by
  obtain ⟨w,hw⟩ := possible
  have h := (exactAlarm rows allowed f).mp alarm w hw
  exact Nat.le_trans h (List.length_filter_le _ _)

theorem sharp (f : Nat) :
    ∃ rows : List (Bool → Bool), rows.length = f+1 ∧
      misses rows false ≤ f ∧ (∀ w, misses rows w ≤ f → w ≠ true) := by
  refine ⟨List.replicate (f+1) (fun w => !w), by simp, ?_, ?_⟩
  · simp [misses, List.filter_replicate]
  · intro w h e
    subst w
    simp [misses, List.filter_replicate] at h
    omega

#print axioms noWitness
#print axioms oneWitness
#print axioms inside
#print axioms exactAlarm
#print axioms minimum
#print axioms sharp

-- The algorithm requires both intervals to entail the same answer.
-- At least one must be valid. Agreement itself does not imply validity.
theorem alarmSound (x u v w : Int) (valid : Near u 20 w ∨ Near v 20 w)
    (alarm : max u v + 70 < x ∨ x < min u v - 70) : ¬ Near x 50 w := by
  unfold Near at *
  omega

theorem clearanceSound (x u v w : Int) (valid : Near u 20 w ∨ Near v 20 w)
    (a : Near x 30 u) (b : Near x 30 v) : Near x 50 w := by
  unfold Near at *
  omega

theorem sameReadings {W O : Type} (read : W → O) (good : W → Prop)
    (a b : W) (eq : read a = read b) (yes : good a) (no : ¬good b) :
    ¬ ∃ decideGood : O → Prop, ∀ w, decideGood (read w) ↔ good w := by
  rintro ⟨d,h⟩
  have ha := (h a).mpr yes
  rw [eq] at ha
  exact no ((h b).mp ha)
#print axioms alarmSound
#print axioms clearanceSound
#print axioms sameReadings

-- d is the measured base chord, u the true base chord and w the
-- camera chord. b covers wheel and synchronization error and r bounds
-- the lever-arm effect, all in the same integer units.
theorem feasible (d w b r : Int) (hb : 0 ≤ b) (hr : 0 ≤ r) :
    (∃ u, Near d b u ∧ Near u r w) ↔ Near d (b+r) w := by
  unfold Near
  constructor
  · rintro ⟨u,_,_⟩
    omega
  · intro h
    exact ⟨max (d-b) (w-r), by omega⟩

theorem minimumWheel (d c t b r : Int) (ht : 0 ≤ t) (hb : 0 ≤ b) (hr : 0 ≤ r) :
    (∀ w, (∃ u, Near d b u ∧ Near u r w) → ¬ Near c t w) ↔
      c+t < d-(b+r) ∨ d+(b+r) < c-t := by
  simp only [feasible d _ b r hb hr]
  exact oneWitness c t d (b+r) ht (by omega)

-- Omitting a positive lever term can produce a false alarm at equality.
theorem radiusMatters : Near 100 20 120 ∧ Near 120 20 140 ∧
    Near 190 50 140 ∧ 100+20 < (190:Int)-50 := by unfold Near; omega

-- The angle between poses is unchanged by a fixed camera alignment.
-- This theorem assumes an angle error budget in integer degrees.
theorem angular (c d w : Int) (h : Near d 2 w) (alarm : c+7 < d ∨ d+7 < c) :
    ¬ Near c 5 w := by unfold Near at *; omega
#print axioms feasible
#print axioms minimumWheel
#print axioms angular

-- If wheel slip is unbounded, a single independent channel can never
-- justify rejection by itself, regardless of nominal sensor accuracy.
theorem untrusted (c : Int) (r : Int → Bool) :
    ¬ (∀ w, misses [r] w ≤ 1 → ¬ Near c 50 w) := by
  intro h
  have := minimum [r] (Near c 50) ⟨c, by unfold Near; omega⟩ 1 h
  simp at this
#print axioms untrusted
