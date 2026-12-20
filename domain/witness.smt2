; domain/witness.smt2
; Formal SMT-LIB2 proof obligation for AcquireTransitionContract -> CapacityInvariant
; Arbiter: Z3 (VerificationRegime::Functional, ProofLevel::SmtProved)

(set-logic QF_LIA)

(declare-const maxTokens Int)
(declare-const tokensBefore Int)
(declare-const tokensAfter Int)
(declare-const cost Int)
(declare-const granted Bool)

; 1. Preconditions (CapacityInvariant holds before request, and cost > 0)
(assert (> maxTokens 0))
(assert (>= tokensBefore 0))
(assert (<= tokensBefore maxTokens))
(assert (> cost 0))

; 2. Transition behavior (AcquireTransitionContract)
(assert (or
  (and (>= tokensBefore cost) (= granted true) (= tokensAfter (- tokensBefore cost)))
  (and (< tokensBefore cost) (= granted false) (= tokensAfter tokensBefore))
))

; 3. Negated safety postcondition (we ask Z3 to find ANY counterexample where CapacityInvariant fails)
(assert (not (and (>= tokensAfter 0) (<= tokensAfter maxTokens))))

(check-sat)
; Expected output: "unsat" (no counterexample exists -> safety invariant is mathematically proved for all integers)
