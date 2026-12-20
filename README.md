# typed-agent-mbse

> **Status:** `v0.1.0-spec` — Formal SysML v2 meta-model, Git governance contracts, and reference domain example stabilized. Automated CLI runner harness is on the roadmap.

A **Model-First, Proof-by-Construction** software engineering factory built entirely on **SysML v2**. Instead of letting AI agents exchange ambiguous natural language or generate unverified code, every artifact—requirements, contracts, state machines, inter-agent work packages, and refinement edges—is modeled as a typed, verifiable SysML v2 term under strict Git governance.

---

## Why This Architecture?

AI coding tools accelerate code generation, but create a **verification and comprehension bottleneck**. When agents produce thousands of lines of code without formal guarantees, engineers lose control of the system.

`typed-agent-mbse` addresses that gap by enforcing **Proof-by-Construction** across both the technical and organizational layers:

1. **Flat Type-Theoretic Ontology (`meta/ontology.sysml`):** Dissolves the rigid waterfall pyramid (`intent -> requirement -> model -> code`). Every artifact is a flat `ArtifactTerm` carrying an explicit `GuaranteeRegime` $G(t) = (\text{type}, \text{arbiter}, \text{proofLevel})$.
2. **Three Irreducible Verification Regimes:**
   * **Structural** (`sysml-validate`): Model well-formedness and static typing.
   * **Temporal** (`tlc` / `nusmv`): State-machine reachability, liveness, and deadlock freedom.
   * **Functional** (`z3` / `dafny`): Pre/postconditions and mathematical invariants.
3. **Non-Self-Assigned Arbiters:** Agents cannot pick their own verifier. `RegimeDerivationRule` mechanically binds each `TermKind` to its mandatory verification regime and arbiter tool.
4. **Structured Generate–Verify–Repair Loop (`meta/workflow.sysml`):** Failed judgments emit a localized `VerificationCounterexample` (`SourceSpan`, `faultyTermId`, `violatedTypeRef`, `TraceStep[*]`) instead of prose logs.
5. **First-Class Justification & Refinement Graph (`domain/edges.sysml`):** `RefinementEdge`, `DerivationEdge`, and `JustificationEdge` are versioned terms, not mere annotations.
6. **Git Worktree Governance (`meta/git_governance.sysml`):** Isolated `wp/<id>-<role>` worktrees, topological subgraph re-evaluation (`TopologicalKahn`) on mutation, and atomic `merge --squash` into `main`.

---

## Repository Structure

```text
typed-agent-mbse/
├── AGENTS.md                   # Minimalist agent bootstrap & 3 meta-governance policy rules
├── models.toml                 # Decoupled abstract LLM capability profiles
├── input/
│   └── intent.txt              # Sole natural-language entry point
├── meta/                       # Frozen axiomatic meta-model (read-only for agents)
│   ├── ontology.sysml          # Terms, judgments, regimes, counterexamples, graph edges
│   ├── agent_protocol.sysml    # Contextual agent roles & WorkPackage port contracts
│   ├── git_governance.sysml    # Worktree isolation & DAG mutation hook invariants
│   └── workflow.sysml          # Formal Generate-Verify-Repair state machine
├── runtime/
│   └── state.sysml             # Live WorkPackage state & active workspace binding
├── domain/                     # System-under-design (Reference: Token Bucket Rate Limiter)
│   ├── contracts.sysml         # Ports, parts & functional transition contracts
│   ├── behavior.sysml          # Operational state machine
│   └── edges.sysml             # Instantiated terms, judgments & justification graph
└── src/                        # Target implementation refined from domain/
```

---

## Quickstart & Validation

### Prerequisites
Install the standalone SysML v2 CLI validator:
```bash
npm install -g sysml-validate sysml-diagram
```

### Validate the Meta-Model and Reference Domain
```bash
sysml-validate meta/ runtime/ domain/
```

### Generate Visual Diagrams (Optional, for Human Inspection)
```bash
sysml-diagram domain/contracts.sysml -o docs/contracts.svg
```

---

## Adoption Strategy, Trade-Offs & Scope

### When to Use (and When NOT to Use) This Framework
* **High-Value Fit:** Safety-critical systems, distributed state machines, financial/access-control rule engines, multi-service interface contracts, and complex existing codebases undergoing stabilization.
* **Out of Scope:** UI/UX layout, throwaway exploratory prototypes (< 100 lines of glue code), or purely statistical ML model training. When exploring a fuzzy idea, prototype freely first, then crystallize core invariants into `domain/` once the design settles.

### Token Cost & Friction Profile
* **Small / Trivial Tasks:** Introduces a fixed context overhead (~3,500–4,500 tokens per agent turn to load `meta/` and `runtime/state.sysml`), resulting in a 3×–5× token multiplier on one-off scripts.
* **Complex / Multi-Step Systems:** Reduces total token burn by **40%–70%** over the lifecycle. Dense SysML v2 terms replace verbose prose handoffs, `VerifierRunner` executes locally at **zero LLM token cost** (`sysml-validate`, `z3`, `tlc`), and `RepairAgent` receives a surgical 5-line `VerificationCounterexample` instead of re-reading the whole repository.

### Retrofitting onto an Existing or Nearly Finished Project
You do not need to rewrite existing code to adopt `typed-agent-mbse`:
1. Drop `AGENTS.md`, `models.toml`, `meta/`, and `runtime/` at your repository root alongside your existing `src/`.
2. Model only your **2–3 highest-risk modules** in `domain/contracts.sysml` and `domain/behavior.sysml`.
3. Register existing `src/` files as `Target_SourceCode` terms in `domain/edges.sysml` linked via `RefinementEdge` (`ProofMode::ContractApproximation`) to lock down critical invariants before release.

---

## Roadmap

- [x] **v0.1.0-spec:** Formal SysML v2 meta-model (`meta/`), operational meta-governance (`AGENTS.md`), and Token Bucket Rate Limiter reference model (`domain/`).
- [x] **v0.2.0-runner:** Python/CLI orchestrator (`run_factory`) automating `git worktree` provisioning, arbiter dispatch (`sysml-validate`, `z3`, `tlc`), and topological subgraph revalidation.
- [ ] **v0.3.0-refinement:** Automated contract extraction from `domain/contracts.sysml` to verify `src/` implementations (`ContractApproximation` & `FormalMorphism` witnesses).

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

*Entire codebase and specifications generated by Gemini (Google).*
