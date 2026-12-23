# Non-blind details for the near-linear endpoint candidate

This records the structural agent's non-blind check of the frozen
candidate `.melvyn/erdos-200-endpoint-nearlinear-candidate.md`. It is not
an independent blind review, a formal verification, or a resolution of
Erdős 200. In particular, a blind report on that candidate recorded a
gap. The inequalities below expand several steps that the report found
insufficiently justified; they should not be presented as changing that
report's verdict.

## Local exponential sum

For `p>k`, the endpoint bad set becomes the interval `{1,...,k-1}`
dilated by `Q/M` after inversion. Its normalized additive Fourier
coefficient `l1` norm is `O(log p)` uniformly in the nonzero dilation.
Subtracting the mean removes the zero frequency. For distinct shifts
`s_1,...,s_h`, the remaining phases are

    sum_i d_i/(u+s_i),      all d_i nonzero,

with `0^(-1)=0`. Theorem 1 of Eichenauer-Herrmann and Niederreiter,
[Bounds for exponential sums and their applications to pseudorandom
numbers](https://matwbn.icm.edu.pl/ksiazki/aa/aa67/aa6736.pdf), gives
the complete sum bound `(2h-2)sqrt(p)+h+1` for such distinct shifts
and a nonzero coefficient vector. Summing Fourier coefficients gives
the candidate's `h(K log p)^h p^(-1/2)` bound. This source applies
uniformly to the endpoint dilation; it does not transform the short
integer interval.

## Repeated differencing

Fix all shift parameters introduced in the first `j` iterations and
let `s_omega` denote the resulting `2^j` subset shifts. In the next
iteration take the periodic factor to be

    G_j(m)=product_{p|q_(j+1)} product_{omega in {0,1}^j}
               f_p(m+s_omega),

and let `F_j` be the product of all shifted factors from the remaining
blocks. Then `G_j` is `q_(j+1)`-periodic and `|F_j|,|G_j|<=1`.
The one-step inequality (5) of the candidate applies uniformly to
each history. Averaging over histories and applying Jensen yields

    T_j^2 <= E+2T_(j+1),        E=O(B^(-sigma/2)).

Put `D=T_J+E`. If `D<=1`, backward induction gives

    T_(J-i)<=C_i D^(1/2^i),   C_0=1,
    C_(i+1)=sqrt(1+2C_i)<=1+sqrt(2)<3.

The induction uses `E<=D<=D^(1/2^i)`. Hence
`T_0<=3D^(1/2^J)`; the constant does not grow with `J`.

## Collisions after completion

Complete the last correlation modulo `q_0`, at error at most `q_0/B`.
For uniform shift parameters modulo `q_0`, their reductions modulo the
different `p|q_0` are independent by CRT. If two distinct subset shifts
coincide modulo such a `p`, their difference is a nonzero linear form in
the shift parameters, because each `q_j` is coprime to `p`. A fixed
pair collides with probability `1/p`. The local average of the absolute
complete correlation is consequently at most

    p^(-1/3)+binom(2^J,2)/p <= p^(-1/4)

for large `k`, uniformly in `p`, since `2^J` is at most a fixed power
of `log k`. Each shift sampled from `[1,H]` has residue probabilities
at most `(1+q_0/H)/q_0`; therefore changing all `J` shift variables to
uniform residues costs at most `(1+q_0/H)^J<=2`. It follows that

    T_J <= q_0/B+2 q_0^(-1/4).

Together with `B^sigma<=q_0<=B^(2sigma)`, the recurrence and
`2^J<=(log k)^(1-epsilon)`, this gives the claimed moment decay.

## Polynomial coefficient norm

Let `N` be the number of sieve primes. In the centered squarefree basis,
the candidate's bracket polynomial satisfies

    ||A||_1 <= Delta^(-1) sum_{s<=ell} binom(N,s),
    ||1-W||_1 <= 1+mu+N.

Reducing `f_p^2` to `(1-2 beta_p)f_p+beta_p(1-beta_p)` does not increase
the `l1` coefficient norm. Thus the unnormalized lower bracket has norm
at most

    (1+mu+N) Delta^(-2) (sum_{s<=ell} binom(N,s))^2
      = exp(O(k(log log k)^2/log k)).

The analogous upper-bracket norm is no larger. The exponent in the
moment error `exp(-c k/(log k)^(1-epsilon))` dominates both this norm's
logarithm and `-log Delta`; their product is therefore `o(Delta)` even
before division by `Z^2`. This accounts for the normalization loss; it
does not independently establish the candidate's prime-density inputs.
