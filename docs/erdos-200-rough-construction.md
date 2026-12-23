# Primitive rough composite progressions at exponential-times-logarithmic height

**Status.** This is an elementary construction proposed by the literature
agent and checked non-blind by the structural agent. Frozen candidate
SHA-256 `c0cc2908f9a771ed193217938403d177b1059c9df935e104ba1e3c749e2a5c1d`
received two independent blind passes in audit `e3ff9c12ea814098`; it has
not had a formal check or novelty assessment. It does not produce height
`exp(O(k))` and does not refute the proposed exclusion at that height.
As one finite check, the procedure with `k=3`, `y=9` and selected factors
`11,13,17` gives `72391,72397,72403`; the exact checks are in
`tests/test_erdos200.py`. This example does not establish the asymptotic
claim.

## Claim

For sufficiently large integers `k` and any real `J>=2`, put `y=k^J`. There is a length-`k` arithmetic progression of pairwise coprime composite integers, each with least prime factor greater than `y`, whose first term and common difference are coprime and whose maximum has logarithm

    O(k J log k (1+log J)),

with an absolute implicit constant. In particular, for each **fixed** `J>=2` the maximum is `exp(O_J(k log k))`. The construction also applies when `J=J(k)` grows, including `J log k=o(k)`; it then gives the displayed height, which generally exceeds `exp(O(k))`.

## Construction

Put `Q=product_{p<=k}p`. By the prime number theorem, for all sufficiently large `k`, the interval `(y,2y]` contains at least `k` primes, uniformly for `y>=k^2`. Choose distinct primes `r_0,...,r_(k-1)` in that interval and set `R_0=product_i r_i`. They do not divide `Q`.

By CRT choose `0<=t_0<R_0` such that

    1+Q(t_0+i) = 0 (mod r_i),     0<=i<k.

We will find `1<=s<=T` for which, setting `t=t_0+R_0 s`, none of the numbers

    n_i=1+Q(t+i),     0<=i<k,

is divisible by a prime at most `y`. Primes `p<=k` never divide any `n_i`, because they divide `Q`. For each prime `k<p<=y`, both `Q` and `R_0` are invertible modulo `p`. The congruences `n_i=0 (mod p)` therefore give exactly `k` distinct forbidden residue classes for `s`, because `p>k`.

## Lower bound by finite Bonferroni

Define

    mu = k sum_{k<p<=y} 1/p,
    V = product_{k<p<=y}(1-k/p).

Mertens' estimate, uniformly in `y=k^J>=k^2`, gives for all sufficiently large `k`

    mu <= 2k(1+log J).

We need a lower bound on `V` that is explicit enough to compare with the truncation tail. For `k<p<=2k`, replacing the primes by all integers gives

    product_{k<p<=2k}(1-k/p)
      >= product_{h=1}^k h/(k+h) = 1/binom(2k,k) >= 4^(-k).

For `p>2k`, `log(1-k/p)>=-k/p-k^2/p^2`, and `k^2 sum_{p>2k}p^(-2)<=k`. Hence

    V >= exp(-mu-3k) =: V_lower.

Choose the least odd integer `r>=100k(1+log J)`. For each `s`, let `b(s)` count the forbidden primes `k<p<=y`. Bonferroni's inequality in the **odd** direction gives

    1_{b(s)=0} >= sum_{j=0}^r (-1)^j binom(b(s),j).

For a squarefree product `d` of `j` of the sieving primes, the `k` forbidden classes at each prime combine into exactly `k^j` classes modulo `d`. Thus among `1<=s<=T` their count is `T k^j/d + O(k^j)`, uniformly in the chosen primes. The CRT mean of the displayed Bonferroni sum is the truncation at degree `r` of `V`. Its absolute tail is at most

    sum_{j>r} mu^j/j!
      <= exp(mu) (e mu/(r+1))^(r+1).

Since `mu<=2k(1+log J)` and `r>=100k(1+log J)`, we have `e mu/(r+1)<1/16`. The last expression divided by `V_lower` is at most

    exp(2mu+3k-(r+1)log 16) <= exp(-k)

for large `k`. Hence the truncated mean is at least `V/2`.

Writing `P=pi(y)`, the sum of the absolute interval-counting errors over all squarefree products with at most `r` prime factors is at most

    E := (r+1)(kP)^r,

since there are at most `P^j` ordered choices at degree `j` and each error is at most `k^j`. Take

    T = ceil(4 E / V_lower).

Then the total Bonferroni lower bound over `1<=s<=T` is at least `T V/2-E>0`. Consequently at least one such `s` avoids all primes up to `y`.

## Composite, primitive, coprime, and height checks

For the chosen `s`, each `r_i` divides `n_i`, and `r_i>y`. Since `s>=1` and `t_0>=0`, `n_i>=1+Q R_0>r_i`; therefore `r_i` is a proper factor and every `n_i` is composite. The common difference is `Q`, and `gcd(n_0,Q)=1`.

If `i<j`, any common prime factor of `n_i,n_j` divides `Q(j-i)` and is coprime to `Q`. But every prime factor of `j-i<k` divides `Q`. Thus all terms are pairwise coprime.

Finally, `log Q=O(k)`, `log R_0<=k log(2y)`, and `pi(y)<=y`. The chosen value of `T` satisfies

    log T <= O(log(r+1)) + r log(k y) + mu + 3k + O(1).

Since `r=O(k(1+log J))` and `log y=J log k`,

    log n_(k-1) <= O(k)+log R_0+log(T+k+2)
                 = O(k J log k (1+log J)).

All displayed bounds are uniform for `J>=2`. A tighter upper bound on the Bonferroni interval error could improve the height; the construction as stated leaves a factor of order `log k` in the exponent even for fixed `J`.
