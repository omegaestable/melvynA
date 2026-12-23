# A near-reciprocal-density conductor range

**Status.** Partial argument developed by the analytic agent and checked
non-blind by the structural agent. Frozen candidate SHA-256
`809ab02ebac9c5db3536ff45b280fdb6d53c38ef016c612f313209192e3114b4`
received two independent blind passes in `4e146cb5bc9f4f39`, conditional
on the stated classical Kloosterman bound. An earlier high-effort audit
`397f9cb39a924658` was blocked with no visible answers; its larger-output
successor `25b1ffc48d0b4b19` was disputed with one response missing. The
fresh two-pass audit used low effort with DeepSeek and Inkling; the GLM
high-effort responses in the earlier attempts had no visible answer. One
passing report's optional numerical check misstated the size of \(R^s\),
although both reports' proof chains correctly use \(s\log R\le k+o(k)\).
The result controls one grouped nonzero-Fourier sector, not larger
conductors or Erdős 200. No novelty or formal-verification claim is made.

Fix \(C>1\), \(c_0>0\), \(1/2<\theta<1\), and a prime endpoint \(e^{c_0k}\le M\le e^{Ck}\). Let \(y=M^\theta\), \(Q=\prod_{p\le k}p\), and let \(1\le B\le M/((k-1)Q)\). If no such \(B\) exists the interval is empty. For \(k<p\le y\), the \(k-1\) bad residues in \(m\) are \(M(jQ)^{-1}\pmod p\), \(1\le j<k\). Put
\[
\rho_p=1-\frac{k-1}{p},\qquad
\Delta=\prod_{k<p\le y}\rho_p.
\]
Uniformly in this endpoint range,
\[
\log\Delta=-k\log k+k\log\log k+O_{C,c_0,\theta}(k),
\qquad \log(1+\log B)=O_C(\log k).                    \tag{1}
\]
For (1), Mertens gives the reciprocal-prime sum; the logarithmic cost for
\(k<p\le2k\) is \(O(k)\) by comparison with all integer gaps, and
the quadratic Taylor error above \(2k\) is \(O(k/\log k)\). The
endpoint hypotheses make \(\log y=\Theta(k)\) uniformly.

Let \(E_{\le R}\) be the signed contribution to the interval sum from all nonzero Fourier frequencies whose reduced conductor is at most \(R\). Conductors are squarefree products of sieve primes.

**Claim.** There are absolute constants \(D,d>0\) such that, uniformly over prime endpoints in the stated range and all \(2\le R\le\Delta^{-1}e^{-Dk}\),
\[
|E_{\le R}|\le e^{-dk}.                               \tag{2}
\]
In particular, a sufficiently large constant \(D_0=D_0(C,c_0,\theta)\) makes (2) valid throughout
\[
R\le\exp\!\bigl(k\log k-k\log\log k-D_0k\bigr).    \tag{3}
\]
This is a sufficient controlled range, not a sharpness statement.

## Grouping by exact conductor

For nonzero \(u\bmod p\), completing the inverse sum and applying the Weil bound for complete Kloosterman sums gives an absolute \(K\ge1\) with
\[
|\widehat f_p(u)|\le\frac{\min(k,K\sqrt p\log p)}p,
\qquad w_p=\frac{\min(k,K\sqrt p\log p)}{\rho_p}.
\tag{4}
\]
For squarefree \(q=\prod_{p\in S}p>1\), CRT factors the Fourier coefficients of exact support \(S\). Also
\[
\sum_{1\le u<q}\left|\sum_{m=1}^B e(um/q)\right|
\ll q(1+\log B),                                      \tag{5}
\]
including \(B=1\) and \(B\ge q\). Indeed, split at \(u\approx q/B\) and use \(|\sum_{m\le B}e(um/q)|\le\min(B,(2\|u/q\|)^{-1})\); if \(B\ge q\), the resulting \(q\log q\) is at most \(q\log B\). Thus the contribution of exact conductor \(q\), after summing its numerators, has absolute value at most
\[
O\!\left(\Delta(1+\log B)\prod_{p\mid q}w_p\right). \tag{6}
\]
The zero frequency is not included; the unselected local zero-frequency factors are included in \(\Delta\).

## Rankin bound and the Weil-weighted Euler product

