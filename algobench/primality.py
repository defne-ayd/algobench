"""Three primality tests with very different growth rates in the number of digits."""
from __future__ import annotations
import math
import random

# Deterministic Miller-Rabin: these 12 bases are proven correct for every
# n < 3,317,044,064,679,887,385,961,981 (about 3.3e24, i.e. up to 24 digits).
# Above that bound the test is still extremely reliable but is no longer a proof.
MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def is_prime_naive(n: int) -> bool:
    """Try every divisor 2..n-1. O(n) = O(10^d) for a d-digit number."""
    if n < 2:
        return False
    for i in range(2, n):
        if n % i == 0:
            return False
    return True


def is_prime_sqrt(n: int) -> bool:
    """Trial division by 2 and odd numbers up to sqrt(n). O(sqrt n) = O(10^(d/2))."""
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    limit = math.isqrt(n)
    for i in range(3, limit + 1, 2):
        if n % i == 0:
            return False
    return True


def is_prime_miller_rabin(n: int) -> bool:
    """Miller-Rabin with fixed bases. Polynomial in the number of digits."""
    if n < 2:
        return False
    for p in MR_BASES:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in MR_BASES:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


ALGORITHMS = {
    "naive (2..n-1)": is_prime_naive,
    "trial division (sqrt n)": is_prime_sqrt,
    "Miller-Rabin": is_prime_miller_rabin,
}
# Largest digit count each test can handle in a reasonable time.
MAX_DIGITS = {"naive (2..n-1)": 7, "trial division (sqrt n)": 14, "Miller-Rabin": 30}


def random_prime(digits: int, rng: random.Random) -> int:
    lo, hi = 10 ** (digits - 1), 10 ** digits - 1
    while True:
        c = rng.randrange(lo, hi + 1) | 1
        if c <= hi and is_prime_miller_rabin(c):
            return c


def random_semiprime(digits: int, rng: random.Random) -> int:
    """Product of two primes of about half the length, with exactly `digits` digits."""
    if digits < 3:
        raise ValueError("a semiprime of two primes (each >= 11) has at least 3 digits")
    p_digits = max(2, digits // 2)
    q_digits = max(2, digits - p_digits)
    while True:
        n = random_prime(p_digits, rng) * random_prime(q_digits, rng)
        if len(str(n)) == digits:
            return n
