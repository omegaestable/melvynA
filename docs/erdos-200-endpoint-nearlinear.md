# Candidate endpoint estimate at a near-linear cutoff

**Status.** Unreviewed adaptation by the analytic agent, 23 December
2026, of the differencing, Weil and polynomial-bracket argument in
`docs/erdos-200-rough-extension.md`. The source's blind-audit workflow
status is disputed. High-effort audit `3af7b78d90554d0e` produced no
usable report: GLM returned HTTP 502 and DeepSeek exhausted its 8,192
output tokens without visible text. Its actual monetary cost is unknown.
A separate low-effort audit `24a91ee0468740e6` is disputed: DeepSeek again
returned no visible answer, while Inkling returned a gap verdict citing
insufficient derivation of the crucial moment transfer and coefficient
estimates. The adaptation has no formal verification and remains a
proposed partial result, not a solution. The
audited mathematical packet has SHA-256
`49ac15ba9ec63f5d63ac80080c8f0137ea219d2fec1c633ff536d132f96cf3e5`.

The external complete rational-function sum used in (3) is supplied by
[Cochrane--Pinner, Theorem 1.1](https://www.math.ksu.edu/~cochrane/research/stepmix.pdf):
for a sum of `h` simple reciprocal poles, its bound is at most
`(2h-1)sqrt(p)` away from the poles. Adding the `h` pole values and
expanding the interval Fourier series yields (3). The literature agent
identified this source and the host checked its stated theorem. This
source check does not verify the subsequent differencing and transfer;
the [application and nearby sources](erdos-200-nearlinear-sources.md) are
recorded separately.

## Candidate and consequences

Fix `0<eta<C`, `1/2<theta<1`, and `0<gamma<eta/(2 log 2)`.
Let `k` tend to infinity, `M` be prime, `Q=product_{p<=k}p`,
`y=M^theta`, and

    B=floor((M-floor(y)-1)/((k-1)Q)),
    exp(eta k)<=B<=exp(Ck),
    z=k(log k)^gamma,
    n_j(m)=M-jQm,  0<=j<k,  1<=m<=B.

All terms exceed `y`, which eventually exceeds `z`. Let `U` count
the `m` for which all `n_j(m)` avoid primes at most `z`, and let `T`
count those avoiding primes at most `y`. Put

    Delta=product_{k<p<=z}(1-(k-1)/p).

**Candidate.** Uniformly over the admitted prime endpoints,

    U=(1+o(1)) B Delta,
    -log Delta=(gamma+o(1)) k log log k/log k.             (1)

Consequently `T<=U` gives

    T/B <= exp(-(gamma+o(1)) k log log k/log k).          (2)

This improves the relative scale `exp(-Omega(k/log k))` but remains
`exp(-o(k))`. Equation (1) also predicts exponentially many positive
differences surviving the near-linear cutoff with a prime endpoint;
it does not assert these progressions are composite or prime
throughout. Neither implication excludes one `y`-sifted survivor.

## The endpoint local functions

For `p` in `(k,z]`, the endpoint is larger than `p` and `jQ` is
invertible modulo `p`. The local bad indicator on `m mod p` is

    V_p(m)=1_{m!=0 and m^(-1) in (Q/M){1,...,k-1} mod p},
    beta_p=(k-1)/p,   f_p=V_p-beta_p,

with `V_p(0)=0`. The multiplier `Q/M mod p` dilates an interval;
its additive Fourier coefficient l1 norm is `O(log p)`, uniformly in
the dilation. The standard complete rational-function Weil bound gives

    |E_{u mod p} product_{i=1}^h f_p(u+s_i)|
       <= h (K log p)^h p^(-1/2)                         (3)

for distinct shifts `s_i mod p` and an absolute `K`. Expand the
interval into nonzero additive Fourier modes and sum the reciprocal
phases. Their poles are distinct and their coefficients nonzero; the
convention at poles costs at most `h/p`. Hence (3) is `<=p^(-1/3)`
uniformly for `h<=(log k)^(1-epsilon)` and any fixed `epsilon>0`.

## Moment transfer

Choose fixed `0<sigma<1/10` and `Lambda` such that

    2 gamma < Lambda < (1-3 sigma) eta/log 2.

The key proposed estimate is: there exist fixed `c,epsilon>0` such
that, uniformly in `B`, the endpoint, and every nontrivial squarefree
product `q` of primes in `(k,z]` with
`log q<=Lambda k log log k`,

    |B^(-1) sum_{m<=B} product_{p|q} f_p(m)|
      <= exp(-c k/(log k)^(1-epsilon)).                  (4)

For `q<=B^(1/2)`, completing periods bounds the left side by `q/B`.
Otherwise, because `z=B^o(1)`, select a factor `q_0` with
`B^sigma<=q_0<=B^(2sigma)`, and greedily split the other prime factors
into blocks `q_1,...,q_J<=B^(1-3sigma)`. The strict choice of
`Lambda` gives `2^J<=(log k)^(1-epsilon)` after decreasing epsilon.

The differencing step is the following: if `G` is `q_j`-periodic and
`|F|,|G|<=1`, then with `H=floor(B^(5sigma/2))`,

    |E_B GF|^2 <= O(H^(-1)+Hq_j/B)
       + (2/H) sum_{h=1}^H |E_B F(m)F(m+hq_j)|.         (5)

Average `h q_j` translates, using periodicity and a boundary cost,
then apply Cauchy--Schwarz. Repeatedly apply (5) to remove all blocks
`q_j`, `j>=1`; the remaining correlation for `q_0` has at most `2^J`
subset shifts. If `T_j` denotes the mean absolute correlation after
`j` steps, Jensen gives `T_(j-1)^2<=E+2T_j`, with
`E=O(B^(-sigma/2))`; iterating gives a bounded constant times
`(T_J+E)^(1/2^J)`. Complete modulo `q_0`. Averaging the shift parameters
over residues modulo `q_0` costs a bounded factor, since `H/q_0` is
exponentially large. For any `p|q_0`, a pair of distinct subset shifts
collides with probability `1/p`: their difference is a nonzero linear
form in the shift parameters modulo `p`. On the complement use (3),
and on collisions use one. The CRT product is at most
`product_{p|q_0}(p^(-1/3)+binom(2^J,2)/p)<=q_0^(-1/4)` for large
`k`, up to a bounded factor from comparing shift distributions.
The final `2^J`-th root and differencing boundary errors give (4).
This repeats the source's calculation, but the uniform endpoint
dilation is checked explicitly; it is not a change of variables in the
actual interval.

## Polynomial bracket

Let `W=sum V_p`, `mu=sum beta_p`, and take a fixed small `nu>0` and
`ell=ceil((1+nu)mu)` with `2(1+nu)gamma<Lambda`. In independent
Bernoulli variables of means `beta_p`, write `E_*` for expectation.
Set

    A=sum_{S:|S|<=ell} product_{p in S} (beta_p-V_p)/(1-beta_p),
    Z=A when all V_p=0.

The pointwise bounds are

    (1-W)(A/Z)^2 <= 1_{W=0} <= (A/Z)^2.                    (6)

Independent Bernoulli orthogonality and Chernoff bounds give means of
both sides `(1+o(1))Delta`. Specifically, `E_* A^2=Z`, while
`Z=Delta^(-1) Pr_*(W<=ell)`; also
`E_*[W A^2] <= mu Delta^(-1) Pr_*(W=ell)`. The upper bracket alone
suffices for (2); both are needed for (1).

For the last inequality, set one `V_p=1`: the terms indexed by `S`
and `S union {p}` cancel whenever `|S|<ell`, leaving only terms of
degree `ell` not containing `p`. Their squared norms under `E_*` sum
to at most `Delta^(-1) Pr_*(W=ell)`. Summing with weights `beta_p`
gives the bound, and the Chernoff upper tail is `exp(-Omega_nu(mu))`.

Replacing `f_p^2` by `(1-2 beta_p)f_p+beta_p(1-beta_p)` leaves
squarefree supports. The resulting unnormalized bracket monomials
have product `q<=z^(2ell+1)` and total coefficient l1 norm at most

    exp(O(k (log log k)^2/log k)).                          (7)

Indeed, before squaring the coefficient norm is at most
`Delta^(-1) sum_{j<=ell} binom(|P|,j)`; squaring and multiplying by
`1-W` retain the displayed order. The squarefree reduction does not
increase the coefficient norm because
`|1-2 beta_p|+beta_p(1-beta_p)<=1` for every `0<=beta_p<=1`.

Uniformly, `mu=(gamma+o(1))k log log k/log k` and
`-log Delta=mu+O(k/log k)`. For the latter, primes with
`0<p-k<=sqrt(k)` contribute `O(sqrt(k) log k)` to the logarithmic
remainder by comparison with all integer gaps. On each dyadic shell
`h/2<p-k<=h` with `sqrt(k)<=h<=k`, Brun--Titchmarsh bounds the number
of primes by `O(h/log k)`, and the logarithmic cost per prime by
`O(log(4k/h))`. Summing the shells gives `O(k/log k)`. For `p>2k`,
Taylor expansion and a prime-counting estimate give the same bound for
`sum (k/p)^2`. The support product falls under (4) because
`2(1+nu)gamma<Lambda`. The error from (4) times (7) is `o(Delta)`
even before normalization by `Z^2`; transferring both bracket means
would establish (1).

## Limitation and next check

The complete argument for (4), especially repeated differencing with
all shifted factors and uniform endpoint dilations, needs independent
audit. The polynomial transfer and prime estimates also need checking.
At a polynomial cutoff `k^(1+delta)` the bracket degree is order `k`;
the same blocking creates order `log k` differencing blocks and too
many shifts for (3). A concrete next test is a blind line-by-line
audit of (3)--(7), including floors, `k-1` density and the lower bracket.
