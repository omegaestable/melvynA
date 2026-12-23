# A planted progression with low-order uniformity

**Candidate, 23 December 2026.** One non-blind technical check found no substantive error; no blind review or formal verification has been completed. The structural agent
derived this countertest while examining a blockwise approach. It is a
statement about artificial subsets of cyclic groups, not a statement
about primes and not a solution of Erdős 200. No novelty is claimed.

Fix `0<c<C`. For each sufficiently large `k`, let `N` be any prime with

    exp(c k) <= N <= exp(C k),

and work in `G=Z/NZ`. Put

    s=floor((1/2) log_2 k),        alpha=1/k.

There is a set `A subset G` such that

1. `|A|=(1+o(1))N/k`;
2. `A` contains the nondegenerate `k`-term progression
   `{0,1,...,k-1}`; and
3. for `delta=|A|/N`,

       ||1_A-delta||_{U^s} <= exp(-Omega_c(sqrt(k))).         (1)

The norm is the ordinary normalized Gowers norm on `G`. Thus even
very small uniformity at an order growing like half `log_2 k` does not,
by itself, exclude a single `k`-term progression in a set of density
comparable to the primes.

## Random set and the cube-collision estimate

Choose `A_0` by including every element independently with probability
`alpha`, and set `f_0=1_{A_0}-alpha`. In the expansion

    ||f_0||_{U^s}^{2^s}
      = E_{x,h_1,...,h_s} product_{omega in {0,1}^s}
          C^{|omega|} f_0(x+omega.h),

the expectation over the random set is zero when all cube vertices are
distinct: the values of `f_0` there are independent and mean zero.
For two distinct vertices, equality imposes a nontrivial linear
equation in the independent increments. Its probability is `1/N`,
since `N` is prime and a coefficient is `+1` or `-1`. A union bound
over pairs gives

    0 <= E_{A_0} ||f_0||_{U^s}^{2^s} <= 4^s/N.              (2)

The left side is nonnegative because the Gowers norm is nonnegative;
for a colliding cube the absolute value of the integrand is at most
one. Hence some realization satisfies

    ||f_0||_{U^s} <= (4^s/N)^(1/2^s).                       (3)

## Plant and recenter

Let `S={0,1,...,k-1}` and put `A=A_0 union S`. The change
`g=1_A-1_{A_0}` is a nonnegative indicator supported on at most `k`
points. If a cube contributes to its norm, its base and each of its
`s` unit-increment vertices lie in that support. There are at most
`k^(s+1)` choices of the base and increments, so

    ||g||_{U^s} <= (k/N)^((s+1)/2^s).                       (4)

The triangle inequality, (3), and (4) give

    ||1_A-alpha||_{U^s}
       <= (4^s/N)^(1/2^s)+(k/N)^((s+1)/2^s)
       <= exp(-Omega_c(sqrt(k))).                            (5)

Here `2^s` lies between `sqrt(k)/2` and `sqrt(k)`; the lower bound on
`log N` supplies the exponent. Since `|E f|<=||f||_{U^s}`,
`|delta-alpha|` is at most the left side of (5). The norm of a constant
is its absolute value, so recentering at the actual density costs at
most a factor two. This proves (1), and also
`delta=1/k+exp(-Omega_c(sqrt(k)))=(1+o(1))/k`.

## One exact blockwise criterion and its missing input

For any subset `P` of `G`, choose a block length `ell` with
`2<=ell<=k` and put `T=floor(k/ell)`. Define

    E_t = E_{a in G, d in G\{0}} product_{0<=j<t ell} 1_P(a+jd),
    0<=t<=T.

For example, choose `ell=s+1`. If there are constants `C_1>0`,
`beta=(C_1/k)^ell<1`, and `epsilon` such that, for every `0<=t<T`,

    E_(t+1) <= beta E_t+epsilon,
    epsilon <= (1-beta)/(4N(N-1)),                            (6)

then iteration gives

    E_T <= beta^T+1/(4N(N-1)) < 1/(N(N-1))

for all sufficiently large `k`: `ell T>=k/2`, so
`beta^T<=exp(-(k/2)log(k/C_1))`, while `log N=O(k)`. Since the
average is a nonnegative integer count divided by `N(N-1)`, this would
exclude even a single `k`-term progression in `P`.

The required input (6) is an absolute block-extension estimate after
conditioning on all earlier blocks. It is not proved here for the
primes. The planted example shows that an estimate as in (1) alone
cannot imply (6): its set `A` has a `k`-term progression despite that
low-order uniformity. This does not preclude a prime-specific estimate,
a different normalization, or a more direct use of the common
difference.
