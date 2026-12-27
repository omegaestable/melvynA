# Erdős 200 · mathematical audit, 26 December 2026

**Unsolved.** Is the maximum length \(L(N)\) of a prime arithmetic progression with positive step ending at most \(N\) little-o of \(\log N\)? The leading coefficient remains 1. The [slab estimate](erdos-200-slab.md) bounds exceptions to a sufficient covering test. It still permits exponentially many exceptional residues.

## Which implications survive

**27 December update.** The [fixed-step test](erdos-200-signed.md) now
gives a separate route covering all admissible steps. The [finite-region
checks](erdos-200-target.md) include the padding argument, the larger-sieve
denominator and the obstruction to forcing identical residues. The earlier
slab and endpoint analyses below retain their original scopes.

Two local readers of the later multiscale argument supported a bound on the
exceptional fraction at \(B=1\) of
\(\exp[-(1/(8\log 2)-o(1))k(\log\log k)^2/\log k]\).
That still allows \(\exp((1-o(1))k)\) exceptions. For the separate early
endpoint argument they supported the logarithmic scale
\((X/\log X)\exp[-(a\log a-(a-1)\log(a-1)+o(1))k/\log k]\)
for prime endpoints in \((5X/4,3X/2)\) surviving through \(ak\), with
\(2.001\le a\le2.02\). This uses the analytic inputs in the stated forms,
including control of an exceptional character. It gives neither a uniform
relative asymptotic nor a result at \(2.05\). The repaired multiplier
approximation has reported error \(10^{-10}B^{-4}\). Its remaining signed
inequality still requires independent arithmetic input.

These are scoped reading reports from the local audit 6e01d677534e418c
(A, B and transfer revision). They supply leads to reconstruct, with no
automatic changes to the status of historical tasks or the root theorem.

For \(k\) primes starting at \(a\), necessarily \(a\ge k\), since otherwise the term at index \(a\) is \(a(1+d)\). Hence every prime \(p<k\) divides the step, as a multiple in the first \(p\) terms would exceed \(p\). At \(p=k\) the first term could equal \(p\). The prime number theorem applied to the compulsory product gives \(L(N)\le(1+o(1))\log N\).

Suppose little-o fails. Retain the final \(k=\lfloor n/2\rfloor\) terms of unbounded \(n\)-term examples at height \(M\le\exp(Cn)\). Each retained term exceeds \(M/2\) and eventually \(M^\theta\) for fixed \(1/2<\theta<1\). Every prime through \(k\) divides the step. Increasing the fixed height constant accommodates the shortening. Conversely, unbounded such examples violate little-o. Thus one must handle all positive \(B\) in the [endpoint reduction](erdos-200-prime-endpoint.md). Resolving \(B=1\) alone leaves a gap.

The December 26 opening proposed a weighted average below \(1/N\). Its own estimate on the actual interval falls short. The finite-region council split the starts into long and short ranges. Neither its density bound nor the pointwise council's restatement excludes one exceptional pair. For the [weighted program](erdos-200-weighted-program.md), conditional on the claimed error \(|S-T|\le0.01\) with \(T\) a nonnegative integer, \(S<1/2\) is equivalent to \(T=0\). Optimizing the filter alone cannot bridge this gap.

The later Astra consultation proposed a construction delaying the first hit to about \(2.05k\), a signed high-rank test and a multiplicative covering problem. The construction remains unverified, particularly its treatment of exceptional characters and closely spaced frequencies. A first hit above a linear threshold does not establish avoidance through \(k^2\). For the rank test, \(8(0.12)<1\) and \(1+1.19-0.12=2.07<\log 8\) check the numerical margins only. The tail and signed sum still need proofs.

## An intermediate result on covering

