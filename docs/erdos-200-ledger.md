# Prime progressions | current research ledger

**Open.** If \(A(X)\) is the greatest length of an increasing arithmetic progression of primes at most X, prove or refute \(A(X)=o(\log X)\). The [fixed-step reduction](erdos-200-sparse-hits.md) requires exclusion of every survivor for every fixed \(C>1\). One exceptional step can matter.

**Next assignment — [P21](../examples/erdos200/polynomial-cutoff.md).** Seek a fixed polynomial gain in the cutoff. A meaningful intermediate result would improve the coefficient of \(\sqrt{\log k}\) beyond \(\sqrt2\). This is a construction problem. A rough progression can have composite terms. Success here would not settle the prime progression question.

The five entries below consolidate nine standalone answers. They are mathematical proposals checked in the working session, pending independent review. A supplied premise in a follow-up remains conditional on its source. Run identifiers locate the full derivations under the private runs directory. Only the individual prompt goes to the solver.

Write \(L=\log k,\ \tau=k/L,\ Q=\prod_{p\le k}p,\ X=(k-1)Q\). In the endpoint problems \(B=1\) means \(\lfloor(M-\lfloor M^\theta\rfloor-1)/X\rfloor=1\) with M prime and \(1/2<\theta<1\).

## P21 — Polynomial cutoff

For \(H=\lfloor e^{3k}\rfloor\), the proposed construction reaches
\(z=k\exp(\sqrt{2L}+\gamma-1/3-\eta)\) for every fixed \(\eta>0\).
It uses \(H/4<n\le H/2\), \(d=Qr\le H/(2k)\) with r prime and \((n,d)=1\). The full numerator interval preserves divisibility information on Fourier labels after averaging over r. This improves the constant in the exponent by \(1/2\). The [almost-every-step result](erdos-200-rough-steps.md) has different quantifiers and remains separate.

At \(z=k^{1+\epsilon}\) the entropy cost is \(2(\epsilon-\log(1+\epsilon))kL+O_\epsilon(k)\). The extra saving is only \(\epsilon k/(1+\epsilon)\) in the exponent. A maximum character bias times the full Fourier norm fails for every signed witness positive in mean and nonpositive off the good set. This does not preclude signed cancellation.

**Gap.** Obtain a fixed \(\epsilon>0\) for all large k or disprove existence. Seek a change in the leading cost or a different construction. Avoid another constant-term optimization.

**Sources.** Astra 7dc8c145e7274d4a (entropy and obstruction), 5ea8f9ef8b0c48aa (full interval and improved cutoff).

## P11 — Coverage of individual units

For each unit r modulo Q and each of the eleven intervals \([(0.15+0.1i)X,(0.95+0.1i)X]\), ask whether some \(r+tQ\) there has a prime divisor in \((k,k^8]\). The [density bound](erdos-200-slab.md) already permits exceptional units. Sol also obtains many witnesses for typical units and confines all failing bins of any unit to a cyclic triple. Two short flanking products characterize failure through \(1.05k\).

Failures can persist through \(2.012k\) even preserving the initial pattern through \(7k/4\). For an actual failure through \(k^8\), every lift \(r+vQ\), \(k^2\le v\le k^8\), has at most \(k/L-(0.683424\ldots+o(1))k/L^2\) distinct prime factors. Sparse translates for primes in \((7k/4,12k/5]\) lie in at most two intervals of length \(2k\). The construction does not guarantee a prime in the corresponding endpoint bin.

**Gap.** Force a hit in the same bin above \(2.012k\) or extend avoidance through \(k^8\) for unbounded k. Couple several lifts of one residue. A different bin or better density alone cannot close this.

**Sources.** Sol 0195a2a890d9451c (moments), 365fa807932f4038 (triple and flanks), Astra e6fbc27bbbc740f2 (lifting and geometric restrictions).

## P23 — Uniform exclusion

For \(H=\lfloor e^{Ck}\rfloor,\ Q\mid d,\ 0<(k-1)d\le H/2\), the signed residual in the [fixed-step reduction](erdos-200-sparse-hits.md) differs from the number of all-prime starts in \((\sqrt H,H-(k-1)d]\) by at most \(\exp(-sk+o(k))\) for fixed \(s>0\). The square-sieve upper bound still allows \(\exp(Ck-o(k))\) starts.

A survivor forces the weighted Ramanujan sum over reduced fractions in P23 to exceed \(\exp((C+1)k)\), with denominator \(>H\) and at most \((8C+8+o(1))k/\log\log k\) prime factors. No unbounded family satisfying the reverse inequality has been shown.

For smooth steps in \([H/(4k),H/(2k)]\), the weaker odd-residue test can be automatic. If \(q=2^{v_2(d)}\le k^2\), take \(a=d/q\). It is odd but shares factors with d. For \(p>k^3\) and \(0\le t\le k/4\), the phase distance is at least \(1/q-k/(4p)>k/(4p)\). Every kernel is nonpositive. In the energy expansion this one residue contributes at least \(\exp((3C+4+o(1))k)\), whereas denominators through H cost at most H. This issue does not apply to averaging over units.

**Gap.** Prove an actual uniform exclusion or unconditionally exclude an explicit infinite family. One test is \(d=Q2^{\lfloor\log_2(H/(2kQ))\rfloor}\). A definition by an unproved balance condition does not establish a family.

**Sources.** Astra 0850dd519cdc4c9c (absolute error and sieve), b924f3e9081e48d3 (fraction obstruction), host check of the odd-residue test.

## P04 — One-step endpoints

The positive floor \(J\ge1/(2\lfloor k/2\rfloor)\) is equivalent to compositeness of some \(M-jQ,\ 1\le j<k\). The stronger relative floor concerns \(J_0\sim e^{-\gamma}k^2/(4L)\). For the full family \(J/J_0\to1\) in density. For either family the number with \(J<b_\beta k\) is \(O_\beta((X/W)e^{-\beta\tau\log L})\) for every fixed \(0<\beta<1/2\) and suitable \(b_\beta>0\). Here \(W=1\) generally. In the restricted family \(5X/4<M<3X/2\), no hit occurs through \(2.001k\), and \(M\equiv-Q\bmod W\) for \(W=\prod_{k<p\le k+\lfloor\sqrt k/(4L^2)\rfloor}p\). This last exception count is absolute.

**Gap.** Exclude an individual all-prime endpoint. A sequence with \(J/J_0\to0\) would disprove a uniform relative floor without necessarily refuting positivity. P02 gives a different representation of the positivity test once the filter error is controlled.

**Source.** Sol 7bba45d684cb44ec.

## P15 — Rough endpoints, including P17

Put \(A_k=\sum_n w(n/X)\) over starts with no prime through \(k^3\) dividing any \(n-jQ,\ 0\le j<k\), using the P15 bump on \((1.2,1.6)\). The signed high-frequency sum equals \(A_k/(\delta X)+O(e^{(0.05+o(1))k})\), where \(\delta=\prod_{p\le k}(1-1/p)\prod_{k<p\le k^3}(1-k/p)\). The target threshold for \(A_k\) is \(\delta X e^{0.08k}=\exp(-(\log3-1.08+o(1))k)\).

**Gap.** One P17 integer in \([1.21X,1.59X]\) for unbounded k would refute P15. Its primality is unnecessary. Ruling out that interior alone leaves the boundary weights uncontrolled. Use P17 as the construction test within P15. P13 has a smaller cutoff and a prime endpoint requirement.

**Source.** Sol a3e392f14ee64de6.
