package DomainContracts {
    private import ScalarValues::*;

    // 1. Structure & Ports of the system-under-design (Token Bucket Rate Limiter)
    item def AcquireRequest {
        attribute cost : Integer;
    }

    item def AcquireDecision {
        attribute granted : Boolean;
        attribute remainingTokens : Integer;
    }

    port def RateLimiterPort {
        in item req : AcquireRequest;
        out item res : AcquireDecision;
    }

    part def TokenBucketLimiter {
        attribute maxTokens : Integer;
        attribute tokens : Integer;
        port api : RateLimiterPort;
    }

    // 2. Functional contracts (preconditions, postconditions, invariants)
    constraint def CapacityInvariant {
        in limiter : TokenBucketLimiter;
        (limiter.maxTokens > 0) and
        (limiter.tokens >= 0) and
        (limiter.tokens <= limiter.maxTokens)
    }

    constraint def AcquireTransitionContract {
        in tokensBefore : Integer;
        in tokensAfter : Integer;
        in maxTokens : Integer;
        in cost : Integer;
        in granted : Boolean;
        (cost > 0) and
        (tokensBefore >= 0) and
        (tokensBefore <= maxTokens) and
        (
            ((tokensBefore >= cost) and (granted == true) and (tokensAfter == tokensBefore - cost)) or
            ((tokensBefore < cost) and (granted == false) and (tokensAfter == tokensBefore))
        )
    }
}
