# A one-residue short-interval route

**Status.** Conditional route and elementary uniform calculation by the
analytic agent, 23 December 2026. The discrepancy estimate below is
unproved; this is not a solution of Erdős 200. The structural agent checked the arithmetic and conditional implication
non-blind and found no substantive flaw. The source candidate had
SHA-256 `eb35c18e29eea47cd8c78f5a57620de9a149fa3c01d8b62e8a9a57bb0b19f78e`.
No blind review, formal verification, or novelty claim is made.

Fix `C_0>1` and `1/2<theta<1`. Let `M<=exp(C_0 k)` be prime, put
`Q=product_{p<=k}p`, and let

    B=floor((M-floor(M^theta)-1)/((k-1)Q)).

For `1<=m<=B` set `d=Qm` and `h=(k-1)d+1`. The entire endpoint
slice is exactly the set of integers in `(M-h,M]` congruent to `M`
modulo `d`. It has precisely `k` members, all exceeding `M^theta`.
Also `d<M` and `gcd(M,d)=1`.

## A uniform arithmetic calculation

For every admitted `m` and `M`, uniformly as `k` grows,

    d/phi(d)=(e^gamma+o(1)) log k.                          (1)

Here `gamma` is Euler's constant. Indeed

    d/phi(d) = (Q/phi(Q)) product_{p|m,p>k}(1-1/p)^(-1),

`Q/phi(Q)=(e^gamma+o(1))log k` by Mertens, and

    sum_{p|m,p>k} 1/p <= log m/(k log(k+1))=O_C(1/log k),

because `m<=d<=M<=exp(C_0 k)`. The correction product is `1+o(1)`.
Consequently

    h/phi(d)=(e^gamma+o(1)) k log k=o(k log M).             (2)

The final comparison uses `M>=(k-1)Q` and the prime number theorem,
which give `log M>=(1+o(1))k`.

## A precise sufficient discrepancy estimate

Write `Theta(x;d,a)=sum_{p<=x, p=a mod d} log p`, with `a=M mod d`,
and define

    E(M,d)=Theta(M;d,a)-Theta(M-h;d,a)-h/phi(d).

If all `k` terms in the slice are prime, then

    Theta(M;d,a)-Theta(M-h;d,a) >= k theta log M.           (3)

Hence the following unproved, one-sided pointwise assertion would
exclude all such slices: for some fixed `epsilon>0`, uniformly in
admitted prime `M` and `m`,

    E(M,d) <= (1-epsilon) k theta log M.                    (4)

Equations (2)--(4) would contradict (3) for all large `k`. If (4)
held for every fixed `C_0>1`, the standard endpoint reduction would
settle Erdős 200. This is a stronger prime-density assertion than the
original question, not a known theorem or an equivalent restatement.

The point is that (4) concerns a single actual reduced residue class
and one actual short interval, with every affine term incorporated at
once. It is neither a claim about an average over endpoints nor an
application of fixed-dimensional prime-tuple bounds.

## Stress test against standard estimates

The Brun--Titchmarsh short-interval bound gives at best

    #{p in (M-h,M]: p=M mod d}
      <= (2e^gamma+o(1)) k,

because `h/d=k-1+1/d` and (1) holds. This is weaker than the trivial
ceiling `k`. A hypothetical uniform Brun--Titchmarsh-form constant
strictly below `e^(-gamma)` in this special smooth-modulus regime
would instead exclude the progression, but no such theorem is claimed.

Under GRH for the Dirichlet L-functions modulo `d`, standard explicit
formula estimates only give a generic error
`O(sqrt(M) log^2(Md))` for each endpoint of a prime-counting function
in an arithmetic progression. For a primary treatment see
Montgomery--Vaughan, [*Multiplicative Number Theory I*, Chapter 13](https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/17.0_pp_419_451_Conditional_estimates.pdf).
This remains exponentially larger than the `O(k^2)` discrepancy
scale in (4), since `log M=Theta(k)`. Thus this standard GRH estimate
does not establish the needed pointwise bound. This comparison is not
a proof that GRH cannot imply Erdős 200 by some other route.

Character orthogonality expresses the missing discrepancy as

    E(M,d)=(1/phi(d)) sum_{chi mod d} conjugate(chi(M))
      [Theta(M,chi)-Theta(M-h,chi)-1_{chi=chi_0} h],

where `Theta(x,chi)=sum_{p<=x}chi(p) log p`. A direct explicit-formula
attack must retain cancellation in this weighted sum over characters
and in the two interval endpoints. Bounding each character separately
loses the needed scale. Establishing such cancellation uniformly for
the actual `M` and `d=Qm` is the first unproved step; no assertion is
made that its magnitude is typical or that an endpoint average would
exclude an individual exceptional progression.


## Finite consistency check

For k=10, theta=3/5, M=2089 and m=1, Q=d=210 and B=1:
indeed 98^5 < 2089^3 < 99^5. All ten terms from 199 through
2089 are prime, as checked by trial division. Here h=1891 and
phi(d)=48; numerical evaluation gives weighted count 68.41988014,
main term h/phi(d)=39.39583333 and discrepancy 29.02404681.
This confirms the exact finite setup, not the unproved asymptotic
bound.
