# A pointwise near-k prime CRT bound

**Status.** Candidate partial result, 23 December 2026. The host
proposed the many-prime estimate, and the analytic agent checked its
source and proof non-blind. The frozen packet received two independent blind passes from DeepSeek
V4.1 Flash and Inkling 2 Small in run `6c8246d7079d4d14`, with a
24,576-token output ceiling per reviewer. DeepSeek reconstructed the
key steps. Inkling raised the possibility that a term divisible by p
could equal p without explicitly closing it; the floor in B gives
every term at least floor(M^theta)+1>p. Inkling also proposed a
numerical sequence outside the displayed unsaturated range. These
review qualifications do not change the derivation below, but a model
verdict is not a proof certificate. Actual review cost is unknown.

Earlier run `1674523c4ce7410e` returned one pass and one incomplete
review. Run `22199f6d7b644ece` returned two passes, but its GLM
report incorrectly says log(k+h) is asymptotic to alpha log k and
misapplies an inequality in the partial-period bound. The host treats
that earlier audit as disputed. All three used the same attribution-free
mathematical packet, SHA-256
`25d1c22109d19eed0c63a0a6fb94e130b2db3d5efad451f8d3e2fc627ffff917`.
No formal verification has been performed; this does not solve Erdős 200.

Fix `1/2<theta<1` and let `M` be a prime endpoint with

    Q=product_{p<=k}p,
    B=floor((M-floor(M^theta)-1)/((k-1)Q)) >= 1.

Let `T` be the number of `1<=m<=B` for which all `k` terms
`M-jQm`, `0<=j<k`, are prime. Put `alpha=0.525`,
`h=ceil(k^alpha)`, `z=k+h`, and

    t=min(floor(log B/log z), floor(0.01 k^alpha/log k)).

**Candidate.** For all sufficiently large `k`, uniformly in the
endpoint,

    T <= 2B ((h+1)/k)^t.                                  (1)

In particular, when `log B<=0.01 k^alpha` and
`log B/log k -> infinity`,

    T <= B^(alpha+o(1)).                                   (2)

The `o(1)` is uniform over that range. The bound is partial: it does
not exclude an individual progression.

## Proof

The final displayed estimate on page 562 of Baker--Harman--Pintz,
[*The difference between consecutive primes, II*](https://www.cs.umd.edu/~gasarch/BLOGPAPERS/BakerHarmanPintz.pdf),
states that for sufficiently large `x`,

    pi(x+x^0.525)-pi(x) >= 0.09 x^0.525/log x.             (3)

Thus at least `t` distinct primes are available in `(k,z]`. If
`t=0`, (1) is the trivial `T<=B<=2B`. Otherwise select any `t` such
primes and let `P` be their product. The definition of `t` gives
`P<=z^t<=B`.

For large `k`, `B>=1` implies `M>=(k-1)Q`, so `M^theta>z` and
`M>z`. For a selected prime `p`, the `k-1` bad classes are
`m=M(jQ)^(-1) mod p`, `1<=j<k`; they are distinct and nonzero.
There are exactly `p-k+1<=h+1` good residue classes. CRT gives at
most `(h+1)^t` good classes modulo `P`. Counting complete periods and
one remainder, and using `P<=B`, gives

    T <= (B/P+1)(h+1)^t
      <= 2B ((h+1)/k)^t,

which is (1). In the unsaturated range
`log B<=0.01 k^alpha`, the first entry in the minimum defines `t`
for large `k`; if `log B/log k->infinity`, the floor error is
`o(log B/log k)`. Since `log z=(1+o(1))log k` and
`log(h+1)=(alpha+o(1))log k`, taking logarithms proves (2).

## Exact limitation

The proof uses only a product of local conditions with `P<=B`.
The actual positive difference `m=P` is itself good at every selected
prime, since all terms are congruent to the prime endpoint `M` modulo
those primes. Hence this finite local sieve always has at least one
survivor, and no sharper period count for the same selected primes can
give absolute exclusion. Other primes or prime-specific information
are necessary.


## Complementary single-prime divisor certificate

This separate observation was checked non-blind and was not part of
the frozen blind-review packet. Let p be the least prime above k,
g=p-k, and let t0 be the least positive residue of -M Q^{-1} mod p.
If B<p, a positive m is locally good at p exactly when there is a
unique v in {1,...,g} with m v congruent to t0 mod p. Thus, if gB<p,
the congruence is an equality and

    T <= #{m divides t0: m<=B and t0/m<=g} <= tau(t0).

In particular T=0 if t0>gB. Baker--Harman--Pintz gives
g=O(k^0.525); therefore for each fixed epsilon>0 the condition
gB<p holds when B<=k^(0.475-epsilon), and in that range the standard
divisor bound gives T<=k^(o(1)) uniformly. This certificate is not
universal: the locally allowed case t0=1 can occur. For example,
k=6, Q=30, M=257, theta=4/5 and B=1 give the six prime terms
257, 227, 197, 167, 137, 107. This finite example does not disprove
an eventual asymptotic assertion.

## Finite CRT check

For k=10, theta=3/5, Q=210 and prime endpoint M=400009, the exact
cutoff is 2297 and B=210. At p=11 and 13, the product modulus is 143
and CRT gives 8 allowed classes. Direct enumeration finds 12 locally
allowed differences in [1,210], including m=143, and no all-prime
progression. The reproducible check is in
[the local test file](../tests/test_erdos200.py). This is a finite
check of the CRT count, not a test of the asymptotic prime-count input.
