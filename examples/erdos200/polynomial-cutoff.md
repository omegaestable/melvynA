# How many residues do short sums of prime reciprocals occupy?

Let \(k\) tend to infinity through integers. All logs are natural. Put
\[
 L=\log k,\qquad U=\sqrt{2L},\qquad Q=\prod_{p\le k}p .
\]
All \(p\) are prime. From \(ke^{U/2}<p\le ke^U\) select a random set
\(J\), including each \(p\) independently with probability \(k/(3p)\).
Set \(m_p=\lfloor p/(2k)\rfloor\). In \(\mathbb Z/Q\mathbb Z\) form
\[
 R_J=\left\{\sum_{p\in J} h_p p^{-1}:\ h_p\in\mathbb Z,\ |h_p|\le m_p\right\}.
\]

**Question.** Do there exist fixed \(c,\eta>0\) such that, for every
sufficiently large \(k\),
\[
                 \Pr\{|R_J|\ge e^{ck}\}\ge\eta\ ?
\]

## What is already available

With probability tending to one,
\[
 |J|\sim k/(3\sqrt{2L}),\qquad
 V_J=\prod_{p\in J}(2m_p+1)=e^{(1/4+o(1))k}.
\]
Let \(N_J\) count integer vectors \(|h_p|\le2m_p\) with
\(\sum_{p\in J}h_pp^{-1}=0\bmod Q\). For independent uniform digits
in the original box, let \(S_J\) be their sum modulo \(Q\). You may use
\[
 \log(V_J/N_J)\le \mathcal H(S_J)\le\log|R_J|
 \le\log(V_J/N_J)+|J|\log 3 ,
\]
where \(\mathcal H\) is Shannon entropy in nats. Thus the question asks
for a fixed exponential saving over the volume in the count of relations
on a set of samples of probability bounded below. Clearing denominators
on a subset with prime product below \(Q/k^3\) gives only order
\(k/\sqrt L\) in the logarithm. The empty sample alone has probability
\(e^{-\Theta(k/\sqrt L)}\), so an exponentially small unconditional
collision probability on the scale \(e^{-ck}\) is impossible.

## Why it matters

You may assume the following implication. A positive answer gives some
fixed \(a>\sqrt2\) such that, with \(H=\lfloor e^{3k}\rfloor\), every
sufficiently large \(k\) admits integers
\[
 H/4<n\le H/2,\quad 1\le d\le H/(2k),\quad Q\mid d,\quad (n,d)=1
\]
for which no prime through \(k\exp(a\sqrt L)\) divides any \(n+id\),
\(0\le i<k\). The known leading coefficient in this construction is
\(\sqrt2\). A fixed polynomial cutoff \(k^{1+\epsilon}\) and primality
are separate questions.

Prove or refute the probability bound. A useful partial result would
give \(\log |R_J|\gg f(k)k/\sqrt L\) with \(f(k)\to\infty\) on a set
of probability bounded below. Give the argument and identify the first
remaining loss.
