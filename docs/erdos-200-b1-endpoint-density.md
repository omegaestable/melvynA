# A relative bound for the one-difference endpoint case

**Frozen candidate, 23 December 2026.** The structural agent proposed
the endpoint-counting argument; the host suggested the sharper constant
and the structural agent checked the singular endpoint. The frozen
mathematical packet, SHA-256
`73cd61f2cd68072e0157d10957a23c92bb6a2b1ff46da7c57366680dbd2a6b0b`,
received two independent low-effort blind passes in `f87c958efd954fef`.
DeepSeek V4.1 Flash and Inkling 2 Small used a 24,576-token output ceiling;
their actual monetary cost is unknown.
One report called `D_A` the number of residue classes in one sentence;
the correct count is `P_A D_A`, which that report used correctly in the
subsequent computation. This is a partial result with no formal
verification or novelty claim. It does not establish Erdős 200.

Fix `1/2<theta<1` and `1<A<2`. Let `k` tend to infinity, and define

    Q=product_{p<=k}p,        L=(k-1)Q,
    B(M)=floor((M-floor(M^theta)-1)/L).

Let `E_k` be the set of prime `M` with `B(M)=1`. Let `N_k` count those
`M` for which the one available positive difference `m=1` produces
only primes in

    M-jQ,     0<=j<k.

Then

    |E_k|=(1+o(1)) L/log L,                                   (1)
    N_k/|E_k| <= exp(-(I(A)+o(1)) k/log k),                   (2)
    I(A)=A log A-(A-1)log(A-1)>0.

All limits are for fixed `theta,A`. In particular, among prime
endpoints with `B=1`, a density-one proportion have at least one
composite term in the `m=1` progression. Because `log L=(1+o(1))k`,
all endpoints counted here are below `exp(Ck)` eventually for every
fixed `C>1`. This is a **relative** result: the displayed absolute upper
bound is `exp((1+o(1))k)`, so it cannot rule out a single survivor. It
addresses neither other positive differences nor general `B`.

Since (2) holds for each fixed `A<2`, letting `A` approach 2 after taking
the limit in `k` gives the corollary

    limsup_(k->infinity) (log(N_k/|E_k|) log k)/k <= -2 log 2,

with `log 0=-infinity`. No uniformity of the error term as `A` varies is
needed. This elementary corollary was not separately blind-reviewed.

## Endpoint interval and prime count

Set `y=M^theta`. If `B(M)=1`, then `M>L` and
`M-y-1<2L`. Since `y/M<=L^(theta-1)=o(1)` uniformly for `M>L`, this
implies `M<3L` for all sufficiently large `k`. Conversely, and with
rounding harmless, the definition of the floor gives the inclusions

    [L+(3L)^theta+2, 2L] subset {M:B(M)=1}
      subset [L, 2L+(3L)^theta+2].                          (3)

The number of primes in the two outer boundary strips is at most their
total integer length `O(L^theta+1)=o(L/log L)`. The prime number theorem
gives `pi(2L)-pi(L)=(1+o(1))L/log L`, proving (1). In particular
`E_k` is nonempty for all sufficiently large `k`.

## Counting possible endpoints by CRT

Put

    P_A=product_{k<p<=Ak}p,
    D_A=product_{k<p<=Ak}(1-k/p).

For each prime `p` in this range, the `k` residues `jQ mod p`,
`0<=j<k`, are distinct. If `M` is counted by `N_k`, each `M-jQ` is
prime and exceeds `M^theta`, while `M^theta>Ak` for all sufficiently
large `k` uniformly over `M` in (3). Thus `M` must avoid all `k` of
these residues modulo `p`. CRT gives exactly `P_A D_A` allowed residue
classes modulo `P_A`. Since every `M` counted by `N_k` is at most `3L`,
counting complete periods and one remainder gives

    N_k <= (3L/P_A+1) P_A D_A = (3L+P_A)D_A.                (4)

The prime number theorem yields
`log P_A=(A-1+o(1))k` and `log L=(1+o(1))k`; because `A<2`,
`P_A=o(L)`. Crucially this period count is over the variable endpoint
`M`, in an interval of length `Theta(L)`; it does not assume
`P_A<=sqrt(B)` or count periods in the one-point difference interval.

## The singular prime-density constant

Write `f(u)=log(u/(u-1))`. We claim

    -log D_A = sum_{k<p<=Ak} f(p/k)
             = (I(A)+o(1)) k/log k.                          (5)

For fixed `delta` in `(0,A-1)`, PNT and partial summation give the
contribution of `(1+delta)k<p<=Ak` as

    (k/log k) integral_{1+delta}^A f(u) du + o(k/log k).

To justify the singular endpoint, write `h=p-k`. The terms with
`1<=h<=sqrt(k)` contribute at most `O(sqrt(k) log k)` by comparison
with all integer gaps. For `sqrt(k)<=H<=delta k`, the Brun--Titchmarsh
upper bound gives `O(H/log k)` primes in a dyadic gap shell
`H/2<h<=H`; every weight is `O(log(2k/H))`. Summing the shells bounds
the contribution from `sqrt(k)<h<=delta k` by

    O(delta(1+log(1/delta)) k/log k) + o(k/log k).

Letting first `k` tend to infinity and then `delta` tend to zero
proves (5). Evaluating the integral gives
`I(A)=A log A-(A-1)log(A-1)`. This tends to `2 log 2` as `A` tends to
`2` from below. Equations (1), (4) and (5) imply (2).

## A finite survivor

The conclusion cannot be strengthened to exclude every `k`. For
`k=8`, `theta=4/5`, `Q=210` and `M=2089`, exact integer comparison
gives `floor(M^(4/5))=452` and

    B=floor((2089-452-1)/(7*210))=1.

The terms for `m=1` are
`2089,1879,1669,1459,1249,1039,829,619`, all prime. This finite
example is compatible with (2) and says nothing about eventual
exclusion as `k` grows.
