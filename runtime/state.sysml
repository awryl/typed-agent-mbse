package RuntimeState {
    private import MetaOntology::*;
    private import AgentProtocol::*;
    private import GitGovernance::*;
    private import DomainEdges::*;

    // Active deterministic binding: SysML_ConstraintDef -> Functional (Z3)
    item activeBinding : TypeToRegimeBinding {
        attribute :>> termKind = TermKind::SysML_ConstraintDef;
        attribute :>> enforcedRegime = VerificationRegime::Functional;
        attribute :>> enforcedArbiter = "z3";
    }

    part activeWorkspace : GitWorkspace {
        attribute :>> activeBranch = "wp/001-rate-limiter-contracts";
        attribute :>> worktreePath = "../worktrees/wp-001";
        attribute :>> baseCommitSha = "HEAD";
    }

    part activeGraphEvaluator : DependencyGraphEvaluator {
        attribute :>> hasCycles = false;
        attribute :>> replayedEdgesCount = 2;
        attribute :>> allDependentJudgmentsValid = false;
    }

    // Active WorkPackage pointing to the first concrete domain term: T-CONTRACT-001
    item activeWorkPackage : WorkPackage {
        attribute :>> wpId = "WP-001";
        attribute :>> sender = RoleKind::ModelSynthesizer;
        attribute :>> receiver = RoleKind::VerifierRunner;
        attribute :>> targetTerm = termContract;
        attribute :>> latestJudgment = judgmentContract;
        attribute :>> status = GateStatus::InProgress;
    }
}
