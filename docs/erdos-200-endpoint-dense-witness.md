# Dense support and a rare-prime cancellation witness

**Status:** unreviewed diagnostic. The CRT witness below may lie outside the actual interval and does not bound the endpoint discrepancy or solve Erdős 200.

Use the fixed-prime-endpoint sieve: 1/2<theta<1, C>1, M<=exp(Ck) prime, Q=prod_{p<=k}p, y=M^theta, and primes k<p<=y. Assume the actual interval 1<=m<=B is nonempty, so log M>=(1-o(1))k. Let f_p(m) be the local good indicator, beta_p=(k-1)/p, rho_p=1-beta_p, and Delta=prod_p rho_p. Every bad root is nonzero, so f_p(0)=1.

For a support S, the exact CRT Fourier-support projection is h_S(m)=Delta prod_{p in S}(f_p(m)-rho_p)/rho_p. At m=0 these are nonnegative and define w(S)=h_S(0)=Delta prod_{p in S}beta_p/rho_p, sum_S w(S)=1. Under w, prime membership is independent with probability beta_p. For K=|S|, uniform Mertens estimates give E K=k log k-k loglog k+O_{C,theta}(k) and Var K<=E K=O(k log k). The residue m=0 is a degenerate zero-difference point, not a member of the actual interval.

## Exact normalized identity

For any m let B(m)={p:f_p(m)=0}. Dividing h_S(m) by w(S), each selected good prime contributes 1, and each selected bad prime contributes -rho_p/beta_p. Thus

sum_S h_S(m) z^|S| = (prod_{p in B(m)}rho_p)(1-z)^|B(m)| prod_{p not in B(m)}(rho_p+beta_p z).  (1)

At z=1 this is 1 if there is no bad prime and 0 otherwise. The absolute total over all exact supports is prod_{p in B(m)}2rho_p.

## One bad prime on the full period

For sufficiently large k, PNT supplies a prime p* in (y/2,y]. Choose one bad residue modulo p* and choose 0 modulo every other sieve prime. CRT gives an m* on the full period with exactly this bad prime. No claim is made that m*<=B. Since log M>=(1-o(1))k, beta_{p*}<=2k/y=exp(-Omega_theta(k)) and rho_{p*}/beta_{p*}=exp(Omega_theta(k)). Yet

sum_{S:p* not in S}h_S(m*)=rho_{p*},
sum_{S:p* in S}h_S(m*)=-rho_{p*}.  (2)

Thus an event of w-probability beta_{p*} has an exponentially large negative multiplier and cancels the order-one complementary contribution.

Let K_minus be the support count over all primes except p*, and mu_minus its mean. From the preceding mean/variance bounds, mu_minus~k log k and Var K_minus=O(k log k). Chebyshev shows K_minus differs from mu_minus by at most k^(3/4)sqrt(log k) with probability 1-O(k^(-1/2)). Restricting both sides of (2) to total support sizes within k^(3/4)sqrt(log k)+1 of mu_minus therefore leaves signed contributions +rho_{p*}(1-O(k^(-1/2))) and -rho_{p*}(1-O(k^(-1/2))). They occupy the same narrow dense band around k log k. Their exact mass at support size s is rho_{p*}[Pr(K_minus=s)-Pr(K_minus=s-1)]. This shows why unweighted support concentration alone cannot control the signed weighted sum.

## Sign check in the actual interval

If B>=3k, choose a prime p in (2k,3k], which exists for large k and lies below y. The nonzero residue m=M Q^(-1) mod p has a representative 1<=m<=p-1<=B and makes p divide M-Qm. At this actual point h_empty(m)=Delta>0 and h_{ {p} }(m)=-Delta<0. (The ratio to h_{ {p} }(0) is -rho_p/beta_p.) Thus the exact-support projections do not have a uniform pointwise sign even on the positive interval; cancellation after summing m remains possible. This normalization was corrected after the analytic agent's non-blind check.
