# Local Kloosterman cancellation does not control the CRT sum

**Status.** New partial calculation and countertest by the analytic
agent, 23 December 2026. The structural agent checked the derivation non-blind; it has not been
blind reviewed or formally verified. It disproves a proposed uniform bound for a selected finite
prime sieve, not Erdős 200 or an estimate using all sieve primes.

Fix `1/2<theta<1`, an integer `s>=1`, and put
`Q=product_{p<=k}p`, `L=(k-1)Q`. For all sufficiently large `k`,
there are `s` distinct primes

    k+sqrt(k)(log k)^2 < p_i <= k+k^0.525.                  (1)

The final quantitative estimate on page 562 of
[Baker--Harman--Pintz](https://www.cs.umd.edu/~gasarch/BLOGPAPERS/BakerHarmanPintz.pdf)
gives at least `0.09 k^0.525/log k` primes in the larger interval;
the removed part has at most `sqrt(k)(log k)^2` integers, which is
smaller than that count for sufficiently large `k`. Let

    P=product_i p_i,   g_p=p-k,   R=product_{p|P}(g_p+1).

Select a prime `ell in (2k,3k]` and impose

    M=-Q mod P,   M=Q mod ell.                             (2)

The resulting class modulo `P ell=O(k^(s+1))` is reduced. By
Siegel--Walfisz it contains prime endpoints `M` in
`[L+(2L)^theta+2, 2L]`, since `log L~k`; see, e.g.,
[Montgomery--Vaughan, Corollary 11.21](https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/15.0_pp_358_396_Primes_in_arithmetic_progressions_II.pdf).
For such an endpoint the actual interval has `B=1` and all terms
`M-jQ` exceed `M^theta`. Equation (2) makes every term avoid every
selected `p_i`, but forces the proper divisor `ell` of `M-Q`. Thus
the actual positive difference `m=1` is a selected-prime survivor
although its progression is not a prime progression.

## Local cancellation and an exact global sum

For each `p|P`, the local allowed residues for `m mod p` are

    G_p={0} union {-M/(vQ) mod p: 1<=v<=g_p}.

Define the unnormalized Fourier coefficient

    C_p(a)=sum_{x in G_p} e_p(-a x)
          =1+sum_{v=1}^{g_p} e_p(a M/(vQ)).

The interval-completion form of the Kloosterman bound gives, uniformly
in `M` and every `a!=0 mod p`,

    |C_p(a)| <= C sqrt(p) log p = o(g_p+1).                 (3)

For completeness, expand the interval `1<=v<=g_p` into additive
Fourier modes; their coefficient l1 norm is `O(log p)`. Each complete
sum has phase `aM/(Qv)+bv`, with `aM/Q!=0 mod p`, and is
`O(sqrt(p))` uniformly, including the case `b=0`. One primary source
for this rational-function bound is Cochrane--Pinner,
[*Using Stepanov's method*, Theorem 1.1](https://www.math.ksu.edu/~cochrane/research/stepmix.pdf).
The final `o(g_p+1)` follows from the lower end of (1). The selection
in (1) is asymptotic, not a practical computation: even comparing the
guaranteed prime count with the discarded interval requires
`0.09 k^0.025>(log k)^3`, apart from the source's unspecified
threshold. For each particular selected finite set and endpoint,
however, (4) below is exact without this asymptotic dominance.

For a global frequency `a mod P`, write
`a_p=a (P/p)^(-1) mod p`. CRT Fourier inversion at the *actual
positive difference* `m=1` gives

    sum_{a=1}^{P-1} e(a/P) product_{p|P} C_p(a_p)
       = P-R = (1-o(1))P.                                 (4)

The zero-frequency term is `R`, and `1` is locally good at every
selected prime by (2). Thus a uniform signed bound `o(P)` for this
global nonzero-frequency sum is false even though every nonzero local
coefficient is `o(g_p+1)`. This is an actual prime-endpoint,
positive-difference counterexample, not a random-CRT model. It leaves
the cancellation from all unselected primes completely open.

## What the standard global errors actually give

For any `1<=B<P`, let `F(m)=product_{p|P}1_{G_p}(m)`,
`Delta=R/P`, and `K_B(t)=sum_{m=1}^B e(mt)`. Then

    sum_{m<=B}F(m) = B Delta + E,
    E=P^(-1) sum_{a=1}^{P-1} K_B(a/P) product_{p|P} C_p(a_p).

The zero-frequency term is the complete-period main term. Set

    w_p=min(1, C sqrt(p)log p/(g_p+1)).

Using the largest nonzero Fourier coefficient and
`sum_{a mod P}|K_B(a/P)|=O(P(1+log B))` gives only

    |E| <= C' R(1+log B) max_{p|P} w_p.                   (5)

The displayed majorant cannot be made smaller than one for large `k`:
`R max w_p >= max_p min(g_p+1,C sqrt(p)log p)>=2`. The constants
in the majorants can be taken at least one. This says the method of
that absolute estimate cannot prove exclusion; it is not a lower bound
on the actual error for arbitrary endpoints.

The global Parseval/Cauchy estimate is also too large. Parseval gives
`sum_{a!=0}|Fhat(a)|^2=Delta-Delta^2`, while orthogonality gives
`sum_{a mod P}|K_B(a/P)|^2=PB` for `B<P`. Therefore

    |E| <= sqrt(PB(Delta-Delta^2))
        = sqrt(BR(1-Delta)).                                (6)

The right side is at least one for these primes and large `k`. Again,
it is only an upper bound, not a claim that every actual error is
large. In the explicitly constructed `B=1` examples, however, (4)
gives the exact positive error `E=1-Delta`.

Any attempt to exploit signed cancellation must account for that
coherent contribution and for primes beyond the selected finite set.
This fixed-`s` counterexample does not disprove a special estimate
that includes enough additional primes to force compositeness.


## Finite consistency check

Take k=10, Q=210, theta=3/5, M=3079, selected primes 11 and 13,
and ell=19. Exact arithmetic gives B=1 and 8 allowed residue classes
modulo P=143, including m=1. The endpoint is prime, while
M-Q=2869=19*151 is composite. The additive-character orthogonality
identity gives the nonzero-frequency sum P-R=135 exactly. The
[local test](../tests/test_erdos200.py) checks these arithmetic
statements; this small example does not test the asymptotic local
Kloosterman cancellation.
