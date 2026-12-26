import Std
-- none = abstain. true = alarm, false = within tolerance.
abbrev V := Option Bool
def decide3 (e c i : V) : V :=
  if e = c then e else if c = i then c else if e = i then e else none
def wrong (truth : Bool) (r : V) : Nat := if r = some (!truth) then 1 else 0
abbrev feasible (e c i : V) (t : Bool) := wrong t e + wrong t c + wrong t i ≤ 1

-- Every admissible truth is considered. An unknown answer has two witnesses.
theorem exactDecision (e c i : V) (t : Bool) :
    decide3 e c i = some t ↔ ¬ feasible e c i (!t) := by
  rcases e with _|(_|_) <;> rcases c with _|(_|_) <;>
    rcases i with _|(_|_) <;> cases t <;> decide

theorem safe (e c i : V) (t : Bool) (h : feasible e c i t) :
    decide3 e c i = none ∨ decide3 e c i = some t := by
  cases he : decide3 e c i with
  | none => exact Or.inl rfl
  | some v =>
    right
    have ne := (exactDecision e c i v).mp he
    cases v <;> cases t <;> simp_all

-- First buy E and C, then I iff unresolved.
def spend (e c : V) : Nat := if e = c then 22 else 43
def oracle (e c i : V) : Nat :=
  if e = c then 22 else if c = i then 41 else 43

theorem fixedPair (e c : V) :
    (∀ i j, decide3 e c i = decide3 e c j) ↔ e = c := by
  constructor
  · intro h
    have h1 := h e c
    rcases e with _|(_|_) <;> rcases c with _|(_|_) <;>
      simp_all [decide3]
  · intro h i j
    simp [decide3,h]

-- I gives the central chain for free. The possible closed purchases are
-- empty, E, C, EC, CI, ECI. No single report ever determines the result.
theorem single (e : V) : decide3 e (some true) (some true) ≠
    decide3 e (some false) (some false) := by
  rcases e with _|(_|_) <;> decide
theorem singleC (c : V) : decide3 (some true) c (some true) ≠
    decide3 (some false) c (some false) := by
  rcases c with _|(_|_) <;> decide

theorem fixedCI (c i : V) :
    (∀ e f, decide3 e c i = decide3 f c i) ↔ c = i := by
  constructor
  · intro h
    have h1 := h c i
    rcases c with _|(_|_) <;> rcases i with _|(_|_) <;> simp_all [decide3]
  · intro h e f
    subst i
    rcases c with _|(_|_) <;> simp [decide3] <;> split <;> simp_all

def sufficient (e c i : V) (k : Nat) :=
  (22 ≤ k ∧ e=c) ∨ (41 ≤ k ∧ c=i) ∨ 43 ≤ k
theorem least (e c i : V) (k : Nat) :
    sufficient e c i k ↔ oracle e c i ≤ k := by
  unfold sufficient oracle
  by_cases h : e = c
  · rw [if_pos h]
    simp [h] <;> omega
  · rw [if_neg h]
    by_cases j : c = i
    · rw [if_pos j]
      simp only [h, and_false, false_or]
      simp [j] <;> omega
    · rw [if_neg j]
      simp [h,j]

theorem overhead (e c i : V) : spend e c ≤ oracle e c i + 2 := by
  unfold spend oracle
  split <;> simp_all <;> try split <;> decide

-- Any deterministic policy must eventually buy either EC or CI first.
-- Before committing it can see at most C (or E, which commits it to EC).
-- Grant it C up front. true means EC, false means CI.
def policy (p : V → Bool) (e c i : V) : Nat :=
  if p c then spend e c else if c = i then 41 else 43
theorem lower (p : V → Bool) :
    ∃ e c i, oracle e c i + 2 ≤ policy p e c i := by
  cases h : p none with
  | false => exact ⟨none,none,some true,by simp [policy,h,oracle]⟩
  | true => exact ⟨some true,none,none,by simp [policy,h,oracle,spend]⟩

#print axioms exactDecision
#print axioms safe
#print axioms fixedPair
#print axioms single
#print axioms singleC
#print axioms fixedCI
#print axioms least
#print axioms overhead
#print axioms lower

-- If all three depend on a single potentially faulty source, either
-- truth can coexist with the same reports. Only deferral is universal.
theorem sharedFailure (out : V)
    (h : ∀ t : Bool, out = none ∨ out = some t) : out = none := by
  rcases h true with hx | hx
  · exact hx
  · have hf := h false
    simp [hx] at hf
#print axioms sharedFailure
