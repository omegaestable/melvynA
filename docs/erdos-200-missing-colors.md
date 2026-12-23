# Exact missing-color reorganization

**Status:** unreviewed partial argument. It is an exact reorganization of the rough-sieve indicator and controls one subregion, not the full remaining sum or Erdős 200.

Fix C>1, lambda>1, cutoff y>=lambda k, N=floor(exp(Ck)), Q=prod_{p<=k}p and B0=floor((N-2)/((k-1)Q)). An actual point satisfies 1<=m<=B0, 2<=a<=N-(k-1)Qm; its terms are n_i=a+iQm, 0<=i<k. Let H={p:lambda k<p<=y}. Every p in H exceeds k and is coprime to Q. Let f_low be the indicator that no term has a prime divisor at most lambda k. For high p put

rho_p=1-k/p+(k-1)/p²,
ell_{p,i}=-(1_{p|n_i}-1/p)/rho_p,
o_p=(k-1)(1_{p|a,m}-1/p²)/rho_p.

The rough-sieve indicator is F=f_low prod_{p in H} rho_p(1+o_p+sum_i ell_{p,i}). In its finite expansion each prime chooses the constant, one origin term, or one line term. The color set is the set of distinct line indices, with arbitrary origin choices. Let G_A be the sum of terms with exact color set A. For B subset {0,...,k-1}, define G(B)=f_low prod_p rho_p(1+o_p+sum_{i in B}ell_{p,i}). Then G(B)=sum_{A subset B}G_A, and G(all indices)=F.

Mobius inversion and a binomial alternating sum give, for 0<=u<k,

sum_{|A|>=k-u}G_A = F + sum_{j=u+1}^k (-1)^(j-u) binom(j-1,u) sum_{|B|=k-j}G(B).  (1)

The j=0 contribution is F and the terms 1<=j<=u cancel. This is an exact centered expression, not an absolute divisor-selection bound.

## Factorization at an actual point

If |B|=k-j, the local factor is exactly

rho_p(1+o_p+sum_{i in B}ell_{p,i}) = 1-j/p-sum_{i in B}1_{p|n_i}+(k-1)1_{p|a,m}.  (2)

If p does not divide m, it divides at most one n_i, since p>k. For 0<=j<=k define

D_j=prod_{p in H}(1-j/p),
R_i(j)=prod_{p in H, p not dividing m, p dividing n_i} (-j/(p-j)),
R_*(j)=prod_{p in H, p dividing both a and m} j(p-1)/(p-j).

Denominators are positive. Empty products are 1. In particular at j=0 a nonempty product has a zero factor while an empty one stays 1; no 0^0 convention is needed. If p not dividing m divides n_i, its factor in (2) is -j/p when i in B and 1-j/p otherwise. If p|m, it divides all or none of the terms; in the former case its factor is j(1-1/p). Thus, with e_s denoting the elementary symmetric polynomial,

sum_{|B|=k-j}G(B) = f_low D_j R_*(j) e_{k-j}(R_0(j),...,R_{k-1}(j)).  (3)

At j=0 the right side equals F: it vanishes if any high prime divides a term and otherwise is f_low. At a survivor every product defining R_i and R_* is empty, and (3) is binom(k,j)D_j.

## A controlled subregion

Fix eta>0 and let s(a,m) count indices i for which some p in H with p not dividing m divides n_i. Restrict (1) to actual points with s>=eta k and grouped summands u<j<=floor(k/log k). Their total absolute contribution is exp(-Omega_{eta,lambda}(k loglog k)).

