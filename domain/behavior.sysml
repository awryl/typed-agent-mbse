package DomainBehavior {
    private import ScalarValues::*;
    private import DomainContracts::*;

    // 3. Operational state machine (subject to Temporal verification / model checking)
    state def LimiterOperationalStates {
        entry; then Ready;

        state Ready;
        state Depleted;
        state Fault;

        transition ready_to_depleted
            first Ready
            then Depleted;

        transition depleted_to_ready
            first Depleted
            then Ready;
    }
}