Write \(Q=\prod_{p\le k}p,\ X=(k-1)Q\). For \(B=1\), \(1<M/X\le2+o(1)\). Use Astra's eleven covering intervals, one for each endpoint bin \(1+0.1i\le M/X\le1.1+0.1i\), \(0\le i\le10\). Put \(a=0.15+0.1i\). Then \(J=[aX,(a+0.8)X]\subset[M-X,M-Q]\) for large \(k\), since each outer margin before subtracting \(Q\) is at least \(0.05X\). A representation \(uw\equiv M\bmod Q\) in \(J\), with \(2\le u\le k^8\) and \(w\ge2\), makes some \(M-jQ\) composite. A prime divisor of \(u\) exceeds \(k\) because \(M\) is a unit modulo \(Q\).

The [host derivation](erdos-200-slab.md) uses a second moment over common translates within the slab. It leaves at most
\[
 Q\exp(-(1/2-o(1))k\log\log k/\log k)
\]
uncovered units per bin. The proof stops where distinct reduced frequencies at denominator above \(\sqrt Q\) can be closer than \(1/Q\). Try to beat the coefficient \(1/2\) by controlling these close pairs with their signs, or prove that no uncovered unit lifts to a surviving prime endpoint in its bin. A better fixed coefficient still permits exceptions. No novelty claim is made.

Inkling and GLM independently passed the standalone statement and derivation in journal 0d1127da3c7a4977, with the original question and manuscript digest cc13938e7ea09b8f0708a6ecb160855d5c4a043b41982d11c5ef148f7ce3189f (UTF-8, LF, outer whitespace stripped). One report additionally wrote \(j<t\), which need not hold. The proof only uses \(|j-j'|<t\) for the consecutive indices. These are scoped votes. There is no Lean or TeX build.

## Source limits and a finite control

The [literature checkpoint](erdos-200-literature-2026.md) and [primorial-step sources](erdos-200-primorial-step-literature.md) distinguish fixed lengths, variable steps and prescribed endpoints. [Elsholtz, Theorem 1](https://www.math.tugraz.at/`elsholtz/WWW/papers/papers07ktuplelogN.pdf) handles logarithmically many shifts, but the bound on starts grows. [Yamada, Theorem 2](https://arxiv.org/abs/2312.16090) gives a leading factor \(2e^\gamma>1\) for the primorial step. [Garaev and Shparlinski](https://arxiv.org/abs/2304.07953) preclude a uniform local inverse-sum saving over the entire exponential range. Cancellation across frequencies and primes remains open. The search is not exhaustive.

Run `melvyna endpoint-scan`. At \(k=13\) the interval \((5X/4,7X/4]\) contains 13,636 prime endpoints. Of these, 538 avoid hits through \(2k\), one avoids hits through \(k^2\), and none has all terms prime. The unique middle survivor is \(627947\). At index 1 the term is \(461\cdot1297\), while the smallest hit is \(173\) at index 3, giving \(173\cdot3109\). These are distinct notions of first failure. Exhausting these finite bins cannot prove an eventual assertion.

## Handoff evidence

Paused campaign 70f01f10a53740e4 had four oversized requests, including a post-consultation Sol step whose failure did not appear as the general handoff error. The full proposal, cumulative student packets and structured team messages competed for the same allowance. New exchanges keep Kimi reports and student developments once. Whole uncited background notes can be omitted under pressure with hashes retained.

With those private journals available, `python -m examples.erdos200.replay_handoffs` reconstructs the minimum mandatory inputs with the static bibliography. It checks serialized sizes without dispatch. Future generated text, live search leads and optional notes will change them.

| Journal | Step | Rejected bytes | Reconstructed bytes |
| --- | --- | ---: | ---: |
| de8420f2b8504f59 | Astra | 98,078 | 71,540 |
| 2f835ba0fac3466c | Sol development | 97,382 | 65,377 |
| c6274b2914b440cb | Sol after Astra | 127,679 | 87,074 |
| f64dca1b1660499d | Astra | 105,840 | 71,327 |

All four fit 96,000 bytes in this replay. This establishes capacity only. Live speed and mathematical yield remain unmeasured.
