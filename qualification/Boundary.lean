import Std

-- Entries are the eight neighbors' support predicates. The center is
-- assumed supported on a two-return block. Missing image borders are true.
abbrev Ring := Fin 8 → Bool
def full (r : Ring) : Bool := decide (∀ i, r i = true)
def adapt (n : Nat) (support : Bool) (old : Nat) : Nat :=
  if n = 2 ∧ support = false then 0 else old

-- Safety contract for abstention, not a theorem about pose estimation.
def Safe (policy : Nat → Ring → Nat → Nat) :=
  ∀ r z, (∃ i, r i = false) → policy 2 r z = 0

theorem safe : Safe (fun n r z => adapt n (full r) z) := by
  rintro r z ⟨i, hi⟩
  have hn : ¬ ∀ j, r j = true := fun h => by simpa [hi] using h i
  simp [adapt, full, hn]

-- Every change made by adapt is forced for any safe repair.
theorem least_changes (p : Nat → Ring → Nat → Nat) (hp : Safe p)
    (n z : Nat) (r : Ring) (changed : adapt n (full r) z ≠ z) : p n r z ≠ z := by
  unfold adapt at changed
  split at changed
  next h =>
    obtain ⟨rfl, hf⟩ := h
    have hole : ∃ i, r i = false := by
      apply Classical.byContradiction
      intro hn
      have all : ∀ i, r i = true := by
        intro i
        cases he : r i with
        | false => exact False.elim (hn ⟨i,he⟩)
        | true => rfl
      simp [full, all] at hf
    rwa [hp r z hole]
  next => exact False.elim (changed rfl)

-- Any exact encoding must distinguish full coverage from every punctured
-- ring. Conversely full itself is a Bool and the decoder is adapt.
theorem necessary {α : Type} (encode : Ring → α) (decode : α → Nat)
    (correct : ∀ r, decode (encode r) = adapt 2 (full r) 1)
    (r s : Ring) (same : encode r = encode s) : full r = full s := by
  have h := congrArg decode same
  rw [correct, correct] at h
  cases hr : full r <;> cases hs : full s <;> simp_all [adapt]

-- No fixed probe set can omit any one of the eight positions.
theorem each_site (i : Fin 8) :
    ∃ r s : Ring, (∀ j, j ≠ i → r j = s j) ∧
      adapt 2 (full r) 1 ≠ adapt 2 (full s) 1 := by
  refine ⟨fun _ => true, fun j => decide (j ≠ i), ?_, ?_⟩
  · intro j hj
    simp [hj]
  · have h : ¬ ∀ j : Fin 8, decide (j ≠ i) = true := fun a => by simpa using a i
    have h0 : full (fun j => decide (j ≠ i)) = false := by
      unfold full
      exact decide_eq_false h
    rw [h0]
    simp [adapt, full]

#print axioms safe
#print axioms least_changes
#print axioms necessary
#print axioms each_site
