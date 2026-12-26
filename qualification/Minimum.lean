import Std
-- A nonempty uniform plane with n equally weighted slots and k valid.
-- Compare cross-products so that no integer division rounds the scale.
theorem wrong_iff (n k z d : Nat) (hk : k ≤ n) :
    k * z * d ≠ n * z * d ↔ k < n ∧ 0 < z ∧ 0 < d := by
  constructor
  · intro h
    by_cases a : k = n
    · simp [a] at h
    by_cases b : z = 0
    · simp [b] at h
    by_cases c : d = 0
    · simp [c] at h
    omega
  · rintro ⟨a,b,c⟩
    exact Nat.ne_of_lt (Nat.mul_lt_mul_of_pos_right (Nat.mul_lt_mul_of_pos_right a b) c)

theorem unique_weight (k z w : Nat) (hz : 0 < z) :
    k * z = w * z ↔ k = w := by
  exact ⟨Nat.eq_of_mul_eq_mul_right hz, fun h => by rw [h]⟩

-- One validity sum breaks this collision. Zero additional observations cannot.
theorem indistinguishable :
    ¬ ∃ f : Nat → Nat, ∀ k z : Nat, 0 < k → k ≤ 4 → 0 < z → f (k*z) = z := by
  rintro ⟨f,h⟩
  have a : f 4 = 4 := h 1 4 (by decide) (by decide) (by decide)
  have b : f 4 = 1 := h 4 1 (by decide) (by decide) (by decide)
  omega

#print axioms wrong_iff
#print axioms unique_weight
#print axioms indistinguishable

-- At sum 12, any additional message allowing exact reconstruction must
-- distinguish four planes. The encoder can inspect the whole input.
theorem three_messages_impossible
    (encode : Nat → Nat → Fin 3) (decode : Nat → Fin 3 → Nat)
    (ok : ∀ k z : Nat, 0 < k → k ≤ 4 → 0 < z → decode (k*z) (encode k z) = z) :
    False := by
  have a : decode 12 (encode 1 12) = 12 := ok 1 12 (by decide) (by decide) (by decide)
  have b : decode 12 (encode 2 6) = 6 := ok 2 6 (by decide) (by decide) (by decide)
  have c : decode 12 (encode 3 4) = 4 := ok 3 4 (by decide) (by decide) (by decide)
  have d : decode 12 (encode 4 3) = 3 := ok 4 3 (by decide) (by decide) (by decide)
  have inj : ∀ x y : Fin 3, decode 12 x ≠ decode 12 y → x.val ≠ y.val := by
    intro x y h he
    exact h (congrArg (decode 12) (Fin.ext he))
  have ab := inj _ _ (show decode 12 (encode 1 12) ≠ decode 12 (encode 2 6) by omega)
  have ac := inj _ _ (show decode 12 (encode 1 12) ≠ decode 12 (encode 3 4) by omega)
  have ad := inj _ _ (show decode 12 (encode 1 12) ≠ decode 12 (encode 4 3) by omega)
  have bc := inj _ _ (show decode 12 (encode 2 6) ≠ decode 12 (encode 3 4) by omega)
  have bd := inj _ _ (show decode 12 (encode 2 6) ≠ decode 12 (encode 4 3) by omega)
  have cd := inj _ _ (show decode 12 (encode 3 4) ≠ decode 12 (encode 4 3) by omega)
  omega

theorem four_messages_suffice (k z : Nat) (hk : 0 < k) (hn : k ≤ 4) :
    ∃ msg : Fin 4, (k*z) / (msg.val + 1) = z := by
  refine ⟨⟨k-1, by omega⟩, ?_⟩
  change k*z / (k-1+1) = z
  rw [show k-1+1 = k by omega, Nat.mul_comm]
  exact Nat.mul_div_cancel z hk

#print axioms three_messages_impossible
#print axioms four_messages_suffice
