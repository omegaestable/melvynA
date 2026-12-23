# A covered prefix in the fixed-prime-endpoint sieve

Status: candidate elementary construction using the published Linnik bound;
not an Erdős 200 solution. Audit `ecc0600229a0454f` is **disputed**: one
report passed, and the other returned uncertain despite finding no specific
error in the displayed argument. It is not recorded as two blind passes,
and it has no formal check.

## Claim and scope

Fix real numbers \(A>0\) and \(0<\theta<1\). For every sufficiently large integer \(k\), there is a prime \(M\) such that, with
\[
Q=\prod_{p\le k}p,\qquad H=\left\lfloor {Ak\over\log k}\right\rfloor,\qquad y=M^\theta,
\]
all of the following hold:

1. \((2-o(1))k\le\log M\le(5.18(A+2)+o(1))k\). In particular \(k\asymp\log M\), and one may take the upper height exponent \(C(A)=5.18(A+2)+1\) for sufficiently large \(k\).
2. For each \(1\le m\le H\), some prime \(p_m\in(k,y]\) divides \(M-Qm\), and \(M-Qm>y\). Thus \(M-Qm\) is composite.
3. More generally \(M-jQm>y\) for every \(1\le m\le H\) and \(1\le j\le k-1\).
4. For the forbidden sets \(\mathcal F_p=\{M(jQ)^{-1}\bmod p:1\le j\le k-1\}\), for primes \(k<p\le y\), the integer \(m=0\) avoids every \(\mathcal F_p\), but every \(m=1,\ldots,H\) belongs to at least one. The first positive survivor exists and is greater than \(H\).

The endpoint exponent \(\log M/k\) is bounded in an interval depending on \(A\); this does not produce examples at a prescribed exact constant exponent. The claim gives only a prefix of length \(O(k/\log k)\), not the exponentially long interval relevant to Erdős 200.

## Proof

Choose a fixed real \(D>A+3\). The prime number theorem gives
\[
\pi(Dk)-\pi(2k)=(D-2+o(1)){k\over\log k}>H.
\]
Choose distinct primes \(p_m\in(2k,Dk]\), indexed by \(1\le m\le H\), and set \(R=\prod_{m=1}^{H}p_m\). Because every \(\log p_m=\log k+O_D(1)\),
\[
\log R=H\log k+O_D(H)=(A+o(1))k.
\]
Also the prime number theorem in Chebyshev form yields \(\log Q=(1+o(1))k\).

Let
\[
X=4Q^2k(H+1)+(2Dk)^{1/\theta}+4.
\]
By Bertrand's postulate there is a prime \(B\) with \(X<B<2X\). Consequently \(B>Dk\), so \(B\) is distinct from all \(p_m\); also \(\log B=(2+o(1))k\), because \(A,D,\theta\) are fixed. The explicit choice gives both \(B>4Q^2k(H+1)\) and \(B>(2Dk)^{1/\theta}+4\).

The Chinese remainder theorem supplies a residue \(a\pmod{BR}\) with
\[
a\equiv Qm\pmod{p_m}\quad(1\le m\le H),\qquad a\equiv-1\pmod B.
\]
This residue is coprime to \(BR\): each \(p_m>2k\), so \(p_m\nmid Q\), and \(m\le H<2k<p_m\) for all sufficiently large \(k\); also \(-1\) is a unit modulo \(B\).

Apply [Xylouris, *On the least prime in an arithmetic progression*, Theorem 1.1, Acta Arithmetica 150 (2011), pp. 65–66](https://www.impan.pl/shop/en/publication/transaction/download/product/83078): for coprime positive \(a,q\), the least prime \(P(a,q)\) satisfies \(P(a,q)\le C_0q^{5.18}\) for an absolute constant \(C_0\). Taking the least positive representative of our CRT class, there is a prime \(M\equiv a\pmod{BR}\) with
\[
M\le C_0(BR)^{5.18},\qquad \log M\le (5.18(A+2)+o(1))k.
\]
Since \(M\equiv-1\pmod B\) and \(M>0\), we also have \(M\ge B-1\), so \(\log M\ge(2-o(1))k\). In particular, by the choice of \(B\),
\[
M^\theta>(2Dk)\quad\text{and}\quad M>2(k-1)QH
\]
for all sufficiently large \(k\). Hence every assigned \(p_m\) is at most \(Dk<M^\theta=y\). Furthermore, uniformly for \(1\le m\le H\) and \(1\le j\le k-1\),
\[
M-jQm\ge M-(k-1)QH>M/2>M^\theta=y,
\]
where the last inequality uses \(M\to\infty\) and the fixed \(\theta<1\).

The CRT relation gives \(M-Qm\equiv0\pmod {p_m}\), and \(M-Qm>y>p_m\), proving this term composite. Equivalently,
\[
m\equiv M Q^{-1}\pmod {p_m},
\]
which is the forbidden class for index \(j=1\). Thus every \(1\le m\le H\) is covered. On the other hand \(M\) is prime and \(p\le M^\theta<M\), so \(p\nmid M\); as \(p>k\), every \(jQ\) is invertible modulo \(p\), and each forbidden class is nonzero. Therefore \(m=0\) survives. The product of the finitely many primes in \((k,y]\) is a positive survivor by periodicity, so the first positive survivor is well defined and exceeds \(H\).

## What this does and does not exclude

This construction defeats a uniform claim that, for all prime endpoints with \(k\asymp\log M\), the first positive survivor is at most \(A k/\log k\), for any fixed \(A\). It exploits only the \(j=1\) classes, while the actual forbidden set contains all \(j=1,\ldots,k-1\). It says nothing about the sign or size of the count of survivors in the exponential interval \(m\le M/((k-1)Q)\), and it does not build a prime progression or disprove its existence.

Contributions: the CRT prefix construction and the \(Q^2\) choice for a uniform lower exponent were developed in this research session; the prime number theorem, Bertrand's postulate, CRT, and Xylouris's stated bound are external inputs. The application of Xylouris's theorem was checked against the original published statement; no independent audit of its proof or repository-required blind reviews has been performed.
