# A toy obstruction and a one-term reduction for Erdős 200

The exact question is whether the longest arithmetic progression of primes
in `[1,N]` has length `o(log N)`. This note does not resolve it. The toy
construction below was proposed by the literature agent in this session;
the one-term reduction was supplied by the host. The same two claims and
their proofs were frozen as candidate SHA-256
`c9163c78b631cdd5e84cfae2dff9f9193675293bb521b921999f3c13ab2c35f8`
and passed two blind natural-language reviews in run `643f8c00d1b043fd`.
That audit is not formal or human verification; neither claim carries a
novelty assertion. Two earlier attempts had incomplete review pairs.

## Primitive rough progressions at a linear cutoff

The literature agent observed a separate elementary obstruction to making
the roughness cutoff merely linear. Fix \(1<c<C\), set \(y=ck\) and
\(D=\prod_{p\le y}p\), and consider the \(k\) terms
\[
1+D,\ 1+2D,\ \ldots,\ 1+kD.
\]
Each term is greater than one and coprime to every prime at most \(y\).
Their common difference is \(D\), their first term is coprime to \(D\),
and the terms are pairwise coprime: a common prime divisor of the
\(i\)-th and \(j\)-th terms would divide \(j-i<k<y\), which is impossible.
The prime number theorem gives \(\log D=(c+o(1))k\), so their endpoint is
less than \(e^{Ck}\) for all sufficiently large \(k\). Their primality or
compositeness is not controlled. Thus exclusion of all primitive
\(y\)-rough progressions at height \(e^{Ck}\) is false for this linear
cutoff. This construction does not address the superlinear or growing
cutoffs considered in the sieve notes.

## A fixed set with prime-like counts but long rough progressions

There is a fixed set `A` containing the primes such that

1. for every fixed modulus and residue class, the counting function of `A`
   differs from the corresponding prime counting function by `O((log x)^2)`;
2. for arbitrarily large `k`, `A` contains a `k`-term progression of
   composite numbers all having no prime divisor at most `k`, and with
   endpoint `N_k = exp((1+o(1))k)`.

Consequently `limsup L_A(N)/log N >= 1`. In particular the prime number
theorem, even in every fixed arithmetic progression, plus the local
`k`-roughness of the displayed progressions does not imply the conclusion
of Erdős 200 for an arbitrary set. This is a countermodel to that proposed
method, not a counterexample involving the actual primes. The constructed
progressions have `gcd(first term, difference) >= q_k`, so this example
does not model the coprimality of a nontrivial prime progression.

The same count also bounds the change in every additive exponential sum:
uniformly for real `alpha`,

`|sum_{n<=x, n in A} exp(2 pi i alpha n) - sum_{p<=x} exp(2 pi i alpha p)|
    = O((log x)^2)`.

This follows by the triangle inequality. The analytic agent suggested a
stronger sparse variant: include the constructed progression only when
`k` is a power of two. The eligible lengths are then a geometric sequence,
so the number of added points below `x` is `O(log x)`, and the same
`O(log x)` bound holds uniformly for the exponential-sum and residue-class
discrepancies. Along that subsequence the progression length still has
ratio tending to `1` relative to the logarithm of its endpoint. This
limits arguments that use such sums only at coarser absolute accuracy; it
does not imply that the primes satisfy any particular Fourier estimate.

As a separate finite check, `841, 871, 901, 931, 961` is a five-term
progression of composite numbers, each coprime to `2*3*5`, with difference
`30` and pairwise coprime terms. This single example says nothing about
arbitrarily large lengths; [the exact-arithmetic test](../tests/test_erdos200.py)
checks its divisors and gcds.

**Proof.** Let `P_k` be the product of primes at most `k`. For each
`k >= 2`, choose a prime `q_k` with `k < q_k < 2k`, and add the `k`
integers

`q_k(1 + i P_k)`, for `1 <= i <= k`,

to the set of all primes. These integers form an arithmetic progression,
have two factors greater than one, and are not divisible by any prime at
most `k`: every such prime divides `P_k` but not `q_k`. Their last term is
`N_k = q_k(1+kP_k)`, and the prime number theorem gives
`log N_k = (1+o(1))k`.

To count the added points below `x`, the same theorem gives
`log P_k >= k/2` for all sufficiently large `k`. Thus the smallest added
point for such `k` exceeds `exp(k/2)`. Only `O(log x)` indices `k` can
contribute, and each contributes at most `k` integers, so the total is
`O((log x)^2)`. The same bound holds after restricting to any residue
class. Since `N_k -> infinity`, the displayed progression implies the
stated limsup. Existence of `q_k` follows from Bertrand's postulate. ∎

## Removing both small-start and primorial boundary exceptions

For each fixed `C > 1`, suppose there is a fixed `B > 0` such that, for
all sufficiently large `r`, no `r`-term progression

`b, b+e, ..., b+(r-1)e`

has all four properties: its endpoint is at most `exp(Cr)`; its first term
exceeds `r^B`; its positive difference is divisible by `P_r`; and all its
terms have no prime factor at most `r^B`. This sufficient hypothesis
would imply Erdős 200. It is not asserted here to be necessary or proved.

**Proof.** Suppose instead that Erdős 200 fails. Then, for some fixed
`C_0 > 0`, there are arbitrarily large `k` and `k`-term progressions of
primes of endpoint at most `exp(C_0 k)`. For every prime `p < k`, `p`
divides the difference: if the first prime `a` were less than `k`, its
index-`a` term or its second term would be composite according as `a`
does not divide the difference or does; thus `a >= k`. If `p` did not
divide the difference, one of the first `p` terms would be a multiple of
`p` larger than `p`, a contradiction.

Consequently `P_{k-1}` divides the difference, and the prime number
theorem shows that this difference is at least `exp((1+o(1))k)`. Discard
the first term, set `r=k-1`, and choose any fixed `C > max(1,C_0)`.
For the corresponding fixed `B`, every remaining prime exceeds `r^B`
for all sufficiently large `k`, while the endpoint is at most `exp(Cr)`.
The new difference is divisible by `P_r`, and no remaining term has a
prime factor at most `r^B`. This contradicts the assumed exclusion. ∎

The hypothesis is a global exclusion of even one rough progression at a
polynomial cutoff. A small full-period CRT density does not by itself
prove that exclusion in the much shorter interval under consideration.
