# Quantitative prime-progression literature checkpoint

The target is the little-o bound for the longest arithmetic progression of primes up to `N`. The literature agent prepared this source-and-application check on 23 December 2026; it is not a claim that the search is exhaustive. The host checked the cited Elsholtz, Yamada and Johnston–Yang statements against the linked originals. The applications are not independently blind-reviewed. No inspected theorem below proves the target or a leading constant less than one.

## Original source

P. Erdős and R. L. Graham, *Old and new problems and results in combinatorial number theory*, L'Enseignement Mathématique 25 (1979), p. 340, https://www.renyi.hu/~p_erdos/1979-07.pdf, poses the question and records the `(1+o(1)) log N` upper bound. It also discusses the distinct question of progressions containing a positive proportion of primes. The 1980 monograph repeats this material: https://mathweb.ucsd.edu/~ronspubs/80_11_number_theory.pdf.

## Uniform estimates for logarithmically many shifts

Christian Elsholtz, *Upper bounds for prime k-tuples of size log N and oscillations*, Archiv der Mathematik 82 (2004), 33–39, Theorem 1 and Remark 2, https://www.math.tugraz.at/~elsholtz/WWW/papers/papers07ktuplelogN.pdf.

For fixed `c>0`, the theorem considers any set `A` contained in `[1,N]` with at least `c log N` distinct elements and counts positive `n<=N` such that every `n+a`, `a in A`, is prime. It gives

    E_A(N) <= 2 N exp(-(1/4+o(1)) log N log_3 N / log_2 N),

where the `o(1)` may depend on `c`; `log_j` is the `j`-fold logarithm. The theorem is uniform in the offset set under these hypotheses, including offset sets that vary with `N`. It therefore applies to an arithmetic-progression offset set of length `ceil(c log N)` and step `d`, provided its endpoints are within the stated range. The resulting upper bound is `N^(1-o(1))`, which goes to infinity. It does not exclude a single progression; summing over possible steps cannot improve that conclusion by itself.

Remark 2 discusses prime progressions directly and states the same classical upper bound. Its unqualified sentence that every prime `p<=k` divides the common difference omits the exceptional possibility that a term equals `p`: for example, `(3,5,7)` has `k=3,d=2`. The needed asymptotic statement follows after handling exceptional small prime terms as in [the local-obstruction note](erdos-200-local-obstruction.md); this issue does not itself refute the stated asymptotic bound.

The literature agent also checked the sieve range in the proof on pages 36–37. Its argument appears to give the same upper bound for starts whose shifted terms avoid all primes up to `Y=N^(1/(2m))`, with `m=floor(log N/(4 log_2 N+2 log_3 N))`; here `Y=(1+o(1))(log N)^2 log_2 N`. This rough-number adaptation is a reading of the proof, not the theorem's literal statement, and has not been independently reviewed. Even if valid, the bound is `N^(1-o(1))` and cannot exclude one start. The literal cutoff `k^2` is below this `Y` by a logarithmic factor when `log N` is proportional to `k`.

The same paper explicitly warns that the common fixed-`k` tuple sieve, whose error has `O_k` dependence, cannot simply be applied with `k` comparable to `log N`. Its Theorem 2 deals with a special powers-of-two pattern under an extended Riemann hypothesis; it does not concern general prime arithmetic progressions.

## Short-interval Brun–Titchmarsh calculation

Tomohiro Yamada, *Explicit improvements of the Brun-Titchmarsh theorem for arbitrary intervals*, arXiv:2312.16090v1, Theorem 2, https://arxiv.org/html/2312.16090, states that for positive `x,y`, coprime integers `d,a`, and `y>d`,

    pi(x+y; d,a) - pi(x; d,a)
      < 2y / (phi(d)(log(y/d)+0.8601)).

Apply this with `x=a-1` and `y=(k-1)d+1` to a length-`k` all-prime progression. For any such nontrivial progression, `gcd(a,d)=1`. In the critical fixed-height regime `N<=exp(C k)` and for sufficiently large `k`, the small-prime divisibility argument yields `product_{p<k}p | d`. Mertens' theorem gives the lower contribution `(e^gamma+o(1))log k` to `d/phi(d)`. The extra primes `p>=k` dividing `d` contribute `O_C(1/log k)` to its logarithm, because `log d<=Ck`. Therefore, uniformly in those differences,

    d/phi(d) = (e^gamma+o(1))log k.

Substitution yields an upper bound `(2e^gamma+o(1))k` on the prime count, which is larger than `k`. It is therefore non-discriminating for an all-prime progression. The earlier Montgomery–Vaughan short-interval form gives the same leading constant; Yamada's additive `0.8601` improves lower-order terms only in this comparison.

