# Truncated-square majorant: candidate for blind review

**Status.** The structural agent derived this partial argument; the
analytic agent independently checked it non-blind. Audit
`27fbda0a55424303` is **disputed**: both reports accepted the majorant,
mean and support calculations, but rated the unproved final discrepancy as
a gap even though the candidate explicitly leaves it open. A clarified
candidate containing only the partial claims, SHA-256
`37e7c72f33a5234860c25c808e7f7298a16d72061ec784198c72079f67f1a078`,
passed two fresh blind reviews in `678ed41d6da248ff`. That run used a
24,576-token output ceiling for each review; two previous runs had an
incomplete review. The zero-mode estimates below are inputs, not
independently established by that audit. The larger-truncation refinement
later in this note is separate and its blind review remains disputed. Neither the original
Erdős problem nor a rough-survivor exclusion is proved.

The separate live research run `8f87fa9b1f9241d4` also left the target
discrepancy open. Some of its generated discussion contains errors: its
`r=0` example does not refute the periodic-mean formula for the specified
linear truncation, and its explanation incorrectly divides the Mertens
sum over \((\lambda k,k^J]\) by \(\log k\). The exact CRT identity in
Claim 2 and the subsequent dedicated blind audit concern the stated
truncation, rather than that degenerate comparison. The research run's
unproved final discrepancy remains a real obstacle.

Fix C,J>1 with log J>2C-1 and K=log J-C+1. Pick 1<lambda<K and 0<delta<(K-lambda)/(2J-1). Let N=floor(exp(Ck)), y=k^J, Q=prod_{p<=k}p, M=prod_{p<=y}p, U=prod_{p<=lambda k}p, B=floor((N-2)/((k-1)Q)), and L_m=N-(k-1)Qm-1. For m<=B, let f_{m,p}(a) indicate that no term a+iQm, 0<=i<k, is divisible by p. Its number of forbidden classes b_{m,p} is 1 if p divides Qm and k otherwise; in the latter case p>k. Let rho_{m,p}=1-b_{m,p}/p, c_m=prod_{p<=y}rho_{m,p}, Z=sum_{m<=B}L_m c_m, F_m=prod_{p<=y}f_{m,p}, L={p<=lambda k}, H={lambda k<p<=y}. The supplied input is Z=o(1) and sum_m c_m=exp((-K+o(1))k).

Choose D=1+log J, R>eD, beta=R log(R/(eD))>0, r=floor(Rk), and epsilon=exp(-beta k). Put u_{m,p}=(f_{m,p}-rho_{m,p})/rho_{m,p}, and define

P_m=(prod_{p in L}f_{m,p})(prod_{p in H}rho_{m,p}) sum_{S subset H, |S|<=r} prod_{p in S}u_{m,p},

W_m=P_m^2/(1-epsilon)^2.

Claim 1: F_m(a)<=W_m(a) for every integer a, uniformly in m, for sufficiently large k. At a non-survivor this follows from nonnegativity. At a survivor, all factors u_{m,p} are the odds b_{m,p}/(p-b_{m,p}), so P_m is Pr(X_m<=r) for independent Bernoulli variables with probabilities b_{m,p}/p. Their mean mu_m<=k sum_{lambda k<p<=k^J}1/p<=(log J+1)k=Dk uniformly, by Mertens. The factorial-moment bound gives Pr(X_m>r)<=mu_m^(r+1)/(r+1)!<=(eDk/(r+1))^(r+1)<=exp(-beta k), since r+1>Rk. Thus P_m>=1-epsilon on survivors. If r>=|H| the tail is zero.

Claim 2: writing angular brackets for uniform mean modulo M, the exact identity is

<W_m> = c_m Pr(X_m<=r)/(1-epsilon)^2 <= c_m/(1-epsilon)^2.

Proof: distinct CRT coordinates are independent, <u_p>=0 and <u_p^2>=b_p/(p-b_p). Distinct subset products are orthogonal, while the low-prime indicator is idempotent. The sum of the diagonal subset weights equals (prod_{p in H}rho_p)^(-1) Pr(X_m<=r). In particular <W_m>=(1+O(epsilon))c_m uniformly.

Claim 3: every Fourier coefficient of W_m with more than 2r nonzero high-prime coordinates vanishes exactly. The low indicator uses only low coordinates; each monomial of P_m^2 depends on high coordinates in S union T for two sets of sizes at most r. Multiplication cannot introduce a coordinate outside that union. Low coordinates are unrestricted.

Claim 4: the aggregate nonconstant Fourier contribution with at most t=floor(delta k/log k) high coordinates is o(1). For T subset H, average W_m over all CRT coordinates outside L union T. The projection is nonnegative, has mean <W_m>, and period P_T=U prod_{p in T}p. Its discrepancy on any interval is at most P_T<W_m>: discard complete periods, and observe that both the remaining mass and its expected mass lie between 0 and the full-period mass. Let D_m(T) be this discrepancy and E_m(S) the sum of all nonconstant frequencies with exact high support S, allowing arbitrary low coordinates. For S=empty, E_m(S) contains the nonconstant low-only modes. Then D_m(T)=sum_{S subset T}E_m(S), so Mobius inversion yields

