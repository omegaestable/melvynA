# Rough composite progressions from a simultaneous-roots lemma

## Status and exact source

The literature agent developed this natural-language specialization of `eventually_simultaneous_roots` in OpenAI's [LongGapsBetweenPrimes.lean](https://github.com/openai/LongGapsBetweenPrimes/blob/03a1190d0bc5502d9f54eeb60ad3e45e22b0df0b/LongGapsBetweenPrimes.lean#L3245), pinned to commit `03a1190d0bc5502d9f54eeb60ad3e45e22b0df0b`. The source predates Radomskii's 2026 anti-sieve preprint. The following is conditional on the cited declaration and on the derivation below. We have not run a local Lean build, examined its axiom dependencies, or formalized this specialization. The clarified dyadic version, candidate SHA-256 `6b44be044b3fb2334415e0b256b8169fe8977e46f6dbe827cbd909c4b24f2bf3`, passed two fresh blind reviews in `644decb3b1e8451a`; those reviews assumed the stated root lemma and did not verify its source. Earlier audit `d2f1e3991c0244c9` remains **disputed**: one referee's prose accepted the argument but was parsed as uncertain, and the other treated the inserted integers as inserted prime factors. The constructed set adjoins the composite integers themselves, not their prime factors; the suggested bound `omega(n_i)=O(1)` also does not follow from that referee's displayed inequality. An independently reported replay of a related development is discussed at the end; it does not replace our missing local checks.

## Statement and definitions

For real `u`, the source defines

    Z = sieveZ u = floor_nonneg(u^6),
    Y = sieveY u = floor_nonneg(exp(u / (log u)^5)),
    P = sieveP u = product of all primes p with Z < p <= Y,
    T = sieveT u = floor_nonneg(exp u),
    delta = sieveDelta = 1/(64 weightConstant) > 0.

Here `floor_nonneg` is Lean's natural floor; our parameters eventually are positive, so it is the ordinary floor. `PrimeIndex P` is the subtype of natural prime factors of `P`, and `residueVector P n p` is `n mod p` as an element of `Fin p`. For completeness, the source's fixed constants are

    b = normalizerLower = 1/(100 exp 6),
    A(b) = absoluteMomentBound b = exp 2 + 2 exp 6 exp(6 exp 2)/b,
    coefficientControl b = A(b)/b,
    weightConstant = 1 + A(b) + A(b)/b.

The cited declaration says: for all sufficiently large real `u`, for every natural `j` with `j+1 <= delta u`, and for every family of injections `root_p : Fin (j+1) -> Fin p`, one for each `p` in `PrimeIndex P`, there exists `n < T` such that, for every `i` in `Fin (j+1)`, some `p` in `PrimeIndex P` satisfies `n mod p = root_p(i)`. In particular, the auxiliary prime may depend on `i`. There is no size restriction on a hypothetical collection of integers represented by the roots, only injection of each root map.

## Specialization at an independent scale

Fix any `alpha > 0` and put `u = alpha x`. For all sufficiently large real `x`, let `Q = product_{p <= x} p` and let `m` be an integer with `1 <= m <= min(x, delta alpha x)`. Every auxiliary prime satisfies `p > floor(u^6)`, hence `p > x` and `p > m` eventually, as alpha is fixed. Consequently `p` does not divide `Q`.

For `0 <= i < m`, define the root in `Fin p` by the least nonnegative representative of

    root_p(i) = -Q^{-1} - 1 - i  (mod p).

Because `m < p`, each map `i -> root_p(i)` is injective. Apply the source lemma with `j = m-1` to obtain `0 <= n < floor(exp u)`. Set `t=n+1`, so `1 <= t <= floor(exp u)`. For every `i`, the conclusion gives an auxiliary prime dividing

    N_i = 1 + Q(t+i).

These are distinct positive terms in an arithmetic progression of difference `Q`. For every prime `q <= x`, `N_i = 1 (mod q)`, so its least prime factor is greater than `x` and `gcd(N_0,Q)=1`. Any common prime factor of `N_i` and `N_j`, for `i<j`, divides `Q(j-i)` and is coprime to `Q`; but every prime factor of `j-i < m <= x` divides `Q`. Therefore the terms are pairwise coprime.

By the prime number theorem, `log Q = (1+o(1))x`. Every auxiliary prime is at most `exp(u/(log u)^5) = exp(o(x))`, whereas `N_i >= Q+1 = exp((1+o(1))x)`. Thus each supplied divisor is proper for large `x`, and each `N_i` is composite. Moreover

    N_{m-1} <= 1 + Q(floor(exp(alpha x)) + m - 1)
              = exp((1+alpha+o(1))x).

For every fixed `epsilon` in `(0,1)`, choose alpha so that `1/(1+alpha) > 1-epsilon`. For all sufficiently large `x`, every `N_i` then has least prime factor greater than `(1-epsilon) log N_i`. This uses fixed alpha; no uniformity as alpha tends to zero is asserted.

## A sparse prime-counting countermodel

Fix such alpha and any constant `B > max(1, 1/(delta alpha))`. For each large integer `m`, take `x=Bm` in the preceding construction and select the least valid `n`. Then each constructed progression has length `m`, pairwise coprime terms, a primitive first term and difference, and maximum at most

    exp(((1+alpha)B + o(1))m).

Let `M` be the union of the actual primes and all these progressions. Every added term in the length-`m` progression is at least `Q+1 = exp((B+o(1))m)`. Hence for any `X` only `O(log X)` values of `m` contribute terms at most `X`, giving at most `O((log X)^2)` added elements. This same absolute error applies to counts in every residue class, uniformly in the modulus. In particular, the prime number theorem in each fixed reduced residue class transfers to `M`.

Writing `L_M(X)` for the longest arithmetic progression in `M intersect [1,X]`, the constructed endpoints give

    limsup_{X -> infinity} L_M(X)/log X >= 1/((1+alpha)B) > 0.

Every sufficiently large element of `M` also has least prime factor greater than `(1-epsilon) log n`: this holds for the added composites by the construction and for the actual primes trivially. This is a countermodel to an approach using only those listed distributional and roughness properties; it is not a counterexample to Erdős 200, since the inserted elements are composite.

## Independent report and limits

[Patrick White's first-person report](https://www.erdosproblemaday.com/day/1139-eberwein-lean-proof-rebuilt) says he rebuilt Logan Eberwein's related development, based on the pinned OpenAI source, and ran `leanchecker --fresh` on its closure. His [bundle README](https://raw.githubusercontent.com/pw/erdosproblemaday-verification/main/1139/eberwein-lean-replay/README.md) reports an additions-only upstream diff; the published [build log](https://raw.githubusercontent.com/pw/erdosproblemaday-verification/main/1139/eberwein-lean-replay/logs/build.log) records that the OpenAI-derived file built, and the [checker log](https://raw.githubusercontent.com/pw/erdosproblemaday-verification/main/1139/eberwein-lean-replay/logs/leanchecker.log) records a zero exit code. This is external machine-check evidence, not our local build or axiom audit of the specific declaration above, not independent human expert review of the mathematics, and not a verification of the natural-language specialization in this note. No inference about Erdős 200 itself follows from the reported replay.
