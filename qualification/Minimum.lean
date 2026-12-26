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