|E_m(S)| <= U <W_m> prod_{p in S}(1+p), including empty S.

Since sum_{p<=y}(1+p)<=2y^2, the elementary symmetric sum bound gives sum_{|S|<=t}prod_{p in S}(1+p) <= (t+1)(2e y^2/t)^t = exp(((2J-1)delta+o(1))k). Also log U=(lambda+o(1))k and sum_m <W_m> <= (1-epsilon)^(-2)sum_m c_m. Thus the aggregate contribution in Claim 4 is bounded by exp((lambda-K+(2J-1)delta+o(1))k)=o(1). Absolute values are taken after grouping by exact high support, not per individual frequency.

Consequently the only uncontrolled nonconstant Fourier contributions to the actual triangle sum of W_m have more than t and at most 2r high coordinates, with arbitrary low coordinates. Since sum_m L_m<W_m> <= Z/(1-epsilon)^2=o(1), a sufficiently small signed aggregate discrepancy over that remaining band would exclude all rough survivors. For example, discrepancy <=1/2 for large k suffices. No such estimate is proved here. Small periodic mean and the support restriction alone do not control the actual triangle sum; prior periodic-majorant barriers have not been bypassed.

Finite sanity check: with k=3, d=6, low primes 2,3, high primes 5,7,11, degree r=1 and exact Bernoulli tail epsilon=153/385, integer-only enumeration of all 2310 residues gives <W>=8/87, W=1 on all 128 rough residues, and zero for one three-high-coordinate mixed contrast. This checks one finite case only.

## A larger truncation gives pointwise approximation

The analytic agent proposed the following separate refinement;
the structural agent checked it non-blind. Fix \(A>C/2\) and replace the
fixed-linear truncation by
\[
r=\left\lceil A\frac{k^2}{\log k}\right\rceil,\qquad
\varepsilon_k=\left(\frac{eDk}{r+1}\right)^{r+1}.
\]
The same factorial-moment bound gives a nonnegative majorant after
normalizing by \((1-\varepsilon_k)^2\), with periodic mean
\((1+O(\varepsilon_k))c_m\), and high support at most \(2r\). Here
\(\varepsilon_k=\exp(-(A+o(1))k^2)\).

This larger truncation approximates the actual sifted indicator at every
point of the triangle. If a low-prime condition fails, both the indicator
and \(P_m\) are zero. Otherwise let \(b\ge1\) count the bad high primes,
and write \(u_p=\beta_p/\rho_p\) for the good high primes. The generating
polynomial gives the exact identity
\[
P_m(a)=\rho_H[z^r](1-z)^{b-1}\prod_{p\,\mathrm{good}}(1+u_pz).
\]
At actual triangle points, the product of all \(k\) terms is at most
\(N^k\); the elementary prime-counting argument in
[the zero-mode note](erdos-200-zero-mode.md) gives
\(b\le(C/2+o(1))k^2/\log k\), uniformly. Also
\(\sum_{p\,\mathrm{good}}u_p\le Dk\) for large \(k\), since the high
range begins at \(\lambda k\) with fixed \(\lambda>1\). Cauchy's
coefficient bound at \(s=r/(Dk)\) therefore yields
\[
|P_m(a)|\le s^{-r}(1+s)^{b-1}e^{sDk}
\le\exp\bigl(-(A-C/2+o(1))k^2\bigr).
\]
At a survivor, the Bernoulli tail instead gives
\(1-\varepsilon_k\le P_m(a)\le1\). Since the entire triangle contains
only \(e^{O_C(k)}\) points, summing the normalized weight gives
\[
\sum_{m,a} W_m(a)=F(0)+O(e^{-c k^2})\qquad\text{for some }c>0.
\]
The error is nonnegative because \(W_m\) majorizes the indicator.
This is an approximation statement, **not** a bound on \(F(0)\); a
small periodic mean still does not control the incomplete-triangle sum.
Pointwise closeness on this triangle also does not automatically transfer
Fourier projection bounds, which average over other CRT coordinates.

Audit `fddb09fad5524d1f` on an earlier version was **disputed**, with one
review missing; its other reader requested explicit derivations of the
factorial-moment and generating-polynomial identities. A revised candidate
in audit `7789b916727c4778` supplied those derivations but remains
**disputed**: one review was missing and the other identified the auxiliary
Bernoulli event \(X\le r\) with the definition of an actual survivor.
The survivor indicator is \(F_m(a)=1\) by definition; \(X\) is an
independent auxiliary random sum used only to evaluate a coefficient
and its period mean. This distinction is essential. The fresh audit
`05bebf79070b4233` is also **disputed**: one reviewer passed the candidate,
while the other rated it uncertain despite accepting its calculations and
again conflated actual survivors with the auxiliary Bernoulli event in its
discussion. That report does not supply the two unqualified independent
passes required by the repository protocol.
