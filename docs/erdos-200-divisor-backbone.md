# A shared prime backbone for short endpoint slices

**Status.** Elementary reduction by the structural agent,
23 December 2026. The generalized local-candidate and backbone
statement received blind passes from DeepSeek V4.1 Flash and Inkling 2
Small in run c5a3a966cfcc4ba2, with a 24,576-token ceiling per
reviewer. The report is qualified: Inkling made a false extra claim
about rejected residues, although it subsequently reconstructed the
correct equivalence for surviving residues. The error and an exact
counterexample are recorded below. The frozen mathematical packet has
SHA-256 92fc6a95fcab762c694edb28372fefd4fff36b14c8a8ce820d3db835ec92ef40.
Actual review cost is unknown. No formal verification was performed.
This is a pointwise certificate, not an unconditional exclusion or a
solution of Erdős 200.

Let `M` be prime, `0<theta<1`, `Q=product_{p<=k}p`, and

    B=floor((M-floor(M^theta)-1)/((k-1)Q)) >= 1.

Let `p=k+g` be the least prime above `k`, assume `B<p` and `gB<p`,
and put `t_0` for the least positive residue `-M Q^(-1) mod p`.
For large `k`, `M^theta>p` and `p<M`.

A prime progression at a difference `m`, `1<=m<=B`, must avoid `p`.
The nonzero locally permitted residues are
`m=-M(uQ)^(-1) mod p`, `1<=u<=g`. Thus `mu=t_0 mod p`; since
`mu<=gB<p` and `1<=t_0<p`, it follows that `mu=t_0` in the integers.
Define the exact local candidate set

    D={m:m|t_0, m<=B, t_0/m<=g}.                            (1)

If `D` is empty the slice is excluded. If it is nonempty, put

    h_0=lcm(D),    m_0=min(D),
    r=1+floor((k-1)m_0/h_0).

Then `h_0|t_0` and every candidate progression contains all `r` terms

    M-j Q h_0,     0<=j<r.                                   (2)

Indeed, for each `m in D`, the common term at index `j` appears in the
original progression at index `j h_0/m<=k-1`. It is therefore greater
than `M^theta`. Consequently the number `T` of prime progressions in
the slice satisfies

    T <= |D| 1_{all terms in (2) prime} <= tau(t_0).          (3)

If any term in (2) is composite, (3) excludes all candidate multipliers
at once. Since `h_0<=t_0<=g m_0`,
`r>=1+floor((k-1)/g)`. Every prime factor of `h_0` is at most `k`:
`h_0<=t_0<p` and `p` is the next prime after `k`. Thus the backbone
difference `Qh_0` is `k`-smooth and
`Qh_0/phi(Qh_0)=Q/phi(Q)`.

If `|D|=1`, then `h_0=m_0` and the backbone is the entire unique
candidate progression; backbone primality is equivalent to a survivor.
If `|D|>=2`, `h_0/m_0>=2`, so the backbone is strictly shorter. Its
primality is then necessary, not generally sufficient.

## An exact two-candidate example

Take `k=8`, `Q=210`, `p=11`, `g=3`, `theta=3/4`, and prime `M=3463`.
Integer comparison gives `floor(M^theta)=451`, so
`B=floor((3463-451-1)/(7*210))=2` and `gB=6<11`. Since
`Q=1 mod 11` and `M=9 mod 11`, we have `t_0=2`. Thus

    D={1,2},      h_0=2,      r=4.

The backbone begins `3463,3043,...`, and `3043=17*179` is composite.
It occurs at index 2 for `m=1` and index 1 for `m=2`, so it eliminates
both locally allowed multipliers. This finite example does not prove a
uniform exclusion.

## Simultaneous near-k primes

For fixed `epsilon>0`, suppose `B<=k^(0.475-epsilon)`, and let `P`
be the primes in `(k,k+ceil(k^0.525)]`. For all large `k`, every
`p in P` has `(p-k)B<p`. Set `t_p=[-M Q^(-1)]_p` to be its least
positive residue. Any survivor must satisfy `t_p=m u_p` in integers
with `1<=u_p<=p-k`. If any `t_p>(p-k)B`, the slice is excluded.
Otherwise the exact set satisfying all selected local tests is

    {m:m divides gcd_{p in P}t_p, m<=B,
          t_p/m<=p-k for every p in P}.

This exact gcd description works for any nonempty finite set P of
primes p>k with p<M^theta and (p-k)B<p. If P contains the least
prime above k and the set D_P above is nonempty, define
h_P=lcm(D_P), m_P=min(D_P), and r_P=1+floor((k-1)m_P/h_P).
The same derivation shows that every candidate contains
M-jQh_P for 0<=j<r_P. Also h_P divides every t_p, so the
least-prime argument still makes Qh_P k-smooth. If D_P is empty,
the selected local tests already exclude the slice.

As a finite illustration, k=13, Q=30030, M=1085317, theta=3/5
give floor(M^theta)=4181 and B=3. For p=17 and 19, the residues
t_p are 6 and 2, respectively, and the exact combined candidate
set is {2}. Its index-6 term is
M-6Q*2=724957=199*3643, so this endpoint slice is excluded.
The test file checks the cutoff, endpoint primality and both local
candidate sets using exact arithmetic.

The final-page quantitative bound in Baker--Harman--Pintz,
[*The difference between consecutive primes, II*](https://www.cs.umd.edu/~gasarch/BLOGPAPERS/BakerHarmanPintz.pdf),
gives `|P| >> k^0.525/log k`. The formula does not prove that the gcd
candidate set is empty or that its common backbone is composite.

## Remaining obstruction

The usual Brun--Titchmarsh bound applied to (2) does not force a
composite: it gives only
`(2e^gamma+o(1)) r log k/log r` prime terms, which exceeds `r` when
`r<=k`. The prime-gap bound gives `r>>k^0.475`, but not a sufficient
constant improvement. An infinite family of entirely prime backbones
at `M<=exp(Ck)` with bounded `g` would itself contradict Erdős 200,
because then `r` is a positive fraction of `k`. No such family or
universal backbone-compositeness theorem is established here.


## Blind-review qualification

Inkling's report incorrectly asserted that a rejected multiplier m
must divide t_p with a large quotient. That is not used in the proof:
integer equality m v=t_p follows only for an allowed multiplier,
where v<=p-k and m v<p. An exact counterexample to the extra
assertion is k=8, Q=210, p=11, M=3541, theta=3/4, B=2,
t_p=1, m=2. This m does not divide t_p, yet its index-5 term
M-5Qm=1441=11*131 is divisible by p. The test file verifies all
hypotheses. The independent DeepSeek report used the correct
surviving-residue equivalence throughout.
