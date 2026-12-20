package MetaOntology {
    private import ScalarValues::*;

    // 1. The three irreducible verification regimes
    enum def VerificationRegime {
        Structural;   // Model typing, OCL/SysML well-formedness (e.g., sysml-validate)
        Temporal;     // LTL/CTL properties, deadlock freedom (e.g., tlc, nusmv)
        Functional;   // Pre/postconditions, mathematical invariants (e.g., z3, dafny)
    }

    // 2. Ordered proof-level lattice
    enum def ProofLevel {
        Tested;           // Level 1: test execution
        ModelChecked;     // Level 2: finite state-space exploration (temporal)
        SmtProved;        // Level 3: automated SMT discharge (functional)
        AssistantProved;  // Level 4: interactive proof assistant certificate (Lean / Rocq)
    }

    // 3. Flat syntactic taxonomy of terms (for deterministic regime derivation)
    enum def TermKind {
        SysML_PartDef;
        SysML_PortDef;
        SysML_ItemDef;
        SysML_StateDef;
        SysML_ActionDef;
        SysML_ConstraintDef;
        SysML_RequirementDef;
        Target_SourceCode;
    }

    // 4. Guarantee Regime G(t) = (required type, arbiter verifier, minimum proof level)
    item def GuaranteeRegime {
        attribute requiredType : String;
        attribute regime : VerificationRegime;
        attribute arbiterTool : String;
        attribute minProofLevel : ProofLevel;
    }

    // 5. Flat artifact term (carries its GuaranteeRegime directly, with no nominal sub-hierarchy)
    item def ArtifactTerm {
        attribute termId : String;
        attribute termKind : TermKind;
        attribute languageId : String;
        attribute filePath : String;
        attribute commitSha : String;
        item guarantee : GuaranteeRegime;
    }

    // 6. Deterministic derivation binding: prevents agents from self-assigning their arbiter
    item def TypeToRegimeBinding {
        attribute termKind : TermKind;
        attribute enforcedRegime : VerificationRegime;
        attribute enforcedArbiter : String;
    }

    constraint def RegimeDerivationRule {
        in term : ArtifactTerm;
        in regimeBinding : TypeToRegimeBinding;
        (term.termKind == regimeBinding.termKind) implies
        ((term.guarantee.regime == regimeBinding.enforcedRegime) and
         (term.guarantee.arbiterTool == regimeBinding.enforcedArbiter))
    }

    // 7. Structured and model-localized counterexample
    item def SourceSpan {
        attribute filePath : String;
        attribute startLine : Integer;
        attribute endLine : Integer;
    }

    item def TraceStep {
        attribute stepIndex : Integer;
        attribute stateOrActionRef : String;
        attribute variableSnapshot : String;
    }

    item def VerificationCounterexample {
        attribute regime : VerificationRegime;
        attribute faultyTermId : String;
        attribute violatedTypeRef : String;
        item location : SourceSpan;
        item traceSteps : TraceStep[0..*];
    }

    // 8. Typing judgment: |- t : T
    item def TypingJudgment {
        attribute subjectTermId : String;
        item guarantee : GuaranteeRegime;
        attribute isValid : Boolean;
        item counterexample : VerificationCounterexample[0..1];
    }

    // 9. Semantic morphism as a verified first-class term
    enum def RefinementProofMode {
        FormalMorphism;         // Full formal proof (bisimulation / trace inclusion)
        ContractApproximation;  // A posteriori code verification against model-derived contracts
    }

    item def SemanticMorphismTerm {
        attribute morphismId : String;
        attribute proofMode : RefinementProofMode;
        attribute morphismKind : String;          // e.g., "trace-inclusion", "contract-satisfaction"
        item witnessArtifact : ArtifactTerm;      // Concrete witness file (.tla, .smt2, .lean)
        item morphismJudgment : TypingJudgment;
    }

    // 10. Justification graph edges (versioned first-class terms)
    abstract item def JustificationGraphEdge {
        attribute edgeId : String;
        attribute sourceTermId : String;    // t1
        attribute targetTermId : String;    // t2
        item edgeJudgment : TypingJudgment;
    }

    // Semantic refinement t1 [<= t2 (e.g., domain/ -> src/)
    item def RefinementEdge :> JustificationGraphEdge {
        item morphism : SemanticMorphismTerm;
    }

    // Derivation t1 -> t2 (provenance)
    item def DerivationEdge :> JustificationGraphEdge {
        attribute generatorRole : String;
    }

    // Epistemic justification t1 => t2 (sole edge permitting scoped natural-language rationale)
    item def JustificationEdge :> JustificationGraphEdge {
        attribute rationale : String;
    }

    // Acceptance invariant for a refinement edge
    constraint def ValidRefinementRule {
        in edge : RefinementEdge;
        (edge.morphism.morphismJudgment.isValid == true) and
        (edge.edgeJudgment.isValid == true)
    }
}
