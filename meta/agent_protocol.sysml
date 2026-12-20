package AgentProtocol {
    private import ScalarValues::*;
    private import MetaOntology::*;

    enum def RoleKind {
        IntentParser;       // Translates input/intent.txt into initial terms
        ModelSynthesizer;   // Synthesizes ArtifactTerms (structure, behavior, constraints)
        VerifierRunner;     // Executes the enforced arbiterTool and emits a TypingJudgment
        RepairAgent;        // Repairs faultyTermId from a localized VerificationCounterexample
        CodeEmitter;        // Emits Target_SourceCode and its corresponding RefinementEdge
    }

    enum def ModelCapabilityProfile {
        FastSynthesizer;
        DeepReasoner;
        FormalAuditor;
    }

    enum def GateStatus {
        Pending;
        InProgress;
        Rejected;
        Validated;
    }

    item def WorkPackage {
        attribute wpId : String;
        attribute sender : RoleKind;
        attribute receiver : RoleKind;
        item targetTerm : ArtifactTerm;
        item latestJudgment : TypingJudgment;
        attribute status : GateStatus;
    }

    port def WorkPackagePort {
        in item rx : WorkPackage;
        out item tx : WorkPackage;
    }

    part def AgentWorker {
        attribute role : RoleKind;
        attribute profile : ModelCapabilityProfile;
        port bus : WorkPackagePort;
    }
}
