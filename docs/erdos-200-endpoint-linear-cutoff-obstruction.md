# Prime-endpoint rough progressions at a linear cutoff

**Status.** New candidate by the analytic agent, 23 December 2026.
Not blind reviewed, formally verified, or novelty assessed. It is a
countermodel to using a fixed linear roughness cutoff alone; it does
not construct a prime progression or settle Erdős 200. It strengthens
the linear-cutoff construction in `docs/erdos-200-local-obstruction.md`
by requiring a prime endpoint and prescribed composite terms.

Fix `A>1`, `1/2<theta<1`, and an integer `t>=1`, all independent of
`k`. Let

    Q=product_{p<=k}p,  P=product_{k<p<=Ak}p,
    D=QP=product_{p<=Ak}p,  L=(k-1)Q,
    B(M)=floor((M-floor(M^theta)-1)/L).

**Candidate 1.** For every sufficiently large `k`, there is a prime
endpoint `M` and an actual integer `m=P<=B(M)` for which

* all `k` terms `M-jQm`, `0<=j<k`, exceed `M^theta` and have no
  prime factor at most `Ak`;
* the `t` terms at positions `j=1,...,t` are composite;
* the terms are pairwise coprime, and the first term is coprime to
  the common difference `Qm`;
* `P<=B(M)<=3P` and `log M=(A+o(1))k`.

Any fixed set of `t` prescribed nonzero positions in `{1,...,k-1}`
may replace `1,...,t`. In particular, the endpoint is actually prime,
but the progression deliberately contains composites. For every fixed
`C>1`, choosing `1<A<C` puts these examples below `exp(Ck)` eventually.

## Construction

Let `X=LP=(k-1)D`. The prime number theorem gives
`log X=(A+o(1))k` and `log P=(A-1+o(1))k`. For large `k`, choose
distinct primes `r_1,...,r_t` in `(Ak,2Ak]`. Put `R=product r_j`.
CRT gives one residue class modulo `R` satisfying

    M = jD mod r_j,  1<=j<=t.                             (1)

Each residue is nonzero since `r_j>Ak>j` and `r_j` does not divide
`D`. Thus the resulting class is coprime to `R`. Moreover `R=O(k^t)`
and `log X=Theta(k)`. The Siegel--Walfisz theorem, for example
Montgomery--Vaughan, [*Multiplicative Number Theory I*, Corollary 11.21](https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/15.0_pp_358_396_Primes_in_arithmetic_progressions_II.pdf),
gives

    #{prime M in [2X,3X] satisfying (1)}
       =(li(3X)-li(2X))/phi(R)+o(X/(phi(R)log X)) > 0.    (2)

The error is uniform because `R` is bounded by a fixed power of
`log X`. Select such an `M` and set `m=P`. Then `M>Ak`, so `M` is
coprime to `D`; every term is congruent to `M` modulo every prime
`p<=Ak` and avoids those primes. Equation (1) makes `r_j` divide
`M-jD`, which is at least `X` and hence larger than `r_j`, proving the
selected terms composite.

All terms lie in `[X,3X]`, while `(3X)^theta=o(X)`. Thus the actual
endpoint definition gives `B(M)>=P`; also `B(M)<=M/L<=3P`. For
pairwise coprimality, a common prime divisor of `M-iD` and `M-jD`
would divide `(j-i)D`. It cannot divide `D`, and any other prime
divisor of `j-i` is at most `k-1<Ak`, hence divides `D`, a
contradiction. The common difference is coprime to each term, including
the first. Finally `M in [2X,3X]` gives the asserted height.

A finite illustration is `k=3`, `A=2`, `theta=3/4`: `Q=6`, `P=5`,
`D=30`, and `M=149` give the terms `149,119,89`, with
`119=7*17`. Exact integer comparison gives `floor(149^(3/4))=42`, so
`B=(149-42-1)//12=8` and the chosen `m=5` lies in the actual interval.
The three terms are pairwise coprime and avoid primes at most 6. This
example is a finite check, not a proof of the asymptotic assertion.

## The actual positive interval for almost all endpoints

Fix `eta>A-1`, and set `K=floor(exp(eta k))`. Let `E_k` be all prime
endpoints with `1<=B(M)<=K`. The prime number theorem and the endpoint
sandwich imply

    |E_k|=(1+o(1)) K L/log(KL).                            (3)

For completeness, `B<=K` implies `M<3(K+1)L` for large `k`, and the
boundary strips around `[L,(K+1)L]` have total length
`O(((K+1)L)^theta)=o(KL/log(KL))`. Since `K` grows exponentially,
`pi(L)=o(KL/log(KL))`, and (3) follows from the prime number theorem.

If `B(M)<P`, the same endpoint inequality gives `M<3PL` for large
`k`; hence at most `O(PL/log(PL))` of the prime endpoints in `E_k`
are exceptional. Divide by (3): the exceptional proportion is

    O(P/K)=exp(-(eta-(A-1)+o(1))k).                       (4)

For every other endpoint, the actual integer `m=P` lies in
`[1,B(M)]`, and all terms `M-jQP` avoid primes at most `Ak` by the
same congruence argument. Thus, in this range, the full fixed linear
cutoff has an actual survivor for a density-one set of prime endpoints.

The cutoffs needed to detect all composites are much larger than `Ak`.
This observation does not show that any of these rough progressions
consists of primes. Conversely, it shows that an upper bound excluding
all survivors cannot come from this fixed linear cutoff alone, even
with actual positive differences and prime endpoints.

The prime-endpoint construction forces only a fixed number of composite
positions. Forcing `t=t(k)` positions by these distinct small-prime
congruences requires a modulus at least `(Ak)^t`; the cited fixed-power
Siegel--Walfisz input does not cover growing `t`. No conclusion about
all `k-1` non-endpoint terms is claimed.