Let \(s=1/\log k\). By Rankin's inequality and \(\log(1+x)\le x\),
\[
\sum_{\substack{1<q\le R\\q\ \mathrm{squarefree}\\p\mid q\Rightarrow k<p\le y}}
\prod_{p\mid q}w_p
\le R^{1+s}\prod_{k<p\le y}\left(1+\frac{w_p}{p^{1+s}}\right),
\]
and
\[
\log\prod_{k<p\le y}\left(1+\frac{w_p}{p^{1+s}}\right)=O(k) \tag{7}
\]
with an absolute constant, uniformly in the upper cutoff. To verify (7), use \(\rho_p=(p-k+1)/p\) and split into three ranges.

* For \(k<p\le2k\), the inverse-sum estimate in (4), together with counting all integer gaps, gives
  \[
  \sum_{k<p\le2k}\frac{w_p}{p^{1+s}}
  \ll\sqrt k\log k\sum_{h=1}^k\frac1{h+1}
  =O(\sqrt k(\log k)^2)=o(k).
  \]
* For \(2k<p\le k^2\), \(\rho_p\ge1/2\), and (4) gives a sum bounded by \(O(\sum_{p\le k^2}p^{-1/2}\log p)=O(k)\). The latter follows by dyadic decomposition and \(\pi(x)\ll x/\log x\).
* For \(p>k^2\), use the trivial numerator \(k\) and dyadic prime counting:
  \[
  k\sum_{p>k^2}p^{-1-s}
  \ll\frac{k(k^2)^{-s}}{s\log(k^2)}=O(k).
  \]

Combining (6)–(7),
\[
|E_{\le R}|\ll\Delta(1+\log B)R^{1+s}e^{K_1k}        \tag{8}
\]
for an absolute \(K_1\). If \(R\le\Delta^{-1}e^{-Dk}\), then \(s\log R\le k+o(k)\) by (1). Choosing \(D>K_1+2\) proves (2). The explicit endpoint-independent form (3) follows from (1) by enlarging \(D_0\).

## Scope

The proof uses absolute values only **after** summing the interval kernel over numerators of one exact conductor. It controls all conductors up to the displayed range, independently of support size or prime-band location. It says nothing about larger conductors, whose signed contribution may carry the entire interval discrepancy. In particular, (2) does not imply that the actual interval contains no sifted \(m\).

## A test of the remaining conductor scale

The analytic agent observed a concrete limitation of summing (6) by
absolute values. Fix any \(a>0\) and choose
\(0<d<\min(a/3,1/3)\). The prime number theorem supplies at least
\(s=\lfloor d k^2/\log k\rfloor\) primes in \([k^2,2k^2]\). Their
product \(q\) satisfies \(\log q=(2d+o(1))k^2<ak^2\), while every
corresponding weight in (4) is at least \(k\) for large \(k\). Thus the
single nonnegative term \(\Delta\prod_{p\mid q}w_p\) in the right side
of the summed absolute bound is \(e^{d k^2-o(k^2)}\). Consequently that
bound cannot control every conductor up to \(e^{ak^2}\). This is a
lower bound for an *upper-bound expression*, not for an actual Fourier
contribution; it leaves cancellation across conductors or stronger
conductor-specific estimates open. This test has non-blind checks only.

The same reasoning already gives a divergence on a smaller scale: for
fixed \(\varepsilon>0\), taking
\(s=\lfloor(1+\varepsilon/4)k\rfloor\) such primes produces
\(\log q\le(2+\varepsilon/2+o(1))k\log k\), but its one term in the
absolute-bound sum is at least
\(\exp((\varepsilon/4+o(1))k\log k)\). Thus the displayed absolute
bound cannot by itself control all conductors through
\(\exp((2+\varepsilon)k\log k)\), either. This does not determine the
best possible bound between that scale and the proposed controlled range.
The structural agent sharpened the same test slightly: choose \(k\)
primes in \([k^2/(\log k)^2,2k^2/(\log k)^2]\). Their product has
\(\log q=2k\log k-2k\log\log k+O(k)\), every weight is at least
\(k\), and the corresponding single budget term is at least
\(\Delta k^k=\exp(k\log\log k+O(k))\to\infty\). The same limitation
about upper-bound expressions applies.