Indeed every infected index has |R_i(j)|<=j/(lambda k-j)<=2/(lambda log k)<1 in this range. Every monomial of e_{k-j} retains at least s-j>=eta k/2 infected indices, so |e_{k-j}(R_i)|<=binom(k,j)(2/(lambda log k))^(eta k/2). Also D_j<=1. The number of primes in R_*(j) is at most log B0/log(lambda k)=O_C(k/log k), and each factor is at most 2j, so |R_*(j)|<=exp(O_C(k)). Uniformly j<=k/log k, binom(k,j)=exp(o(k)) and binom(j-1,u)<=2^j=exp(o(k)). There are at most k values of j and exp(O_C(k)) triangle points. These bounds prove the claim.

The next concrete test is to bound the remaining signed sum in (1), especially j>k/log k and points with s<eta k, retaining the cancellations in (3). At a survivor s=0, so the controlled subregion alone does not exclude survivors. In general G_A and the elementary-symmetric expressions can have either sign; no positivity or survivor-count inference is made from (1).

## Extension to a small linear missing-color range

The analytic agent independently checked the preceding bound and observed a larger range. Fix 0<eta<=1 and choose 0<delta<min(eta,1/2,lambda/2) so small that

(eta-delta) log((lambda-delta)/delta) > 3C-2 + H(delta) + delta log 2,

where H(x)=-x log x-(1-x) log(1-x). Such a delta exists because the left side tends to infinity as delta tends to zero. For j<=delta k, each infected factor is at most q=delta/(lambda-delta)<1, and every monomial of e_{k-j} retains at least (eta-delta)k infected factors. The total log-cost of the triangle and common-origin product is at most (3C-2+o(1))k. In addition, binom(k,j)<=exp(kH(delta)) and binom(j-1,u)<=2^j<=exp(delta k log 2). Therefore the contribution from actual points with s>=eta k and u<j<=delta k is exp(-Omega(k)).

More generally, for any j_max=o(k), the same reasoning gives exp(-Omega(k log(k/j_max))) after summing over u<j<=j_max and the s>=eta k points; the implicit constant may depend on eta and lambda. These bounds concern the grouped summands in (1), not individual Fourier modes.

On the additional restriction gcd(a,m)=1, the separately proposed nonnegative pure-line majorant is already negligible on s>=eta k: every infected index needs a distinct bad high prime, so its bad-prime count is at least eta k, and its pointwise value is at most exp(-eta k log k+O(k)). Thus this region is already harmless for excluding primitive survivors through that majorant. This does not itself bound the individual grouped sums in (1), and does not extend the nonnegative majorant to nonprimitive pairs, where a high origin prime may hit all terms.

## Endpoint near j=k under a growing cutoff

The analytic agent proposed the following endpoint estimate, checked non-blind by the structural agent. It depends on [the growing-J and growing-color bound](erdos-200-growing-colors.md), whose blind-audit disposition is disputed. Do not transfer the two-pass status of a fixed-parameter result to this extension.

Use t=floor((log k-2 loglog k)/C), log J=C(t+1), and y=k^J. Suppose u=O(log³ k). Assuming the cited bound that all nonempty-high-support indicator components with at most t line colors have total absolute triangle contribution exp(-k+o(k)), the part of the j-sum in (1) with k-t<=j<=k is o(1), without restricting s(a,m).

Indeed let h=k-j<=t. Every G(B) with |B|=h contains only terms using at most h line colors, with arbitrary origins. In sum_{|B|=h}G(B), any exact labeled component with color set A is repeated binom(k-|A|,h-|A|)<=binom(k,h)<=exp(O(log² k)) times. Hence its aggregate is bounded by exp(-k+o(k)) times that multiplicity. The coefficient binom(j-1,u)<=k^u=exp(O(log⁴ k)) and at most t+1 endpoint indices cost only exp(o(k)).

The high-zero term in each G(B), omitted from the cited bounded-color input, is f_low rho_H. Its total is at most rho_H X; here log rho_H=-k log J+O(k/log k), while log X=(2C-1+o(1))k. The same exp(O(log⁴ k)) and palette factors leave a term far smaller than exp(-k). This covers j=k, h=0, and empty high support. It does not bound the central range between the small-j sector and this endpoint.
