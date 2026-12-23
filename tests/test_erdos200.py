"""Finite checks for the Erdős 200 partial arguments, independent of asymptotics."""

from fractions import Fraction as F
from itertools import combinations, pairwise, product
from math import comb, gcd, isqrt, prod

from examples.erdos200.primitive_rough import primality, solve


def test_complete_period_offset_moment():
    k, endpoint, primorial = 4, 47, 6
    sieve_primes = (5, 7)
    period = prod(sieve_primes)
    occupancy = [
        sum(all((endpoint - j * primorial * m) % p for p in sieve_primes) for j in range(1, k))
        for m in range(period)
    ]
    for r in range(k):
        exact = sum(comb(count, r) for count in occupancy)
        predicted = period * comb(k - 1, r) * prod(F(p - r, p) for p in sieve_primes)
        assert exact == predicted


def test_average_density_when_difference_shares_sieve_primes():
    k, max_difference = 8, 50
    band = (11, 13)
    density = prod(F(p - k, p) for p in band)
    relative_densities = []
    for m in range(1, max_difference + 1):
        local_density = prod(F(p - k, p) for p in band if m % p)
        omitted_factor = prod(F(p, p - k) for p in band if m % p == 0)
        assert local_density == density * omitted_factor
        relative_densities.append(omitted_factor)
    assert sum(relative_densities) <= max_difference * (max(p - k for p in band) + 1)


def test_ten_prime_progression_with_a_single_candidate_difference():
    k, endpoint, primorial, cutoff = 10, 2089, 210, 98
    assert cutoff**5 <= endpoint**3 < (cutoff + 1) ** 5  # theta = 3/5
    interval = (endpoint - cutoff - 1) // ((k - 1) * primorial)
    terms = tuple(endpoint - j * primorial for j in range(k))
    is_prime = primality(endpoint)
    assert interval == 1
    assert min(terms) > cutoff
    assert all(is_prime[n] for n in terms)


def test_small_endpoint_refutes_uniform_complete_period_count():
    k, endpoint, primorial = 17, 8984981, 510510
    assert all(endpoint % d for d in range(2, isqrt(endpoint) + 1))
    cutoff = isqrt(isqrt(endpoint**3))
    interval = (endpoint - cutoff - 1) // ((k - 1) * primorial)
    assert interval == 1
    band = (19, 23)  # The primes in (k, 3k/2].
    density = prod(F(p - k + 1, p) for p in band)
    allowed = [
        m
        for m in range(interval + 1)
        if all((endpoint - j * primorial * m) % p for p in band for j in range(1, k))
    ]
    assert allowed == [0]
    assert len(allowed) > 2 * interval * density == F(42, 437)


def test_bernoulli_bracket_and_norm_identities():
    beta = (F(4, 7), F(4, 11), F(4, 13), F(4, 17), F(4, 19))
    degree = 2
    indices = range(len(beta))
    supports = [subset for size in range(degree + 1) for subset in combinations(indices, size)]

    def weight(bits):
        return prod(b if bit else 1 - b for b, bit in zip(beta, bits, strict=True))

    def polynomial(bits):
        return sum(prod((beta[i] - bits[i]) / (1 - beta[i]) for i in subset) for subset in supports)

    states = tuple(product((0, 1), repeat=len(beta)))
    z = polynomial((0,) * len(beta))
    delta = prod(1 - b for b in beta)
    for bits in states:
        w = sum(bits)
        square = (polynomial(bits) / z) ** 2
        assert (1 - w) * square <= int(w == 0) <= square
    norm = sum(weight(bits) * polynomial(bits) ** 2 for bits in states)
    at_most_degree = sum(weight(bits) for bits in states if sum(bits) <= degree)
    at_degree = sum(weight(bits) for bits in states if sum(bits) == degree)
    weighted_norm = sum(weight(bits) * sum(bits) * polynomial(bits) ** 2 for bits in states)
    assert norm == z == at_most_degree / delta
    assert weighted_norm <= sum(beta) * at_degree / delta


