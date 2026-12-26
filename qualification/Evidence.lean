import Std

-- Observed returns only. Missing rays give no evidence of free space.
def evidence (t : Nat) (xs : List Nat) : Bool × Bool :=
  (xs.any (fun z => decide (0 < z ∧ z ≤ t)), xs.any (fun z => decide (t < z)))

-- A summary for aligned blocks composes by disjunction at every scale.
theorem combine (t : Nat) (xs ys : List Nat) :
    evidence t (xs ++ ys) =
    ((evidence t xs).1 || (evidence t ys).1,
     (evidence t xs).2 || (evidence t ys).2) := by
  simp [evidence, List.any_append]

-- Four different answers with the same abstaining tracker output.
def blocks : Fin 4 → List Nat
  | 0 => [0,0,0,0]
  | 1 => [1,2,0,0]
  | 2 => [3,4,0,0]
  | _ => [2,3,0,0]

-- Any implementation producing the same output on those witnesses.
theorem distinct : ∀ i j, evidence 2 (blocks i) = evidence 2 (blocks j) → i = j := by decide

theorem need_four (boundary : List Nat → Nat) (erase : ∀ i, boundary (blocks i) = 0)
    (enc : List Nat → Fin 3) (dec : Nat → Fin 3 → Bool × Bool)
    (ok : ∀ xs, dec (boundary xs) (enc xs) = evidence 2 xs) : False := by
  have inj (i j : Fin 4) (eq : (enc (blocks i)).val = (enc (blocks j)).val) : i = j := by
    apply distinct i j
    rw [← ok (blocks i), ← ok (blocks j), erase i, erase j, Fin.ext eq]
  have h01 := inj 0 1
  have h02 := inj 0 2
  have h03 := inj 0 3
  have h12 := inj 1 2
  have h13 := inj 1 3
  have h23 := inj 2 3
  omega

theorem enough (t : Nat) : ∃ enc : List Nat → Bool × Bool,
    ∀ xs, enc xs = evidence t xs := ⟨evidence t, fun _ => rfl⟩

#print axioms combine
#print axioms need_four
