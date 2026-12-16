import random
import pytest
from algobench import primality as P


def sieve(limit):
    flags = [True] * (limit + 1)
    flags[0:2] = [False, False]
    for i in range(2, int(limit ** 0.5) + 1):
        if flags[i]:
            for j in range(i * i, limit + 1, i):
                flags[j] = False
    return flags


@pytest.mark.parametrize("name", list(P.ALGORITHMS))
def test_agrees_with_sieve_below_3000(name):
    flags = sieve(3000)
    f = P.ALGORITHMS[name]
    for n in range(0, 3001):
        assert f(n) == flags[n], n


CARMICHAEL = [561, 1105, 1729, 2465, 41041, 825265]
STRONG_PSEUDOPRIME = [3215031751]  # fools Miller-Rabin with bases 2, 3, 5 and 7


@pytest.mark.parametrize("n", CARMICHAEL + STRONG_PSEUDOPRIME)
def test_miller_rabin_rejects_hard_composites(n):
    assert not P.is_prime_miller_rabin(n)


def test_miller_rabin_large_known_values():
    assert P.is_prime_miller_rabin(2 ** 61 - 1)
    assert P.is_prime_miller_rabin(2 ** 89 - 1)
    assert not P.is_prime_miller_rabin((2 ** 31 - 1) * (2 ** 61 - 1))
    assert not P.is_prime_miller_rabin(2 ** 61 + 1)  # divisible by 3


def test_generators_produce_what_they_promise():
    rng = random.Random(3)
    for d in range(2, 13):
        p = P.random_prime(d, rng)
        assert len(str(p)) == d and P.is_prime_sqrt(p)
        if d >= 3:
            s = P.random_semiprime(d, rng)
            assert len(str(s)) == d and not P.is_prime_sqrt(s)