def test_endpoint_bonferroni_crt_count():
    k, endpoint, primorial, positions, degree = 5, 999983, 30, 2, 4
    cutoff = isqrt(isqrt(endpoint**3))
    interval = (endpoint - cutoff - 1) // ((k - 1) * primorial)
    sieve_primes = (7, 11, 13, 17, 19, 23)
    roots = {
        p: {endpoint * pow(j * primorial, -1, p) % p for j in range(1, positions + 1)}
        for p in sieve_primes
    }
    assert all(len(classes) == positions for classes in roots.values())
    incidences = [sum(m % p in roots[p] for p in sieve_primes) for m in range(1, interval + 1)]
    survivors = sum(count == 0 for count in incidences)
    truncated = sum(
        (-1) ** s * sum(comb(count, s) for count in incidences) for s in range(degree + 1)
    )
    assert survivors <= truncated
    period_prediction = interval * sum(
        (-1) ** len(subset) * prod(F(positions, p) for p in subset)
        for s in range(degree + 1)
        for subset in combinations(sieve_primes, s)
    )
    crt_error = sum(comb(len(sieve_primes), s) * positions**s for s in range(degree + 1))
    assert abs(truncated - period_prediction) <= crt_error


def test_semiprime_parity_model_in_three_positions():
    # Each position independently chooses a prime or a semiprime. These
    # ordered tuples are not arithmetic progressions.
    endpoint, cutoff = 1009, 253
    prime_choices = (907, 853, 787)
    semiprime_factors = ((29, 31), (23, 37), (19, 41))
    is_prime = primality(endpoint)
    assert is_prime[endpoint]
    assert all(is_prime[n] and cutoff < n < endpoint for n in prime_choices)
    assert all(is_prime[p] and 18 < p < cutoff for pair in semiprime_factors for p in pair)
    semiprime_choices = tuple(prod(pair) for pair in semiprime_factors)
    families = ([], [])
    for bits in product((0, 1), repeat=3):
        values = (endpoint,) + tuple(
            semiprime_choices[j] if bit else prime_choices[j] for j, bit in enumerate(bits)
        )
        families[sum(bits) % 2].append(values)
    for family in families:
        assert len(family) == 4
        for values in family:
            assert all(a > b > cutoff for a, b in pairwise(values))
            assert all(gcd(a, b) == 1 for a, b in combinations(values, 2))
    assert sum(all(is_prime[n] for n in values) for values in families[0]) == 1
    assert sum(all(is_prime[n] for n in values) for values in families[1]) == 0
    for n_positions in range(3):
        for positions in combinations(range(1, 4), n_positions):
            projections = [
                sorted(tuple(values[j] for j in positions) for values in f) for f in families
            ]
            assert projections[0] == projections[1]


def test_periodic_measure():
    primes = (3, 5, 7, 11)
    rho = (F(2, 3), F(1, 5), F(3, 7), F(10, 11))
    t = tuple(F(1, p) for p in primes)
    tilted = tuple((1 - u) * r for u, r in zip(t, rho, strict=True))
    level = 35
    masks = [
        [i for i in range(4) if mask >> i & 1]
        for mask in range(16)
        if prod(p for i, p in enumerate(primes) if mask >> i & 1) <= level
    ]

    def mass(x, rates):
        return prod(r if b else 1 - r for b, r in zip(x, rates, strict=True))

    # Rational bound using the unrelaxed product in the kernel estimate.
    delta = 1 / (
        level
        * prod(
            (1 + u * r / (1 - r)) * (1 + u * v / (1 - v))
            for u, r, v in zip(t, rho, tilted, strict=True)
        )
    )
    weights = {}
    for x in product((0, 1), repeat=4):
        kernel = sum(prod((tilted[i] - x[i]) / (1 - tilted[i]) for i in subset) for subset in masks)
        weights[x] = mass(x, rho) + delta * (int(not any(x)) - mass(x, tilted) * kernel)
    assert min(weights.values()) >= 0
    assert weights[0, 0, 0, 0] >= delta
    for subset in masks:
        assert sum(w for x, w in weights.items() if all(x[i] for i in subset)) == prod(
            rho[i] for i in subset
        )


