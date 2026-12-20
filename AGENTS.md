# SYSTEM BOOTSTRAP — TYPED-AGENT-MBSE (STABILIZED CORE V4)

## 1. Ontological & Execution Principles
1. **Flat Ontology:** Every artifact is a flat `ArtifactTerm` with no nominal hierarchy. The distinction between specification and implementation is strictly its position within a `TypingJudgment`.
2. **Natural Language Boundary:** Strictly confined to `input/intent.txt` (human entry point) and the `rationale` attributes / `doc /* ... */` blocks of `JustificationEdge` terms.
3. **Non-Self-Assigned Regimes:** The `VerificationRegime` (`Structural`, `Temporal`, `Functional`) of a term is mechanically derived via `TypeToRegimeBinding` from its `termKind`, never freely chosen by an agent.
4. **Structured Counterexamples:** Any failed judgment (`isValid == false`) must emit a localized `VerificationCounterexample` (`SourceSpan`, `faultyTermId`, `violatedTypeRef`, `TraceStep[*]`).
5. **Verified Edges & Git Isolation:** Every edge (`RefinementEdge`, `DerivationEdge`, `JustificationEdge`) must be instantiated in `domain/edges.sysml`. Never commit directly to `main`; operate exclusively inside the `worktreePath` and `wp/<id>-<role>` branch declared in `runtime/state.sysml`.

## 2. Operational Meta-Model Governance (`meta/`)
6. **Rule 1 — Frozen Core for Agents:** Founding definitions in `meta/` (`ArtifactTerm`, `TypingJudgment`, `VerificationRegime`, `ProofLevel`, `RegimeDerivationRule`, `MutationHookInvariant`) are **read-only** for agents. Modifying the core requires a signed human maintainer commit.
7. **Rule 2 — Tabular Extensions Only:** Agents may only propose non-destructive tabular additions to `meta/` (a new `TermKind`, a new `TypeToRegimeBinding` entry, or a new `ModelCapabilityProfile`). Modifying or deleting any existing `constraint def` is strictly prohibited.
8. **Rule 3 — Retroactive Replay on `domain/`:** Any mutation to `meta/` replays all existing judgments across `domain/` and `src/`. If any single judgment fails, the mutation is atomically rejected.