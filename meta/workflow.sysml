package AgentWorkflow {
    private import ScalarValues::*;
    private import MetaOntology::*;
    private import AgentProtocol::*;
    private import GitGovernance::*;

    state def GenerateVerifyRepairCycle {
        in item wp : WorkPackage;
        in part eval : DependencyGraphEvaluator;

        entry; then Generate;

        state Generate;
        state Verify;
        state Repair;
        state Accepted;

        transition generate_to_verify
            first Generate
            then Verify;

        transition verify_to_repair
            first Verify
            if (wp.latestJudgment.isValid == false)
            then Repair;

        transition repair_to_verify
            first Repair
            then Verify;

        transition verify_to_accepted
            first Verify
            if (wp.latestJudgment.isValid == true and
                wp.status == GateStatus::Validated and
                eval.hasCycles == false and
                eval.allDependentJudgmentsValid == true)
            then Accepted;
    }
}
