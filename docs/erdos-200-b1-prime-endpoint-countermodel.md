# Prime endpoints surviving a sparse linear-cutoff test when B=1

**Status.** Candidate partial result by the analytic agent, 23 December
2026. No independent blind review, formal verification, or novelty
assessment. It gives prime endpoints that pass a restricted sieve test;
it neither constructs a prime progression nor settles Erdős 200.

Fix `1/2<theta<1` and `c,delta>0`. Put

    Q=product_{p<=k}p,  D=(k-1)Q,  z=(1+delta)k,
    L=ceil(D+(2D)^theta+2),  H=2D,
    I_k={prime M: L<=M<=H},
    B(M)=floor((M-floor(M^theta)-1)/D).

Let `J_k` be any subset of `{1,...,k-1}` of size
`t=floor(c log k)`; it may vary arbitrarily with `k` but is chosen
independently of `M`. For prime
`M in I_k`, call it **selected-position rough** if each
`M-jQ`, `j in J_k`, avoids all primes at most `z`.

**Claim.** Every `M in I_k` has `B(M)=1`, and uniformly in the choice
of `J_k` the proportion of prime endpoints in `I_k` that are
selected-position rough tends to

    exp(-c log(1+delta))=(1+delta)^(-c)>0.                 (1)

For each such endpoint, the actual difference variable is `m=1`, its
endpoint `M` is prime, and every selected term exceeds `M^theta`.
This shows that the prime endpoint plus any `O(log k)` selected
positions and a fixed linear cutoff do not by themselves rule out the
`B=1` case. It says nothing about simultaneous roughness of the other
`k-1-t` positions.

## The B=1 interval

For every `M in [L,H]`, `M^theta<=(2D)^theta`, so
`M-floor(M^theta)-1>=D` and `M-floor(M^theta)-1<2D`.
Thus `B(M)=1` and `M-jQ>=M-D>M^theta` for all `0<=j<k`. By the
prime number theorem `log Q=(1+o(1))k`, `log H=(1+o(1))k`, and
`L/H->1/2`. In particular, `I_k` contains asymptotically

    P_k=li(H)-li(L) ~ D/log H

prime endpoints. Endpoints are larger than `z` for all large `k`.

## Fixed-order joint counts

For `p<=k`, `p|Q` and `M` prime with `M>p` implies `p` divides no
term `M-jQ`. For `k<p<=z`, let `E_p` be the event that at least one
selected term is divisible by `p`. Since `j<p` and `p` is coprime to
`Q`, the bad endpoint residues are exactly

    M = jQ mod p,  j in J_k,

which are `t` distinct nonzero classes. For any fixed integer `s>=1`
and distinct primes `p_1,...,p_s` in `(k,z]`, CRT gives
`t^s` distinct reduced classes modulo `q=p_1...p_s`. Because
`q<=z^s=O((log H)^(s+1))`, Siegel--Walfisz gives uniformly in these
classes and in the choice of `J_k`

    #{M in I_k: E_(p_1),...,E_(p_s)}
      = P_k t^s/phi(q) + O_s(t^s H exp(-a_s sqrt(log H))).  (2)

Here `a_s>0` may be ineffective. A source for the prime-counting
form is Montgomery--Vaughan, [*Multiplicative Number Theory I*,
Corollary 11.21](https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/15.0_pp_358_396_Primes_in_arithmetic_progressions_II.pdf).
Apply it at both endpoints; the lower endpoint is asymptotic to `H/2`.

Summing the errors in (2) over the at most `z^s` prime subsets costs
`H k^{O(s)} exp(-a_s sqrt(log H))=o(P_k)` for each fixed `s`.
Put `b_p=t/(p-1)` and `mu_k=sum_{k<p<=z} b_p`. The prime number
theorem for the fixed interval ratio gives

    mu_k -> c log(1+delta),
    sum_{k<p<=z} b_p^2 -> 0.                               (3)

Therefore for fixed `s`,

    P_k^(-1) sum_{p_1<...<p_s} #{M in I_k: all E_(p_i)}
       = e_s((b_p))+o(1) -> (c log(1+delta))^s/s!.         (4)

The last limit is immediate for `s=1`. For `s>=2`, compare ordered
distinct tuples with all ordered tuples: tuples with a repeated prime
contribute at most a constant depending on `s` times
`(sum b_p^2)(sum b_p)^(s-2)`.

## Bonferroni and the limitation

For each fixed even `r`, Bonferroni bounds the proportion avoiding all
events `E_p` above by the alternating sum through order `r` and below
by the sum through order `r+1`. Taking `k->infinity` using (4), then
letting `r->infinity`, gives (1). The proof only uses fixed-order
Siegel--Walfisz estimates; it does not exchange a growing number of
inclusion-exclusion terms with the prime-counting limit.

To exclude a survivor in the original `B=1` problem one must handle
all `k-1` positions and a cutoff sufficient to detect compositeness,
for example `M^theta`. This calculation addresses only `floor(c log k)`
positions and `z=(1+delta)k`. When the inclusion-exclusion order grows
with `k`, the moduli in (2) cease to be fixed powers of `log H`, and
the argument supplies no uniform estimate. The example is a barrier
to this restricted test, not to stronger uses of the common affine
variable or the prime endpoint.