def test_periodic_measure_lifts_prime_powers():
    primes, rho, level = (5, 7), (F(2, 5), F(2, 7)), 6
    tilted = tuple((1 - F(1, p)) * r for p, r in zip(primes, rho, strict=True))
    delta = F(1, level) / prod(
        (1 + F(1, p) * r / (1 - r)) ** 2 for p, r in zip(primes, rho, strict=True)
    )

    def mass(bits, rates):
        return prod(r if bit else 1 - r for bit, r in zip(bits, rates, strict=True))

    period = 420  # lcm(1,...,6) times the additional sieve prime 7.
    weights = []
    for m in range(period):
        bits = tuple(int(m % p in {1, 2}) for p in primes)
        kernel = 1 + (tilted[0] - bits[0]) / (1 - tilted[0])
        atom = mass(bits, rho) + delta * (int(not any(bits)) - mass(bits, tilted) * kernel)
        counts = prod(2 if bit else p - 2 for p, bit in zip(primes, bits, strict=True))
        weights.append(atom / (12 * counts))
    assert all(weight >= 0 for weight in weights)
    assert sum(weights) == 1
    for q in range(1, level + 1):
        for residue in range(q):
            assert sum(weights[residue::q]) == F(1, q)
    assert (
        sum(
            weight
            for m, weight in enumerate(weights)
            if m % 5 not in {1, 2} and m % 7 not in {1, 2}
        )
        >= delta
    )


def test_rough_progression_indicators():
    for k, d in [(4, 6), (6, 30), (9, 210)]:
        for p in (11, 13, 17, 19, 23):
            bad = {-i * d % p for i in range(1, k + 1)}
            assert len(bad) == k
            for t in range(p):
                inverse = pow(t, -1, p) if t else 0
                assert (inverse in bad) == any((1 + i * d * t) % p == 0 for i in range(1, k + 1))


def test_pair_sieve_density_and_divisor_distribution():
    # Exact finite check of both the two-variable local count and the
    # Bernoulli distribution used for the divisor-weight median.
    for k, primes in [(3, (5, 7)), (4, (5, 7, 11, 13)), (5, (7, 11, 13, 17, 19, 23))]:
        beta = tuple(F(k * (p - 1) + 1, p * p) for p in primes)
        for p, rate in zip(primes, beta, strict=True):
            bad = sum(
                any((a + i * m) % p == 0 for i in range(k)) for a in range(p) for m in range(p)
            )
            assert F(bad, p * p) == rate

        weights = tuple(rate / (1 - rate) for rate in beta)
        normalization = prod(1 + w for w in weights)
        for bits in product((0, 1), repeat=len(primes)):
            weighted = prod(w for w, b in zip(weights, bits, strict=True) if b) / normalization
            bernoulli = prod(rate if b else 1 - rate for rate, b in zip(beta, bits, strict=True))
            assert weighted == bernoulli


def test_primitive_rough_composite_example():
    terms = (841, 871, 901, 931, 961)
    witnesses = (29, 13, 17, 7, 31)
    assert all(b - a == 30 for a, b in pairwise(terms))
    assert gcd(terms[0], 30) == 1
    for n, p in zip(terms, witnesses, strict=True):
        assert 1 < p < n and n % p == 0
        assert all(n % q for q in (2, 3, 5))
    for i, n in enumerate(terms):
        assert all(gcd(n, other) == 1 for other in terms[i + 1 :])