Yamada's Theorem 1 has a modulus-dependent main term, but its explicit error cannot be dropped. For the primorial modulus `d=product_{p<k}p`, its coefficient `c_d` is a product of factors `1+(p-2)/(p^(3/2)-p-sqrt(p)+2)`, so `log c_d=(2+o(1))sqrt(k)/log k`. In the length-`k` application the `c_d` contribution to its denominator error exceeds every fixed power of `k` after division by the stipulated fourth-root scale. Thus this explicit form is vacuous there. This checks one tempting route; it does not rule out a different theorem with a sharper uniform error.

## Quantified classical upper bound

Johnston and Yang, *Some explicit estimates for the error term in the prime number theorem*, Theorem 1.4, https://arxiv.org/html/2204.01980, gives for `x>=23` an explicit bound of the shape

    |theta(x)-x| <= 0.027 x (log x)^1.801
                    exp(-0.1853 (log x)^(3/5)/(log log x)^(1/5)).

Combine this with `product_{p<k}p | d` and `(k-1)d<N`. Absorbing the logarithmic prefactor into a smaller positive exponential constant and inverting the estimate gives, for some constant `c>0`,

    L(N) <= log N + O(log N exp(-c (log log N)^(3/5)
                                           /(log log log N)^(1/5))).

For the inversion, if `k <= (log N)/2` the asserted upper bound is immediate. Otherwise `k` and `log N` are comparable; applying the theta estimate at `k-1` allows the error to be rewritten using `log N`. This quantifies the `o(1)` in the classical upper bound without improving its leading coefficient.

## Known existence direction

Green and Tao, *The primes contain arbitrarily long arithmetic progressions*, Annals of Mathematics 167 (2008), https://annals.math.princeton.edu/wp-content/uploads/annals-v167-n2-p03.pdf, prove a progression exists for every fixed length. Their theorem's quantifiers do not supply a growing-`k` upper bound. Recent fixed-length density improvements similarly do not by themselves resolve the target: Teräväinen and Wang, https://arxiv.org/abs/2603.09281, state constants depending on fixed `k`.


## Growing collections of line correlations

De la Bret?che and Tenenbaum, [*Propri?t?s statistiques des valeurs de formes binaires*](https://tenenb.perso.math.cnrs.fr/PPP/NTFormesBinaires.pdf), Theorem 1.1, give bounds for nonnegative divisor-type correlations of binary forms, with constants depending on the total degree and restrictions involving the coefficient norm and rectangle dimensions. For the product of `t` different progression lines, that degree is `t` and the coefficient norm is at least `Q^(t-1)`. Their stated fixed-degree result therefore does not supply the uniform signed cancellation needed when the number of distinct line indices grows with `k`.

For distinct indices `T`, the binary form `prod_{i in T}(a+iQm)` has discriminant `+/- Q^(t(t-1)) prod_{i<j}(j-i)^2`; all its prime factors are at most `k`. This makes the high-prime geometry unusually simple, but does not eliminate the growing-degree constants or prove the signed boundary estimate. A similar fixed-degree limitation applies to Henriot's [corrected uniform divisor estimate](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/B0BD208D979495FE06B8192209E710EA/S0305004114000280a.pdf/nairtenenbaum_uniform_with_respect_to_the_discriminanterratum.pdf), whose hypotheses and local factors must be read with its erratum.

## Inverse-residue Fourier sums at a fixed endpoint

The nonzero local Fourier coefficients in [the fixed-endpoint reduction](erdos-200-prime-endpoint.md) involve sums of the form `sum_{j<k} exp(2 pi i a j^(-1)/p)`. Bourgain and Garaev, [Theorem 16](https://arxiv.org/html/1211.4184#S2.Thm16), give a logarithmic saving over the trivial bound uniformly when `p` lies in any fixed polynomial range in `k`; that local estimate by itself does not control products of coefficients or the incomplete interval sum.

Conversely, Garaev and Shparlinski, [Theorem 1.2](https://arxiv.org/html/2304.07953#S1.Thm2), show that for every fixed `A>1` and all large `k` there is a prime `p` with `(log p)^A` comparable to `k` for which the inverse sums have magnitude `Omega(k)` at some nonzero frequency. Such a prime lies between `k` and `M^theta` in the fixed-endpoint range. Multiplication by `M/Q` merely permutes its nonzero frequencies, so a uniform `o(k/p)` bound for every local nonzero coefficient is false. This does not rule out cancellation among frequencies or across different primes at the actual endpoint.
