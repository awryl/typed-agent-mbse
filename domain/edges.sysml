package DomainEdges {
    private import MetaOntology::*;

    // Concrete terms registered in the justification graph
    item guaranteeStructural : GuaranteeRegime {
        attribute :>> requiredType = "TokenBucketLimiter";
        attribute :>> regime = VerificationRegime::Structural;
        attribute :>> arbiterTool = "sysml-validate";
        attribute :>> minProofLevel = ProofLevel::Tested;
    }

    item guaranteeFunctional : GuaranteeRegime {
        attribute :>> requiredType = "AcquireTransitionContract";
        attribute :>> regime = VerificationRegime::Functional;
        attribute :>> arbiterTool = "z3";
        attribute :>> minProofLevel = ProofLevel::SmtProved;
    }

    item termIntent : ArtifactTerm {
        attribute :>> termId = "T-INTENT-001";
        attribute :>> termKind = TermKind::SysML_RequirementDef;
        attribute :>> languageId = "NaturalLanguage";
        attribute :>> filePath = "input/intent.txt";
        attribute :>> commitSha = "HEAD";
        attribute :>> guarantee = guaranteeStructural;
    }

    item termContract : ArtifactTerm {
        attribute :>> termId = "T-CONTRACT-001";
        attribute :>> termKind = TermKind::SysML_ConstraintDef;
        attribute :>> languageId = "SysMLv2";
        attribute :>> filePath = "domain/contracts.sysml";
        attribute :>> commitSha = "HEAD";
        attribute :>> guarantee = guaranteeFunctional;
    }

    item judgmentContract : TypingJudgment {
        attribute :>> subjectTermId = "T-CONTRACT-001";
        attribute :>> guarantee = guaranteeFunctional;
        attribute :>> isValid = false; // Pending SMT discharge by VerifierRunner
    }

    // First-class edge: Derivation T-INTENT-001 -> T-CONTRACT-001
    item edgeDerivation001 : DerivationEdge {
        attribute :>> edgeId = "E-DERIV-001";
        attribute :>> sourceTermId = "T-INTENT-001";
        attribute :>> targetTermId = "T-CONTRACT-001";
        attribute :>> generatorRole = "ModelSynthesizer";
        attribute :>> edgeJudgment = judgmentContract;
    }

    // First-class edge: Epistemic justification T-INTENT-001 => T-CONTRACT-001
    item edgeJustification001 : JustificationEdge {
        attribute :>> edgeId = "E-JUSTIF-001";
        attribute :>> sourceTermId = "T-INTENT-001";
        attribute :>> targetTermId = "T-CONTRACT-001";
        attribute :>> rationale = "AcquireTransitionContract formalizes strict token conservation and deterministic rejection upon insufficient balance.";
        attribute :>> edgeJudgment = judgmentContract;
    }
}
