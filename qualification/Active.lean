import Std
-- State includes pose and every pair still indistinguishable.
-- Edge requires swept clearance for every candidate.
variable {S : Type} {edge : S → S → Prop} {goal : S → Prop}
inductive Walk (e : S → S → Prop) : S → S → Nat → Prop where
  | stay (s) : Walk e s s 0
  | next {s t u n} : Walk e s t n → e t u → Walk e s u (n+1)

theorem bound (d : S → Nat)
    (lip : ∀ x y, edge x y → d y ≤ d x + 1)
    {s t n} (path : Walk edge s t n) : d t ≤ d s + n := by
  induction path with
  | stay => simp
  | next _ step ih =>
    have h := lip _ _ step
    omega

theorem minimum (d : S → Nat) {s t n} (path : Walk edge s t n)
    (done : goal t) (start : d s = 0)
    (lip : ∀ x y, edge x y → d y ≤ d x + 1)
    (ends : ∀ x, goal x → n ≤ d x) :
    (∃ x, Walk edge s x n ∧ goal x) ∧
    ∀ y m, Walk edge s y m → goal y → n ≤ m := by
  refine ⟨⟨t,path,done⟩,?_⟩
  intro y m p g
  have a := bound d lip p
  have b := ends y g
  omega

theorem impossible (inv : S → Prop) {s : S} (init : inv s)
    (closed : ∀ x y, inv x → edge x y → inv y)
    (excluded : ∀ x, inv x → ¬ goal x) :
    ∀ t n, Walk edge s t n → ¬ goal t := by
  intro t n p
  apply excluded
  induction p with
  | stay => assumption
  | next _ e ih => exact closed _ _ ih e

-- With identical observations for every action history, no decoder can
-- identify both locations, even when the path is chosen adaptively.
theorem twins {A O : Type} (obs : Bool → List A → O)
    (same : ∀ h, obs false h = obs true h) (decode : O → Bool) (h : List A) :
    ¬ (decode (obs false h) = false ∧ decode (obs true h) = true) := by
  rw [same h]
  simp
  <;> grind
#print axioms minimum
#print axioms impossible
#print axioms twins
