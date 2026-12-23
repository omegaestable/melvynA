# Low-conductor Fourier lemma

**Status.** Frozen candidate SHA-256
`b26b568ca79298c9683359e969d438cbe8ad9efd4806eb0e803c5f0fb935b4a0`
received two independent blind passes in `9d9d50b3e5a84191`. The lemma is
conditional on the stated density and interval hypotheses. It does not
control larger conductors or solve Erdős 200. The test suite checks the
outside-support zero-mode and Parseval normalization on small examples;
there is no formal proof or novelty assessment.

Let k tend to infinity. Let P be any finite set of primes p>k, and at each p let f_p: Z/pZ -> {0,1} have exactly k-1 zeros. Put rho_p=1-(k-1)/p, Delta=prod rho_p, and F=prod f_p. Let B be a positive integer with B<=exp(D k), for a fixed D, and suppose log Delta<=-(1+o(1)) k log k uniformly. Expand F into its CRT Fourier series, and let E_S be the sum over 1<=m<=B of all Fourier terms whose exact nonempty prime support is S. Its conductor is q_S=prod_{p in S}p.

Claim: sum_{S nonempty, q_S<=B}|E_S|=o(1) uniformly.

Proof: Every local nonzero Fourier coefficient has absolute value at most (k-1)/p, and every prime outside S contributes its zero-frequency factor rho_p. The exact-support frequencies are primitive residues v modulo q_S. For every q,B>=1, the elementary geometric-series estimate gives sum_{v=1}^{q-1}|sum_{m=1}^B exp(2 pi i vm/q)| <= C q(1+log B), with absolute C: when B<=q, split min(B,q/(2v)) at v~q/B; when B>q, use the harmonic bound q log q<=q log B. Therefore |E_S| <= C Delta(1+log B) prod_{p in S} (k-1)/rho_p.

Because rho_p=(p-k+1)/p>=1/p and p>k, the product is at most k^{|S|}q_S<=q_S^2<=B^2. There is at most one prime support per squarefree conductor, so at most B such supports. Thus the total is at most C Delta(1+log B)B^3=o(1), by the given bounds. This lemma makes no claim about supports with conductor greater than B.
