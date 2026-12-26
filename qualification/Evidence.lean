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

-- For a variable threshold, store the positive extrema. A zero pair is empty.
def report (t : Nat) (p : Nat × Nat) : Bool × Bool :=
  (decide (0 < p.1 ∧ p.1 ≤ t), decide (t < p.2))

def addReturn (x : Nat) (p : Nat × Nat) : Nat × Nat :=
  if x = 0 then p else
  (if p.1 = 0 then x else min x p.1, max x p.2)

def extrema (xs : List Nat) := xs.foldr addReturn (0,0)

theorem exactSummary (t : Nat) (xs : List Nat) :
    report t (extrema xs) = evidence t xs := by
  induction xs with
  | nil => simp [report, extrema, evidence]
  | cons x xs ih =>
    change report t (addReturn x (extrema xs)) = evidence t ([x] ++ xs)
    rw [combine, ← ih]
    generalize extrema xs = p
    rcases p with ⟨a,b⟩
    by_cases hx : x = 0
    · simp [hx, addReturn, evidence]
    by_cases h : a = 0 <;>
      apply Prod.ext <;> apply Bool.eq_iff_iff.mpr <;> simp [report, addReturn, evidence, hx, h] <;> omega

-- A downstream decoder must distinguish any two different positive intervals.
theorem distinguish (a b c d : Nat) (ha : 0 < a) (hc : 0 < c)
    (eq : ∀ t, report t (a,b) = report t (c,d)) : a = c ∧ b = d := by
  have h1 := congrArg Prod.fst (eq a)
  have h2 := congrArg Prod.fst (eq c)
  have h3 := congrArg Prod.snd (eq b)
  have h4 := congrArg Prod.snd (eq d)
  simp [report, ha, hc] at h1 h2 h3 h4
  omega

-- All pairs are attainable by two positive samples next to an empty block.
def codes : List (Nat × Nat) := [(0,0)] ++ (List.range 6).flatMap (fun i =>
  (List.range (i+1)).map (fun j => (j+1,i+1)))
def signatures := codes.map (fun p => (List.range 7).map (fun t => report t p))
set_option maxRecDepth 10000 in
set_option maxHeartbeats 4000000 in
theorem size : signatures.eraseDups.length = 22 ∧ 2^4 < 22 ∧ 22 ≤ 2^5 := by decide

#print axioms exactSummary
#print axioms distinguish
#print axioms size
