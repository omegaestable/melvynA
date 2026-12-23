# Focused endpoint run: checked gaps

Live research run `40295f86326e4ede` gave the fixed-prime-endpoint task to
the approved worker hierarchy. Its Kimi postdoc reported **BLOCKED** on
the signed multi-prime, large-conductor contribution. The run finished
**partial**: one independent review reported a gap, while the other had no
visible answer. The following are host and structural-agent checks, not
blind certifications of a solution.

The strategy's exact-support display omits the zero-frequency factors of
all sieve primes outside the support, although a later singleton formula
uses them. This is a real normalization inconsistency in that strategy
note; it is not a counterexample to the correctly normalized formula. For
example, take \(k=3\), prime endpoint \(M=211\), \(y=\lfloor M^{3/5}\rfloor=24\)
and \(B=15\). The sieve primes are \(5,7,11,13,17,19,23\), and
\(\Delta=1215/5681\). For support \(\{7\}\), the sum of the unweighted
local deviations is \(2/7\), while its contribution to the full product
is \((\Delta/(5/7))(2/7)=486/5681\). The outside zero modes are essential.
The postdoc endorsed the later normalized singleton formula without
identifying the strategy's inconsistent earlier definition.

The same strategy bounds \(1/\rho_p\) by a uniform constant near
\(p=k\), which is false: when \(k=p-1\) for a prime \(p\),
\(1/\rho_p=p/2\). The singleton estimate is nevertheless repairable
using \(1/\rho_p\le p\), as in [the endpoint note](erdos-200-prime-endpoint.md).
The completed blind report also noted that the frozen task supplied only
an aggregate small-conductor estimate, while the manuscript used an
absolute-value aggregate. [The independently audited lemma](erdos-200-low-conductor.md)
does provide the latter, but that stronger statement was not explicit in
this run's frozen task; it cannot be silently read into that task.

The manuscript's singleton counting line also omits the main term in the
bad-class count. The correct statement is
\(\#\text{bad}=B(k-1)/p+O(k)\), hence
\(\sum_{m\le B}(f_p(m)-\rho_p)=O(k)\). An undefined \(p_0\) in one
display should be the cutoff \(y\). Finally, a condition written merely
as \(\Re R<1-o(1)\) does not specify enough slack relative to the
remaining error to exclude the integer count one. A safe sufficient
condition is \(\Re R\le1-\delta\) for fixed \(\delta>0\), or an
explicit inequality that dominates the actual error; \(R=o(1)\) is also
sufficient. These repairs do not supply the missing estimate.
Likewise, a single finite survivor refutes only a particular finite
exclusion. Refuting the asymptotic prime-progression assertion requires
survivors for unbounded lengths with one fixed height constant \(C\).

The manuscript also says an absolute Parseval-bound expression is too
large, but describes the number of primes only with an upper bound. The
structural agent supplied a lower test: \(B\ge1\) forces
\(\log M\ge(1-o(1))k\), so \((y/2,y]\) contains at least
\(e^{(\theta-o(1))k}\) primes. Supports of exactly \(k\) of those primes
have conductor greater than \(B\), and each local Parseval factor is at
least \(\sqrt{k-1}\). The sum of the displayed absolute *upper bounds*
over just these supports is therefore \(e^{\Omega_\theta(k^2)}\).
This shows that this particular absolute-summation estimate cannot close
the proof; it is not a lower bound for the actual signed contributions.

The surviving conclusion is a reduction: after the zero mode, all
singletons and the separately controlled small-conductor groups, a
survivor would require a substantial signed contribution from the
remaining large-conductor groups. No such contribution has been bounded
or shown to occur. The concrete next test proposed by the postdoc is to
sum groups in dyadic conductor shells before applying absolute values,
while keeping the actual positive interval and the prime endpoint fixed.
