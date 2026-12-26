import Std
-- Per-axis average velocity after subtracting the acceleration integral.
-- The residual is unknown initial velocity + constant bias times midpoint.
def line (v b t : Int) : Int := v + b*t

theorem constantBiasCancels (v b l m r : Int) :
    (r-l)*line v b m = (r-m)*line v b l + (m-l)*line v b r := by
  simp only [line, Int.mul_add, Int.sub_mul]
  have a : r * (b*m) = m * (b*r) := by ac_rfl
  have c : l * (b*m) = m * (b*l) := by ac_rfl
  have d : r * (b*l) = l * (b*r) := by ac_rfl
  omega

theorem twoSuffice (v b u d l m r : Int) (sep : l < r)
    (left : line v b l = line u d l) (right : line v b r = line u d r) :
    line v b m = line u d m := by
  have nz : r-l ≠ 0 := by omega
  apply Int.eq_of_mul_eq_mul_left nz
  rw [constantBiasCancels, constantBiasCancels u d, left, right]

theorem oneInsufficient (l m reading : Int) (different : m ≠ l) :
    ∃ v b u d : Int, line v b l = reading ∧ line u d l = reading ∧
      line v b m ≠ line u d m := by
  refine ⟨reading, 0, reading-l, 1, ?_⟩
  simp only [line, Int.one_mul, Int.zero_mul]
  omega

-- If residual curvature is unrestricted, even exact endpoint values
-- cannot constrain the missing interior value.
theorem noModel (l m r : Int) (a : l < m) (b : m < r) :
    ∃ f g : Int → Int, f l = g l ∧ f r = g r ∧ f m ≠ g m := by
  refine ⟨fun _ => 0, fun t => if t = m then 1 else 0, ?_⟩
  simp [show l ≠ m by omega,show r ≠ m by omega]

#print axioms constantBiasCancels
#print axioms twoSuffice
#print axioms oneInsufficient
#print axioms noModel
