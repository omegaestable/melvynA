# Revised endpoint estimate at a near-linear cutoff

**Status.** Revised candidate by the analytic agent, 23 December 2026,
based on the differencing and polynomial-bracket argument in
`docs/erdos-200-rough-extension.md`. The source's workflow status is
disputed. Audit `24a91ee0468740e6` rated the earlier frozen endpoint
candidate a gap for insufficient detail in the moment estimate and
coefficient bounds; the other reviewer supplied no visible answer.
This revision expands those steps and does not inherit a passing
verdict. The structural agent checked the expanded argument non-blind.
It has not been formally verified. It is a proposed partial result, not
a solution.

The revised mathematical packet was independently reviewed in
`86e9b41c894642e4` with DeepSeek V4.1 Flash and Inkling 2 Small at low
effort. The audit is **disputed**: Inkling reported a gap in the moment
transfer, and DeepSeek's answer was truncated at 24,576 output tokens.
The latter output ceiling was increased from 8,192 after the earlier
report ended without visible text. These are the existing approved
text-capable models; no roster or input modality changed. The actual
monetary cost is unknown. The frozen reviewed packet has SHA-256
`420b5f874fe9db045b74f8f0f6f004de3e767d484b331a3ff165178ea8906ddd`.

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

For the external input use Cochrane--Pinner, [*Using Stepanov's method
for exponential sums involving rational functions*, Theorem 1.1](https://www.math.ksu.edu/~cochrane/research/stepmix.pdf). Their pure
additive case has `g=1`; take `R(u)=sum_i a_i/(u+s_i)` with each
`a_i!=0`. It has `h` simple poles and no polynomial part, so their
parameters are `M=0`, `L=2h`, and the sum away from poles is bounded
by `(2h-1)sqrt(p)`. Simple poles verify the nondegeneracy hypotheses.

For (3), let `c(a)=p^(-1) sum_v (I(v)-beta_p)e_p(-av)` be the
normalized coefficients of the dilated interval. Then `c(0)=0` and
`sum_a |c(a)|<=K_0 log p`: dilation permutes frequencies, while an
undilated interval has `|c(a)|<=min(k/p,1/(2p||a/p||))`. Expanding
the `h` centered factors gives the rational phases above. Their `h`
poles contribute at most `h p^(-1)(K_0 log p)^h` to the normalized
sum. This proves (3) with a larger absolute `K`, uniformly in `Q/M`.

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
into blocks `q_1,...,q_J<=B^(1-3sigma)`. Every block except possibly
the last exceeds `B^(1-3sigma)/z`. Hence uniformly

    J<=1+log(q)/((1-3sigma)log B-log z)
     <=1+(Lambda/((1-3sigma)eta)+o(1))log log k.          (4a)

The strict choice of `Lambda` gives
`2^J<=(log k)^(1-epsilon)` after decreasing epsilon.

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

### Explicit recurrence and collision average

Write `f_d=product_{p|d} f_p`, with the `q_i` pairwise coprime.
For `0<=j<=J` and `h=(h_1,...,h_j)`, set

    s_e=sum_{i<=j} e_i h_i q_i,  e in {0,1}^j,
    F_(j,h)(m)=product_e product_{i in {0,j+1,...,J}} f_(q_i)(m+s_e),
    T_j=E_{1<=h_1,...,h_j<=H} |E_B F_(j,h)|.

At `j=0` the shift tuple is empty and `T_0` is the absolute moment
in (4). At step `j+1`, the factor
`G=product_e f_(q_(j+1))(m+s_e)` is `q_(j+1)`-periodic and has
absolute value at most one. Apply (5) with the other factors as `F`.
Averaging over preceding shifts and Jensen's inequality give

    T_j^2 <= E+2 T_(j+1),  E=O(B^(-sigma/2)).             (8)

To iterate without a hidden `J`-dependent constant, put `S_j=T_j+E`.
For large `B`, `S_j<=2` and `E<=1`; (8) implies
`S_j<= (sqrt(2)+1) S_(j+1)^(1/2)`. Hence

    T_0 <= (sqrt(2)+1)^2 (T_J+E)^(1/2^J).                (9)

For each final shift tuple, the remaining product is periodic modulo
`q_0`; completion of `1<=m<=B` costs at most `2q_0/B`. The
distribution of any `h_i mod q_0` puts mass at most
`q_0^(-1)(1+q_0/H)` on each residue. Therefore the averaged absolute
correlation is at most

    2q_0/B + (1+q_0/H)^J product_{p|q_0}
                   (p^(-1/3) + binom(2^J,2)/p).            (10)

For the product, use independent uniform CRT residues of all `h_i`.
If two subset shifts differ, at least one coefficient is `+/-q_i`,
which is nonzero modulo each `p|q_0`; the corresponding linear
combination is uniform, so that pair collides with probability `1/p`.
The union bound and (3) give each displayed local factor. Since
`2^J<=(log k)^(1-epsilon)`, each factor is at most `p^(-1/4)` for
large `k`. Also `(1+q_0/H)^J<=2`. Thus
`T_J<=2B^(-1+2sigma)+2B^(-sigma/4)`; (9), `log B>=eta k`, and the
bound on `2^J` prove (4) after absorbing the fixed leading constant.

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

For the size in (7), let `N=|P|` with `P={p:k<p<=z}`. The prime
number theorem gives `N=O(k(log k)^(gamma-1))` and
`ell=Theta(k log log k/log k)`, with `ell<N/2` for large `k`. Hence

    log sum_{j<=ell} binom(N,j)
       <= log(ell+1)+ell log(eN/ell)
       = O(k(log log k)^2/log k).

Moreover `log Delta^(-1)=O(mu+k/log k)` as shown below. Squaring the
coefficient norm and multiplying by `1-W` adds only a factor
`O(N+1)`, which has logarithm `O(log k)`. This proves (7), not merely
a bound on one coefficient.

For the density estimate, Mertens gives
`mu=(gamma+o(1))k log log k/log k`. For `p>2k`,
`-log(1-beta_p)-beta_p=O(beta_p^2)`, whose prime sum is `O(k/log k)`
by dyadic prime-counting bounds. For `k<p<=2k` put `h=p-k`; the
contribution is at most `log((k+h)/(h+1))`. The terms `h<=sqrt(k)`
sum to `O(sqrt(k)log k)`. On a dyadic shell `h` of size `H>=sqrt(k)`,
Brun--Titchmarsh bounds the number of primes by `O(H/log k)`, and
each contribution is `O(log(2k/H))`. Summing shells yields
`O(k/log k)`, uniformly; this proves the displayed estimate for
`Delta`.

The support product falls under (4) because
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