def test_bounded_search_against_direct_enumeration():
    # This second enumeration tries every difference, without using the
    # primorial divisibility reduction or the bitset representation.
    limit = 900
    prime = primality(limit)
    for k in (3, 4, 5, 6):
        direct = None
        for endpoint in range(2, limit + 1):
            for d in range(1, (endpoint - 2) // (k - 1) + 1):
                a = endpoint - (k - 1) * d
                if gcd(a, d) != 1:
                    continue
                terms = (a + i * d for i in range(k))
                if all(
                    all(n % q for q in range(2, k + 1))
                    and any(n % q == 0 for q in range(2, isqrt(n) + 1))
                    for n in terms
                ):
                    direct = endpoint
                    break
            if direct is not None:
                break
        result = solve(k, limit, prime)["witness"]
        assert (result["endpoint"] if result else None) == direct


def test_periodic_zero_mode_does_not_exclude_a_survivor():
    # k=3, N=23, y=5, d=6m, a>sqrt(N).  The only possible m is 1.
    allowed_residues = [
        a for a in range(30) if all((a + 6 * i) % p for i in range(3) for p in (2, 3, 5))
    ]
    assert allowed_residues == [1, 7, 11, 17]
    periodic_mean = F(len(allowed_residues), 30)
    starts = range(isqrt(23) + 1, 23 - 2 * 6 + 1)
    survivors = [a for a in starts if all((a + 6 * i) % p for i in range(3) for p in (2, 3, 5))]
    assert len(starts) * periodic_mean == F(14, 15) < 1
    assert survivors == [7, 11]


def test_exact_fourier_support_projection():
    # Independent rational check of the centered CRT expansion, using the
    # same finite triangle as the zero-mode example.
    primes = (2, 3, 5)
    bad_counts = (1, 1, 3)
    rho = tuple(F(p - b, p) for p, b in zip(primes, bad_counts, strict=True))
    density = prod(rho)
    assert density == F(2, 15)
    total_nonzero = F(0)
    for mask in range(1, 1 << len(primes)):
        selected = tuple(i for i in range(len(primes)) if mask >> i & 1)
        period = prod(primes[i] for i in selected)

        def projection(a, selected=selected):
            value = density
            for i in selected:
                good = int(all((a + 6 * j) % primes[i] for j in range(3)))
                value *= (good - rho[i]) / rho[i]
            return value

        values = [projection(a) for a in range(period)]
        assert sum(values) == 0
        assert sum(abs(v) for v in values) == density * prod(2 * bad_counts[i] for i in selected)
        contribution = sum(projection(a) for a in range(5, 12))
        assert abs(contribution) <= sum(abs(v) for v in values) / 2
        total_nonzero += contribution
    assert total_nonzero == F(16, 15)

    for a in (5, 7, 8, 11):
        local_good = tuple(int(all((a + 6 * j) % p for j in range(3))) for p in primes)
        coefficients = [F(0)] * (len(primes) + 1)
        for mask in range(1 << len(primes)):
            selected = [i for i in range(len(primes)) if mask >> i & 1]
            value = density * prod((local_good[i] - rho[i]) / rho[i] for i in selected)
            coefficients[len(selected)] += value
        bad = local_good.count(0)
        assert sum(coefficients) == int(bad == 0)
        if bad >= 2:
            assert sum(i * c for i, c in enumerate(coefficients)) == 0
        assert sum(abs(c) for c in coefficients) <= prod(
            2 * rho[i] if not good else 1 for i, good in enumerate(local_good)
        )


def test_truncated_square_majorant_finite_period():
    # k=3, d=6, low primes 2,3, high primes 5,7,11; truncate at degree 1.
    high = (5, 7, 11)
    rho = tuple(F(p - 3, p) for p in high)
    rho_high = prod(rho)
    survivor_probability = F(232, 385)

    def local_good(a, p):
        return int(all((a + 6 * i) % p for i in range(3)))

    def weight(a):
        low = local_good(a, 2) * local_good(a, 3)
        centered_sum = sum((local_good(a, p) - r) / r for p, r in zip(high, rho, strict=True))
        polynomial = low * rho_high * (1 + centered_sum)
        return (polynomial / survivor_probability) ** 2

    period = 2 * 3 * prod(high)
    weights = [weight(a) for a in range(period)]
    assert sum(weights) / period == F(8, 87)
    for a, w in enumerate(weights):
        survivor = all(local_good(a, p) for p in (2, 3, *high))
        assert w >= survivor
        if survivor:
            assert w == 1

    # A square of degree-one high-coordinate terms has no third mixed contrast.
    good_bad = ((1, 0), (3, 0), (1, 0))
    contrast = F(0)
    for choices in product((0, 1), repeat=3):
        residues = tuple(pair[choice] for pair, choice in zip(good_bad, choices, strict=True))
        a = next(
            a
            for a in range(period)
            if a % 6 == 1 and all(a % p == v for p, v in zip(high, residues, strict=True))
        )
        contrast += (-1) ** sum(choices) * weight(a)
    assert contrast == 0


def test_joint_local_fourier_transform_exactly():
    # For a nonzero frequency, the histogram is constant on nonzero
    # residues, so its cyclotomic transform reduces to an integer difference.
    k, q_step = 3, 6
    for p in (5, 7, 11):
        good_pairs = [
            (a, m)
            for a in range(p)
            for m in range(p)
            if all((a + i * q_step * m) % p for i in range(k))
        ]
        for u in range(p):
            for v in range(p):
                histogram = [0] * p
                for a, m in good_pairs:
                    histogram[(u * a + v * m) % p] += 1
                if u == v == 0:
                    actual = F(len(good_pairs), p * p)
                else:
                    assert len(set(histogram[1:])) == 1
                    actual = F(histogram[0] - histogram[1], p * p)
                resonant = sum((v - i * q_step * u) % p == 0 for i in range(k))
                expected = int(u == v == 0) - F(resonant, p) + F(k - 1, p * p)
                assert actual == expected


def test_joint_centered_line_and_square_identities():
    # Exact identities used to split a joint sieve into labeled local pieces.
    k, step = 3, 6
    for p in (5, 7, 11):
        rho = F((p - 1) * (p - k + 1), p * p)
        beta = 1 - rho
        constant, linear = beta / rho, (2 * beta - 1) / rho
        for a in range(p):
            for m in range(p):
                line_count = sum((a + i * step * m) % p == 0 for i in range(k))
                origin = int(a == 0 and m == 0)
                local_good = int(line_count == 0)
                centered_lines = sum(
                    F(int((a + i * step * m) % p == 0)) - F(1, p) for i in range(k)
                )
                centered_origin = F(origin) - F(1, p * p)
                assert local_good - rho == -centered_lines + (k - 1) * centered_origin
                g = (local_good - rho) / rho
                assert g * g == constant + linear * g


def test_survivor_line_color_distribution():
    # Enumerate labels at a joint survivor, keeping origin terms separate.
    k, high = 3, (5, 7, 11)
    rhos = tuple(F((p - 1) * (p - k + 1), p * p) for p in high)
    pure_mass = F(0)
    origin_mass = F(0)
    unused_mass = F(0)
    for choices in product(range(-2, k), repeat=len(high)):
        # -2 denotes an origin label, -1 an absent prime, 0..k-1 a line.
        weight = prod(
            F(k - 1, p * p) if choice == -2 else rho if choice == -1 else F(1, p)
            for p, rho, choice in zip(high, rhos, choices, strict=True)
        )
        if -2 in choices:
            origin_mass += weight
        else:
            pure_mass += weight
            unused_mass += weight * (k - len({choice for choice in choices if choice >= 0}))

    expected_pure = prod(rho + F(k, p) for p, rho in zip(high, rhos, strict=True))
    expected_total = prod(
        rho + F(k, p) + F(k - 1, p * p) for p, rho in zip(high, rhos, strict=True)
    )
    unused_probability = prod(1 - F(1, p * rho + k) for p, rho in zip(high, rhos, strict=True))
    assert pure_mass == expected_pure
    assert origin_mass == expected_total - expected_pure
    assert unused_mass == k * unused_probability * pure_mass


def test_missing_color_factorization():
    k, step, high = 3, 6, (5, 7)
    for a in range(1, 24):
        for m in range(9):
            terms = tuple(a + i * step * m for i in range(k))
            for j in range(k + 1):
                total = F(0)
                for included in combinations(range(k), k - j):
                    total += prod(
                        1
                        - F(j, p)
                        - sum(terms[i] % p == 0 for i in included)
                        + (k - 1) * int(a % p == m % p == 0)
                        for p in high
                    )
                density = prod(1 - F(j, p) for p in high)
                origin = prod(F(j * (p - 1), p - j) for p in high if a % p == m % p == 0)
                lines = tuple(
                    prod(F(-j, p - j) for p in high if m % p and n % p == 0) for n in terms
                )
                elementary = sum(
                    prod(lines[i] for i in group) for group in combinations(range(k), k - j)
                )
                assert total == density * origin * elementary


def test_primitive_pure_line_weight_is_nonnegative():
    k, step, high = 3, 6, (5, 7, 11)
    for a in range(1, 40):
        for m in range(1, 15):
            if gcd(a, m) != 1:
                continue
            weight = F(1)
            survivor = True
            for p in high:
                bad_lines = sum((a + i * step * m) % p == 0 for i in range(k))
                assert bad_lines in (0, 1)
                rho = F((p - 1) * (p - k + 1), p * p)
                local_weight = rho + F(k, p) - bad_lines
                expected = F(k - 1, p * p) if bad_lines else 1 + F(k - 1, p * p)
                assert local_weight == expected > 0
                weight *= local_weight
                survivor &= not bad_lines
            if survivor:
                assert weight >= 1


def test_positive_local_approximation_and_period_means():
    k, step, q = 3, 6, 2
    for p in (5, 7, 11):
        z = F(k - 1, p * p)
        tau = z / (1 + z)
        rho_joint = F((p - 1) * (p - k + 1), p * p)
        for m in range(p):
            total = F(0)
            for a in range(p):
                bad = sum((a + i * step * m) % p == 0 for i in range(k))
                origin = int(a == m == 0)
                weight = ((1 - origin) * (rho_joint + F(k, p) - bad) / (1 + z)) ** q
                assert weight == (F(0) if origin else tau**q if bad else F(1))
                total += weight
            rho_row = F(p - 1, p) if m == 0 else F(p - k, p)
            expected = rho_row if m == 0 else rho_row + F(k, p) * tau**q
            assert total / p == expected


def test_rough_composite_crt_construction_example():
    terms, proper_factors, difference = (72391, 72397, 72403), (11, 13, 17), 6
    assert all(right - left == difference for left, right in pairwise(terms))
    assert gcd(terms[0], difference) == 1
    for n, factor in zip(terms, proper_factors, strict=True):
        assert 1 < factor < n and n % factor == 0
        assert all(n % p for p in (2, 3, 5, 7))
    assert all(gcd(left, right) == 1 for left, right in combinations(terms, 2))


def test_fixed_prime_endpoint_forbidden_residues():
    k, endpoint, q_step, cutoff = 3, 47, 6, 7
    for p in (5, 7):
        roots = {(endpoint * pow(j * q_step, -1, p)) % p for j in range(1, k)}
        assert len(roots) == k - 1
        assert 0 not in roots
        for m in range(p):
            hit = any((endpoint - j * q_step * m) % p == 0 for j in range(k))
            assert hit == (m in roots)
    bound = (endpoint - cutoff - 1) // ((k - 1) * q_step)
    assert bound == 3
    survivors = [
        m
        for m in range(1, bound + 1)
        if all((endpoint - j * q_step * m) % p for j in range(k) for p in (2, 3, 5, 7))
    ]
    assert survivors == [3]

    # Exact Fourier support {5} retains the zero-mode density at 7.
    rho5, rho7 = F(3, 5), F(5, 7)
    support5 = sum(rho7 * (int(m % 5 not in {1, 2}) - rho5) for m in range(1, 4))
    direct_projection = sum(
        F(
            sum(
                int((m + 5 * j) % 5 not in {1, 2} and (m + 5 * j) % 7 not in {1, 2})
                for j in range(7)
            ),
            7,
        )
        - rho5 * rho7
        for m in range(1, 4)
    )
    assert support5 == F(-4, 7)
    assert support5 == direct_projection
    assert support5 != sum(int(m % 5 not in {1, 2}) - rho5 for m in range(1, 4))

    # At the excluded zero difference, exact-support projections form a
    # Bernoulli distribution rather than a signed cancellation.
    masses = (rho5 * rho7, (1 - rho5) * rho7, rho5 * (1 - rho7), (1 - rho5) * (1 - rho7))
    assert all(mass > 0 for mass in masses)
    assert sum(masses) == 1


def test_focused_run_singleton_requires_other_zero_modes():
    k, endpoint, step, bound = 3, 211, 6, 15
    primes = (5, 7, 11, 13, 17, 19, 23)
    delta = prod(F(p - (k - 1), p) for p in primes)
    p = 7
    roots = {endpoint * pow(j * step, -1, p) % p for j in range(1, k)}
    raw = sum(int(m % p not in roots) - F(5, 7) for m in range(1, bound + 1))
    assert delta == F(1215, 5681)
    assert raw == F(2, 7)
    assert delta / F(5, 7) * raw == F(486, 5681)


def test_redundant_high_prime_support_factorization():
    # M=47, k=3, Q=6, y=7; the valid differences are 1,2,3.
    endpoint, step, interval = 47, 6, range(1, 4)

    def low(m):
        return int(all((endpoint - j * step * m) % 5 for j in range(3)))

    def high(m):
        return int(all((endpoint - j * step * m) % 7 for j in range(3)))

    survivor_count = sum(low(m) for m in interval)
    assert survivor_count == 1
    assert all(not low(m) or high(m) for m in interval)
    rho, beta = F(5, 7), F(2, 7)
    assert sum(low(m) * rho for m in interval) == survivor_count * rho
    assert sum(low(m) * (high(m) - rho) for m in interval) == survivor_count * beta


def test_single_local_residue_does_not_exclude_a_prime_progression():
    # p=k+1 leaves only one nonzero residue, which is actually realized.
    k, endpoint, step, cutoff = 4, 107, 6, 42
    bound = (endpoint - cutoff - 1) // ((k - 1) * step)
    assert bound == 3
    p = 5
    roots = {endpoint * pow(j * step, -1, p) % p for j in range(1, k)}
    assert set(range(p)) - roots == {0, 3}
    primes = primality(endpoint)
    terms = tuple(endpoint - j * step * 3 for j in range(k))
    assert terms == (107, 89, 71, 53)
    assert all(primes[n] and n > cutoff for n in terms)


def test_origin_and_line_divisor_count_bound():
    k, n, step = 3, 180, 6
    bound = (n - 2) // ((k - 1) * step)
    lengths = tuple(n - (k - 1) * step * m - 1 for m in range(1, bound + 1))
    triangle_size = sum(lengths)
    for origin in (1, 5, 7, 11):
        for line in (1, 5, 7, 11):
            if gcd(origin, line) != 1:
                continue
            modulus = origin * line
            for index in range(k):
                count = sum(
                    a % origin == 0 and (a + index * step * m) % line == 0
                    for m, length in enumerate(lengths, start=1)
                    if m % origin == 0
                    for a in range(2, length + 2)
                )
                assert F(count) <= F(triangle_size, origin * modulus) + F(bound, origin)
                if count:
                    assert modulus <= n


def test_endpoint_support_parseval_with_zero_modes():
    primes, densities, k, interval = (5, 7), (F(3, 5), F(5, 7)), 3, 3
    period = prod(primes)
    delta = prod(densities)
    for size in (1, 2):
        for support in combinations(range(len(primes)), size):
            q = prod(primes[i] for i in support)

            def projection(m, support=support):
                return prod(
                    int(m % p not in {1, 2}) - rho if i in support else rho
                    for i, (p, rho) in enumerate(zip(primes, densities, strict=True))
                )

            mean_square = sum(projection(m) ** 2 for m in range(period)) / period
            expected = delta**2 * prod((1 - densities[i]) / densities[i] for i in support)
            assert mean_square == expected
            contribution = sum(projection(m) for m in range(1, interval + 1))
            if q > interval:
                assert contribution**2 <= delta**2 * interval * prod(
                    F(k - 1, densities[i]) for i in support
                )


def test_endpoint_bad_prime_can_amplify_support_projection():
    k, endpoint, step, p, m = 3, 1009, 6, 29, 28
    assert primality(endpoint)[endpoint]
    assert 1 <= m <= (endpoint - isqrt(endpoint) - 1) // ((k - 1) * step)
    assert (endpoint - step * m) == p * p
    beta = F(k - 1, p)
    good_at_zero = beta
    bad_at_m = -int((endpoint - step * m) % p == 0) + beta
    assert bad_at_m / good_at_zero == F(-27, 2)


def test_joint_square_and_conditional_basis():
    k, q_step, period = 3, 6, 210
    high = (5, 7)
    joint_rho = tuple(F((p - 1) * (p - k + 1), p * p) for p in high)
    rho_high = prod(joint_rho)
    tail = prod(1 - r for r in joint_rho)  # Bernoulli sum > 1.

    def good(a, m, p):
        return int(all((a + i * q_step * m) % p for i in range(k)))

    for m in range(7):
        conditional = tuple(F(p - 1, p) if m % p == 0 else F(p - k, p) for p in high)
        expected_survivor_density = F(1, 3) * prod(conditional)
        w_total = F(0)
        f_total = 0
        for a in range(period):
            low = good(a, m, 2) * good(a, m, 3)
            g = tuple((good(a, m, p) - rho) / rho for p, rho in zip(high, joint_rho, strict=True))
            for i, p in enumerate(high):
                delta = conditional[i] / joint_rho[i] - 1
                h = (good(a, m, p) - conditional[i]) / conditional[i]
                assert g[i] == (1 + delta) * h + delta
            polynomial = low * rho_high * (1 + sum(g))
            weight = (polynomial / (1 - tail)) ** 2
            survivor = low * prod(good(a, m, p) for p in high)
            assert weight >= survivor
            w_total += weight
            f_total += survivor
        assert F(f_total, period) == expected_survivor_density
        assert w_total / period >= expected_survivor_density


def test_near_k_sieve_keeps_zero_residue_in_partial_period():
    k, endpoint, primorial, cutoff = 10, 400009, 210, 2297
    sieve_primes = (11, 13)
    period = prod(sieve_primes)
    bound = (endpoint - cutoff - 1) // ((k - 1) * primorial)
    assert cutoff**5 <= endpoint**3 < (cutoff + 1) ** 5
    assert bound == 210 and period == 143

    def locally_good(m):
        return all((endpoint - j * primorial * m) % p for p in sieve_primes for j in range(k))

    good_classes = tuple(m for m in range(period) if locally_good(m))
    good_in_interval = tuple(m for m in range(1, bound + 1) if locally_good(m))
    assert len(good_classes) == prod(p - k + 1 for p in sieve_primes) == 8
    assert len(good_in_interval) == 12
    assert len(good_in_interval) <= (bound // period + 1) * len(good_classes)
    assert period in good_in_interval  # Zero modulo every selected sieve prime.
    is_prime = primality(endpoint)
    assert is_prime[endpoint]
    assert endpoint - (k - 1) * primorial * bound > cutoff
    assert not any(
        all(is_prime[endpoint - j * primorial * m] for j in range(k)) for m in range(1, bound + 1)
    )


def test_shared_divisor_backbone_excludes_two_differences():
    k, endpoint, primorial, cutoff = 8, 3463, 210, 451
    p = 11
    gap = p - k
    bound = (endpoint - cutoff - 1) // ((k - 1) * primorial)
    assert cutoff**4 <= endpoint**3 < (cutoff + 1) ** 4
    assert bound == 2 and gap * bound < p
    assert primality(endpoint)[endpoint]

    residue = -endpoint * pow(primorial, -1, p) % p
    divisors = tuple(m for m in range(1, bound + 1) if residue % m == 0 and residue // m <= gap)
    direct = tuple(
        m for m in range(1, bound + 1) if all((endpoint - j * primorial * m) % p for j in range(k))
    )
    assert residue == 2 and divisors == direct == (1, 2)
    shared = endpoint - 2 * primorial
    assert shared == 3043 == 17 * 179
    assert shared == endpoint - 2 * primorial * divisors[0]
    assert shared == endpoint - primorial * divisors[1]


def test_actual_endpoint_has_coherent_small_sieve_survivor():
    k, endpoint, primorial, cutoff = 10, 3079, 210, 123
    selected = (11, 13)
    period = prod(selected)
    bound = (endpoint - cutoff - 1) // ((k - 1) * primorial)
    assert cutoff**5 <= endpoint**3 < (cutoff + 1) ** 5
    assert bound == 1 and primality(endpoint)[endpoint]
    assert all((endpoint + primorial) % p == 0 for p in selected)

    allowed = tuple(
        m
        for m in range(period)
        if all((endpoint - j * primorial * m) % p for p in selected for j in range(k))
    )
    assert len(allowed) == prod(p - k + 1 for p in selected) == 8
    assert 1 in allowed
    assert endpoint - primorial == 2869 == 19 * 151
    # Exact nonzero-frequency sum by additive-character orthogonality.
    assert sum(period - 1 if m == 1 else -1 for m in allowed) == period - len(allowed)


def test_multiple_local_primes_share_divisor_candidates():
    k, endpoint, primorial, cutoff = 13, 1085317, 30030, 4181
    selected = (17, 19)
    bound = (endpoint - cutoff - 1) // ((k - 1) * primorial)
    assert cutoff**5 <= endpoint**3 < (cutoff + 1) ** 5
    assert bound == 3 and primality(endpoint)[endpoint]
    assert all((p - k) * bound < p for p in selected)

    residues = tuple(-endpoint * pow(primorial, -1, p) % p for p in selected)
    common = gcd(*residues)
    candidates = tuple(
        m
        for m in range(1, bound + 1)
        if common % m == 0
        and all(residue // m <= p - k for p, residue in zip(selected, residues, strict=True))
    )
    local = tuple(
        m
        for m in range(1, bound + 1)
        if all((endpoint - j * primorial * m) % p for p in selected for j in range(k))
    )
    assert residues == (6, 2) and candidates == local == (2,)
    assert endpoint - 6 * primorial * candidates[0] == 724957 == 199 * 3643


def test_bad_residue_does_not_require_divisibility_of_t():
    k, endpoint, primorial, cutoff, p, m = 8, 3541, 210, 459, 11, 2
    bound = (endpoint - cutoff - 1) // ((k - 1) * primorial)
    assert cutoff**4 <= endpoint**3 < (cutoff + 1) ** 4
    assert primality(endpoint)[endpoint]
    assert bound == 2 and (p - k) * bound < p
    residue = -endpoint * pow(primorial, -1, p) % p
    assert residue == 1 and residue % m != 0
    assert endpoint - 5 * primorial * m == 1441 == 11 * 131
