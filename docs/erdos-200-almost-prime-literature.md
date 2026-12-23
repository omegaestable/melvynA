# Almost-prime progressions and the growing-dimension range

The target is to exclude every \(k\)-term prime progression at height \(e^{Ck}\), for each fixed \(C>0\). This note distinguishes that exclusion from the existence of progressions with a bounded or slowly growing number of prime factors.

## An existing theorem that does apply at \(k\asymp\log N\)

Cheuk Fung Lau, [*On the Number of Prime Factors of Consecutive Integers*, arXiv:2604.15042v3](https://arxiv.org/html/2604.15042v3), Proposition 5.1, states that there is a constant \(C_0>0\) such that, for every sufficiently large \(x\), there is a random variable \(\mathbf n\) supported on integers in \([x,2x]\) for which, for every integer \(2\le j\le x^{1/100}\),
\[
\Pr(\Omega(\mathbf n+j)>C_0\log j)<\frac6{\pi^2j^2}.
\]
Here \(\Omega\) counts prime factors with multiplicity. The sum over \(j\ge2\) of the right-hand side is \(1-6/\pi^2<1\). By the union bound there is an integer \(n\in[x,2x]\) satisfying all these inequalities at once. This is also the paper's deduction in §5.

Consequently, for any fixed \(D>0\) and every sufficiently large integer \(k\), let \(x=e^{Dk}\). Since \(k+1\le x^{1/100}\), there exists a primitive \(k\)-term arithmetic progression
\[
n+2,n+3,\ldots,n+k+1,\qquad n\in[x,2x],
\]
at height at most \(2e^{Dk}+k+1\), whose every term has \(\Omega\le C_0\log(k+1)\). Its length is asymptotic to \((\log N)/D\) when \(N=2e^{Dk}+k+1\).

This is an exact application to growing length, not merely an asymptotic for a fixed number of forms. It does **not** contradict Erdős 200: for large \(k\), at least \(\lfloor k/2\rfloor\) of these consecutive numbers are even and greater than 2, so they are composite. The theorem does not ensure that any term is rough, or that \(\Omega=1\) for every term. This consequence may also be obtainable by simpler moment methods; no novelty or optimality is claimed. Lau is a recent preprint, and its proof has not been independently audited in this session. For the product-level restriction in its proof and why it does not yield the endpoint bound, see [the separate comparison](erdos-200-lau-growing-dimension.md).

## Fixed length versus a height bound

Green and Tao's [Theorem 1.1](https://people.maths.ox.ac.uk/~tillmann/GreenTao.pdf) gives, for each fixed \(k\), infinitely many \(k\)-term progressions of primes. In their [quantitative note](https://people.maths.ox.ac.uk/greenbj/papers/back-of-an-envelope.pdf), the stated upper bound for the first such progression is a tower of seven exponentials in \(k\). Multiplying each term by 2 gives a progression of exact semiprimes, with a common divisor 2 and at most twice that height. This is an existence upper bound vastly larger than \(e^{Ck}\); it neither supplies prime or semiprime progressions at \(k\asymp\log N\) nor excludes them there.

Grosswald's 1980 [original paper, p. 205](https://gdz.sub.uni-goettingen.de/fulltext/PPN243919689_0317/00000209?_format=xml), states an auxiliary almost-prime sieve result with an error constant depending on the dimension and factor parameter, and explicitly remarks that its displayed limiting analysis takes \(k\) fixed while the principal parameter grows. The linked text is degraded OCR, so we do not assert a more precise transcription of its theorem or an \(e^{Ck}\) height bound. It supplies no justified growing-\(k\) application in this check.

## The exact roughness and parity distinction

If \(1<n\le M\), \(y=M^\theta\), and every prime divisor of \(n\) exceeds \(y\), then
\[
\Omega(n)<1/\theta.
\]
Indeed, if \(s=\Omega(n)\), counting multiplicity, then \(n>y^s=M^{\theta s}\). Thus \(\theta\ge1/2\) forces \(n\) prime; \(\theta\ge1/3\) forces \(\Omega(n)\le2\), allowing both primes and semiprimes. In particular, an estimate showing only that every progression term is an almost prime with \(O(\log k)\) factors is much weaker than the roughness condition used in the endpoint sieve.

Maynard's [*Counting primes*, §3.2](https://www.mathunion.org/fileadmin/IMU/Prizes/Fields/2022/jm.pdf) describes the parity phenomenon for sieve data and identifies the classical prime \(k\)-tuple upper-bound loss \(2^kk!\) relative to the expected main term. This is an explanation of a limitation of specified sieve information, not a theorem that the explicit endpoint sieve cannot be analyzed: exact sieving to \(y\ge\sqrt M\) already distinguishes primes among terms above 1. The needed estimate remains a signed, endpoint-uniform bound on the dense large-conductor contribution over the positive interval, as stated in the [session record](../docs/erdos-200-session-2026-12-23.md).
