# Exceptions to a primorial covering test

Let \(Q=\prod_{p\le k}p\), \(X=(k-1)Q\). For any \(a\in[0.15,1.15]\), set \(J=[aX,(a+0.8)X]\). Call a unit class \(r\bmod Q\) uncovered if no integers \(2\le u\le k^8,\ w\ge2\) have \(uw\in J,\ uw\equiv r\bmod Q\). Uniformly in \(a\), the number of uncovered classes is at most
\[
 Q\exp\left[-(1/2-o(1))\,k\log\log k/\log k\right].
\]
This is an upper bound on an exceptional set. It still permits exceptional prime endpoints.

## Derivation

Use representatives \(1\le r\le Q\). The consecutive integers \(j\) with
\[
 a(k-1)\le j\le (a+0.8)(k-1)-1
\]
give \(r+jQ\in J\) for every representative. Their count is \(t=0.8k+O(1)\). Put \(L=\log k,\ b=\log L,\ z=k^{1+1/b}\). For large \(k\) all these numbers exceed \(2z\). Thus an uncovered class avoids the \(t\) distinct residues \(-jQ\bmod p\) for each prime \(k<p\le z\), since a hit supplies \(u=p\) and an integer \(w\ge2\).

Let \(I_p\) indicate these residues, \(h_p=t/p,\ v_p=h_p/(1-h_p)\), and \(f_p=(h_p-I_p)/(1-h_p)\). Then \(f_p\) has period mean zero, mean square \(v_p\) and value \(v_p\) off the forbidden set. Set
\[
 s=\left\lfloor\frac{\log Q}{2\log z}\right\rfloor,\qquad
 F=\sum_{|S|=s}\prod_{p\in S} f_p,\qquad
 E=\sum_{|S|=s}\prod_{p\in S} v_p,
\]
where the subsets are of the prime band above. On uncovered classes \(F=E\).

Expand in additive characters with coefficients normalized by the period. Each product has frequencies of exact reduced denominator \(D_S=\prod_{p\in S}p\le\sqrt Q\), since every local frequency is nonzero. Distinct supports therefore have disjoint spectra. By CRT and Parseval the total squared coefficient norm is \(E\). Distinct frequencies are separated modulo one by at least \(1/Q\). For their difference \(\alpha\) the magnitude of the sum of \(e^{2\pi i r\alpha}\) over \(1\le r\le Q\) is at most \(\min(Q,1/(2\|\alpha\|))\), with distance to the nearest integer denoted by \(\|\cdot\|\). On either side of a given frequency the \(n\)-th neighbor within half a circle has distance at least \(n/Q\). The absolute row sum including the diagonal is \(O(Q\log Q)\). Expanding the square and applying \(2|c_i c_j|\le |c_i|^2+|c_j|^2\) gives
\[
 \sum_{r=1}^{Q}|F(r)|^2\ll Q\log Q\, E.
\]

By the prime number theorem \(\log Q\sim k\), so \(s\sim k/(2L)\). The prime reciprocal estimate \(\sum_{p\le x}1/p=\log\log x+B_1+O(1/\log x)\) gives \(V=\sum v_p\ge t(\log(1+1/b)+O(1/L))\gg k/b\). Since \(\max v_p=O(1)\), each selection of fewer than \(s\) primes leaves weight at least \(V/2\) for large \(k\). Counting ordered distinct choices yields \(s!E\ge(V/2)^s\). Thus
\[
 \log E\ge s\log(V/(2s))\ge s(b-\log b-O(1))\ge(1/2-o(1))kb/L .
\]
Divide the second moment by \(E^2\) and absorb \(\log Q\) into the exponential error. All estimates are uniform in the stated interval parameter.
