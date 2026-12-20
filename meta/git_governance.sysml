package GitGovernance {
    private import ScalarValues::*;
    private import MetaOntology::*;
    private import AgentProtocol::*;

    enum def CyclePolicy {
        RejectImmediately;
    }

    enum def TraversalOrder {
        TopologicalKahn;
    }

    enum def FailurePolicy {
        AtomicReject;
    }

    part def DependencyGraphEvaluator {
        attribute graphFilePath : String = "domain/edges.sysml";
        attribute cyclePolicy : CyclePolicy = CyclePolicy::RejectImmediately;
        attribute traversalOrder : TraversalOrder = TraversalOrder::TopologicalKahn;
        attribute failurePolicy : FailurePolicy = FailurePolicy::AtomicReject;
        attribute hasCycles : Boolean;
        attribute replayedEdgesCount : Integer;
        attribute allDependentJudgmentsValid : Boolean;
    }

    part def GitWorkspace {
        attribute mainBranch : String = "main";
        attribute activeBranch : String;     // Required format: "wp/<wpId>-<role>"
        attribute worktreePath : String;     // Isolated directory per Git worktree
        attribute baseCommitSha : String;
        attribute squashOnMerge : Boolean = true;
    }

    constraint def MutationHookInvariant {
        in ws : GitWorkspace;
        in wp : WorkPackage;
        in eval : DependencyGraphEvaluator;
        (ws.activeBranch != ws.mainBranch) and
        (wp.latestJudgment.isValid == true) and
        (eval.hasCycles == false) and
        (eval.allDependentJudgmentsValid == true)
    }

    constraint def MergeReadinessRule {
        in ws : GitWorkspace;
        in wp : WorkPackage;
        in eval : DependencyGraphEvaluator;
        (wp.status == GateStatus::Validated) and
        (wp.latestJudgment.isValid == true) and
        (eval.hasCycles == false) and
        (eval.allDependentJudgmentsValid == true) and
        (ws.squashOnMerge == true)
    }
}
