# Primorial endpoint occupancy and growing moments

**Status, 23 December 2026.** The proposed proposition is elementary and
has no novelty claim. Blind audit `8c4d19b78f7044f2` is disputed: one
pass and one uncertain verdict, although both reports reconstructed the
argument without identifying an error. The audited mathematical packet
has SHA-256
`27ca3b8511f578afded3840f78237c91039ab49c89b2a086cd0fc461cc34f79e`.
Actual monetary cost is unknown, and no formal verification was performed.
The moment estimate below is unproved. Neither solves Erdős 200; the
moment route addresses only the `B=1` slice.

For integers `k→∞`, put `Q=product_{p≤k} p` and fix `1/2<theta<1`.
For prime `M`, set

    B = floor((M-floor(M^theta)-1)/((k-1)Q)),
    A_M(1) = #{1≤j<k : M-jQ is prime}.

If `B≥1`, every tested number exceeds `M^theta`.

## Unconditional lower bound

For every sufficiently large `k`, some prime `M` has `B=1` and

    A_M(1) ≥ (e^gamma+o(1)) log k - 1.                       (1)

Moreover, at least `Ω(Q/k)` distinct such endpoints satisfy

    A_M(1) ≥ (e^gamma/2+o(1)) log k - 1.                     (2)

Here `gamma` is Euler's constant. All these endpoints satisfy
`M≤exp(C_0 k)` for every fixed `C_0>1` and large enough `k`.

**Proof.** Put `delta=1/log k` and take

    I=[(1+delta)kQ,(2-delta)kQ].

The prime number theorem gives `log Q=(1+o(1))k` and
`P:=#{p prime in I}=(1+o(1))Q`. Mertens' product theorem gives
`phi(Q)=(e^(-gamma)+o(1))Q/log k`. All primes in `I` are coprime to
`Q`. A residue class modulo `Q` therefore contains at least
`P/phi(Q)=(e^gamma+o(1))log k` such primes. Choose its largest, `M`.
Each remaining prime equals `M-jQ` with `j≥1`. The interval has length
less than `kQ`, so `j≤k-1`; also each is a positive fixed proportion of
`M`, hence greater than `M^theta`. This proves (1).

For (2), classes with fewer than `P/(2 phi(Q))` primes contain at most
`P/2` primes in total. Every class contains at most `k` integers in
`I`, so at least `P/(2k)=Ω(Q/k)` classes contain at least
`P/(2 phi(Q))=(e^gamma/2+o(1))log k` primes. Their largest primes are
distinct endpoints, and the same argument yields (2).

Finally, `delta kQ` dominates `M^theta` and `Q`, since `Q=exp((1+o(1))k)`.
Thus `(k-1)Q ≤ M-floor(M^theta)-1 < 2(k-1)Q` throughout `I` for large
`k`, including the floors: each chosen endpoint has `B=1`. The bound on
`M` follows from `log Q=(1+o(1))k`. ∎

These lower bounds give order `log k` prime entries, not order
`k/log k`, and do not disprove the fixed-parameter moment proposal in
the accompanying note.

## Unproved sufficient class-moment target

Fix `epsilon>0` and set `r=ceil((1+epsilon)k/log k)`. For reduced
residue classes modulo `Q`, put `X_a=pi(2kQ;Q,a)` and write
`(X_a)_r=X_a(X_a-1)...(X_a-r+1)`. The following *unproved* uniform
bound, for any fixed `A>0`, would exclude all length-`k` prime
progressions in the `B=1` slice:

    (1/phi(Q)) sum_{a mod Q, (a,Q)=1} (X_a)_r
       ≤ exp(o(k)) (log k)^(A r).                            (3)

Indeed, such a progression has common difference `Q`, its terms are in
one reduced class, and its endpoint is at most `2kQ` for large `k`.
That summand contributes at least `(k)_r`, whereas (3) bounds the full
sum by `exp(k+o(k))`, strictly smaller than
`(k)_r=exp((1+epsilon)k+o(k))`. Here `r log log k=o(k)`.

[Leung, *Moments of primes in progressions*, Theorem 1.1](https://www.degruyterbrill.com/document/doi/10.1515/forum-2024-0292/pdf)
is conditional on a prime-tuple conjecture and treats fixed moment order,
with order-dependent constants and errors; it does not establish (3).
Even (3) would leave the growing range of positive multipliers unresolved.

## Heuristic stress test of the endpoint-wise proposal

In the separate [endpoint factorial-moment proposal](erdos-200-factorial-moment-route.md),
take `r=ceil(a k/log k)` and fixed `lambda<1`. For `B=1` the proposed
right side has logarithm `-(1-lambda)a k+o(k)` and is below 1. Since
the left side is an integer, this would force `A_M(1)<r` for every
admitted endpoint.

A prime-tuple heuristic predicts a different result when `a<1`: there
are `exp((1+o(1))k)` prime endpoints in a fixed interior interval, and
a chosen set of `r` preceding positions should all be prime with
probability `(e^gamma log k/k)^r exp(o(k))`. As
`binom(k-1,r)=exp(o(k))`, the predicted number of endpoint/subset pairs
is `exp((1-a)k+o(k))`. Thus `a<1` heuristically predicts exponentially
many pairs, `a>1` predicts none at the leading exponential scale, and
`a=1` needs lower-order analysis. This is a heuristic, not an
unconditional counterexample or a proof of a prime-tuple asymptotic.
