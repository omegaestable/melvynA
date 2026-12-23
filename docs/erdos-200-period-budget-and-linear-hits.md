# A sharp linear-prime period budget and hit count

**Candidate, 23 December 2026.** The host proposed the period-budget
optimization; the structural agent checked the sharp constant and
observed the exact finite optimizer and the hit bound. This is an
method diagnostic, not a proof of Erdős 200 or a claim of novelty.
Blind audit `c1a345e15cb74c6b` is disputed: one pass and one uncertain
verdict, although both reports reconstructed the proof without finding
a mathematical error. The frozen mathematical packet has SHA-256
`f394dcf7157586c8c4da0586736079d6118899a4a223a731e92793a6c797b552`.
Actual monetary cost is unknown; no formal verification was performed.

Fix `C>0`. For a finite set `S` of primes greater than `k`, write

    cost(S)=sum_{p in S} log p,
    value(S)=sum_{p in S} -log(1-k/p),
    F_k(C)=max_{S: cost(S)<=Ck} value(S).

The maximum exists: every selected prime is at most `exp(Ck)`. Put

    I(a)=a log a-(a-1)log(a-1),     a>1.

Then

    F_k(C)=(I(1+C)+o(1)) k/log k.                            (1)

Equivalently, for every fixed `epsilon>0` and all sufficiently large
`k`, every feasible `S` satisfies

    product_{p in S}(1-k/p)
       >= exp(-(I(1+C)+epsilon) k/log k),                     (2)

and some feasible `S` has its product at most
`exp(-(I(1+C)-epsilon) k/log k)`. Thus (2) is asymptotically sharp on
this scale. The same constant holds if each local density is changed
to `1-(k-1)/p`.

## Proof and exact optimizer

List primes above `k` in increasing order. Let `S_n` be the first `n`
of them. The cost `log p` increases with `p`, whereas the positive
value `log(p/(p-k))` decreases. If a feasible set has `n` elements,
`S_n` has no greater cost and no smaller value. Hence an initial segment
is an optimizer; indeed one can take the longest feasible initial
segment.

For every fixed `a>1`,

    sum_{k<p<=ak} -log(1-k/p)
      =(I(a)+o(1))k/log k.                                   (3)

To justify the singular endpoint `p=k`, first restrict to
`p>=(1+delta)k` for fixed `delta>0` and use the prime number theorem
with partial summation. This gives the integral of
`log(u/(u-1))` over `[1+delta,a]`. For gaps `p-k<=sqrt(k)`, comparison
with all integer gaps costs at most `O(sqrt(k)log k)`. For dyadic gap
shells `H/2<p-k<=H`, `sqrt(k)<=H<=delta k`, the Brun--Titchmarsh
inequality bounds the number of primes by `O(H/log k)`, while each
weight is `O(log(2k/H))`. Their total is at most
`O(delta(1+log(1/delta))k/log k)+o(k/log k)`. Letting `k` tend to
infinity and then `delta` tend to zero proves (3), since

    integral_1^a log(u/(u-1))du=I(a).

If `S` is feasible, `|S|<=Ck/log k`. For any fixed `delta>0`, the
prime number theorem gives more than `Ck/log k` primes in
`(k,(1+C+delta)k]` for all large `k`. The optimizer is therefore
contained in that interval, so (3) bounds `F_k(C)` above by
`(I(1+C+delta)+o(1))k/log k`. Conversely, when `0<delta<C`, all primes
through `(1+C-delta)k` have combined cost
`(C-delta+o(1))k<=Ck`; (3) supplies the corresponding lower bound.
Letting `delta` decrease to zero proves (1) and the two inequalities.

For local density `1-(k-1)/p`, the difference between a single value
and the one above is `log(1+1/(p-k))`. A feasible set has
`O_C(k/log k)` distinct positive gaps `p-k`; its total correction is
at most the sum over the first that many positive integer gaps, hence
`O_C(log k)=o(k/log k)`. This proves the stated variant uniformly over
all feasible sets.

## One linear-band prime cannot hit two positions

Fix `A>1` and `0<theta<1`. Let `M` be a prime and use the actual
endpoint progression

    Q=product_{p<=k}p,
    B=floor((M-floor(M^theta)-1)/((k-1)Q)),
    n_j=M-jQm,       0<=j<k,       1<=m<=B.

For sufficiently large `k`, `B>=1` implies `M>Ak`. Every prime
`p` in `(k,Ak]` divides at most one `n_j`. If it divided two, it
would divide `(j-i)Qm`; since `p>k>|j-i|` and `p` does not divide
`Q`, it would divide `m` and hence `M`, impossible for `p<M` and prime
`M`. Primes at most `k` divide `Q` and none divides a term.

Consequently at most

    pi(Ak)-pi(k)=(A-1+o(1))k/log k

positions have any prime divisor at most `Ak`. Every other position is
`Ak`-rough. This holds for every admissible endpoint and difference,
not merely on average. It does not imply that all positions are rough
or that any of the rough terms is prime.

## Scope

The budget theorem concerns a product of local densities for sets
whose combined prime modulus is at most `exp(Ck)`. It does not control
incomplete-interval errors, signed cancellation, other sieve weights,
or larger products of moduli. The hit bound likewise concerns a fixed
linear prime band. Neither statement excludes a prime progression or
resolves the original conjecture.
