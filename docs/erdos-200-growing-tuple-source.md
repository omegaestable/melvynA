# Growing-dimensional prime-tuple bounds: Kuperberg

Vivian Kuperberg, [*Sums of singular series with large sets and the tail of the distribution of primes*](https://arxiv.org/pdf/2210.09775), arXiv version 2, states a prime-tuple upper bound with explicit dimension dependence. The paper was published in *Quarterly Journal of Mathematics* **74** (2023), 1457–1479, [DOI 10.1093/qmath/haad030](https://doi.org/10.1093/qmath/haad030); the publisher's final theorem text was not accessible in this check. The arXiv theorem has a literal counterexample described below, so the proposed application requires a repair and has **not** been certified. This note is not a proof of Erdős 200.

## The actual prime-tuple theorem

Theorem 4.1 takes \(x\ge2\), \(t=o((\log x)^{1/4})\), and \(t\) distinct positive offsets \(\mathcal H=\{h_1,\ldots,h_t\}\). Put \(D_{\mathcal H}=\prod_{i<j}(h_i-h_j)\), and let \(\mathfrak S(\mathcal H)\) be the usual singular series. For each \(\epsilon>0\), it bounds the number of \(n\le x\) for which all \(n+h_i\) are prime by
\[
(2+\epsilon)^t t!\,\mathfrak S(\mathcal H)\,
\frac{x}{(\log x)^t}
\left(1+O\!\left(\frac{\log\log(3x)+t^4+
t\log\log(3|D_{\mathcal H}|)}{\log x}\right)\right).\tag{1}
\]
The arXiv statement allows arbitrary distinct offsets, but that statement is false as written: take fixed \(t=3\) and \(\mathcal H=\{1,3,5\}\). The singular series is zero because these offsets occupy all three residues modulo 3, yet \(n=2\) gives the primes \(3,5,7\). The left side is at least 1 for every \(x\ge2\), while the displayed right side is zero. In §4.1, Lemma 4.2 uses \(\nu_{\mathcal H}(p)\le p-1\), which requires an admissibility hypothesis omitted from the stated theorem. Separately, its proof describes the sifted count as an upper bound for all prime tuples without explicitly restoring tuples with a prime value at or below the sieve cutoff. This second issue can be bounded by \(t\pi(z)\) at cutoff \(z\), but the complete repaired proof has not been audited here. No claim is made that the published version has the same wording or that the paper's other results fail.

If suitably repaired for the admissible family below, the stated range would be stronger than a fixed-\(t\) result, but would still require \(t=o((\log x)^{1/4})\), not \(t\asymp\log x\).

## Conditional application to the progression

Fix \(C>1\), set \(x=e^{Ck}\), and consider a difference \(d=Qm\le x\), where \(Q=\prod_{p\le k}p\). Select the first \(t=\lfloor k^{1/5}\rfloor\) progression positions, with offsets \(h_i=1+(i-1)d\). Any all-prime progression with these positions and first term \(a\ge2\) is counted by (1) with \(n=a-1\).

Here
\[
|D_{\mathcal H}|=d^{t(t-1)/2}\prod_{j=1}^{t-1}j!,\qquad
\log\log(3|D_{\mathcal H}|)=O_C(\log k),
\]
uniformly for \(d\le e^{Ck}\). Thus the error displayed in (1) is \(o(1)\). For the singular series, every \(p\le k\) divides \(d\) and gives local factor \((1-1/p)^{1-t}\). For \(p>k\) with \(p\nmid d\), the \(t\) offsets are distinct modulo \(p\), and the local factor is at most 1. The remaining primes divide \(m\), and
\[
\sum_{\substack{p>k\\p\mid m}}\frac1p
\le\frac{\log m}{k\log k}=O_C(1/\log k).
\]
Mertens' theorem therefore gives, uniformly in \(d\),
\[
\mathfrak S(\mathcal H)\le\exp\bigl(O_C(t\log\log k)\bigr).
\]
Combining this with (1) and \(t!\le t^t\), the number of possible starts for a fixed admissible \(d\) is at most
\[
\exp\left(Ck-t\log\frac{k}{t}+O_C(t\log\log k)\right).\tag{2}
\]
This computation is **conditional on the bound (1) being valid after the missing restrictions and small-prime exceptions are repaired**. The offsets are admissible: \(p\le k\) divides \(d\), so there is one occupied class; \(p>k\) has more residue classes than \(t\). The explicitly omitted small-prime tuples cost at most \(t\pi(z)\le tz\), with the proof's \(z=x^{1/(2+\epsilon)}\). For this family the singular series is at least \(\exp(-O(t^2/(k\log k)))\): the factors for \(p\mid d\) are at least 1 and all other factors occur at \(p>k\). Thus \(tz\) is negligible compared with the displayed main majorant, which is \(x^{1-o(1)}\). The remaining source estimates still need an independent audit for these moving offsets.

Even granting the repaired bound, the right side of (2) is \(\exp(Ck-o(k))\), not less than 1. Even taking \(t\) anywhere in the theorem's stated range gives only \(o(k)\) logarithmic savings. The full problem also varies \(d\); summing (2) over the differences cannot improve it.

## Singular-series averages and their scope

Kuperberg's Theorem 1.1 averages the singular series over **all ordered distinct** \(t\)-tuples in \([1,h]\), obtaining \(h^t+O(h^{t-\beta})\) for \(t=O((\log h)^{1-\delta})\) with fixed \(\delta>1/2\). Theorem 1.2 gives an upper bound of shape \(h^t\exp(O(t\log\log t))\) with no restriction on the relative growth of \(t,h\). These are statements about local Euler products, not prime counts. For \(h=e^{\Theta(k)}\), the averaging theorem's dimension range is \(t=O(k^{1-\delta})\), which excludes \(t\asymp k\).

Arithmetic-progression offset tuples constitute at most \(O(t!h^2)\) of the roughly \(h^t\) ordered tuples. Consequently, a global nonnegative average does not by itself control their much sparser subfamily, let alone a single primorial difference. The prime-counting results in §3 that use the stronger average additionally assume the paper's explicitly stated uniform Hardy–Littlewood Conjecture 1.3; the later arXiv prime-tuple statement has the literal defect explained above.

## Remaining step

An improvement needs either a prime-tuple upper bound with controlled constants through \(t\asymp k\), or an argument exploiting correlated arithmetic-progression offsets and the incomplete endpoint interval without paying for all forms independently. Source results here do not establish either. The displayed application and singular-series estimate have not received the repository's independent blind reviews.
