"""Number-theory core: primality, primitive roots, orders, palindrome check.

Key formula used (order of a power of a generator):
    If g is a primitive root mod p, then ord(g) = phi(p) = p - 1, and for any k
        ord(g^k) = phi(p) / gcd(k, phi(p))
    So we get the order of g^k (mod p) without brute force.
"""

from __future__ import annotations  # allow list[int] / int | None on Python 3.7+

from dataclasses import dataclass, field
from math import gcd

DEFAULT_G = 2


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def prime_factors(n: int) -> list[int]:
    """Distinct prime factors of n, ascending."""
    factors = []
    d = 2
    while d * d <= n:
        if n % d == 0:
            factors.append(d)
            while n % d == 0:
                n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        factors.append(n)
    return factors


def order_mod_prime(a: int, p: int) -> int:
    """ord_p(a): smallest t >= 1 with a^t = 1 (mod p). p prime, p does not divide a.

    Starts from p - 1 (Fermat) and strips prime factors while a^(t/q) is still 1.
    """
    if a % p == 0:
        raise ValueError(f"{a} is not invertible mod {p}")
    t = p - 1
    for q in prime_factors(p - 1):
        while t % q == 0 and pow(a, t // q, p) == 1:
            t //= q
    return t


def order_brute_force(a: int, p: int) -> int:
    """Same as order_mod_prime but by repeated multiplication (used to verify)."""
    a %= p
    x, t = a, 1
    while x != 1:
        x = x * a % p
        t += 1
    return t


def is_primitive_root(g: int, p: int) -> bool:
    """g is a primitive root mod prime p  <=>  g^((p-1)/q) != 1 for every prime q | p-1."""
    if g % p == 0:
        return False
    return all(pow(g, (p - 1) // q, p) != 1 for q in prime_factors(p - 1))


def is_palindrome(seq) -> bool:
    seq = list(seq)
    return seq == seq[::-1]


@dataclass
class Row:
    k: int
    gcd: int
    power: int          # g^k mod p
    order: int          # phi / gcd(k, phi)
    order_check: int | None = None  # brute-force order, if verified


@dataclass
class Analysis:
    p: int
    prime: bool
    g: int = DEFAULT_G
    phi: int | None = None
    ord_g: int | None = None    # ord(g) mod p; None if g = 0 (mod p)
    is_root: bool = False       # g is a primitive root mod p
    rows: list[Row] = field(default_factory=list)
    order_string: str = ""      # orders joined with separator
    digit_string: str = ""      # orders concatenated, no separator
    sequence_palindrome: bool = False   # list of orders reads same both ways
    digit_palindrome: bool = False      # raw digit string reads same both ways
    verified: bool = False

    @property
    def orders(self) -> list[int]:
        return [r.order for r in self.rows]


def analyze(p: int, g: int = DEFAULT_G, include_phi: bool = False,
            verify_limit: int = 20000, separator: str = ",") -> Analysis:
    """Full pipeline for one number p and base g.

    1. Skip if p is not prime.
    2. Check whether g is a primitive root mod p.
    3. For k = 1 .. phi(p)-1 (or .. phi(p) if include_phi) with gcd(k, phi) != 1,
       compute ord(g^k) = phi / gcd(k, phi).
    4. Build the order string (ascending k) and test it for palindrome.
    """
    if not is_prime(p):
        return Analysis(p=p, prime=False, g=g)

    phi = p - 1
    res = Analysis(p=p, prime=True, g=g, phi=phi)
    if g % p == 0:  # g not invertible mod p -> never a primitive root
        return res

    res.ord_g = order_mod_prime(g, p)
    res.is_root = res.ord_g == phi
    if not res.is_root:
        return res

    verify = p <= verify_limit
    res.verified = verify
    last = phi if include_phi else phi - 1
    for k in range(1, last + 1):
        d = gcd(k, phi)
        if d == 1:
            continue
        power = pow(g, k, p)
        row = Row(k=k, gcd=d, power=power, order=phi // d)
        if verify:
            row.order_check = order_brute_force(power, p)
        res.rows.append(row)

    orders = res.orders
    res.order_string = separator.join(map(str, orders))
    res.digit_string = "".join(map(str, orders))
    res.sequence_palindrome = is_palindrome(orders)
    res.digit_palindrome = is_palindrome(res.digit_string)
    return res


def primes_with_root(g: int, limit: int) -> list[int]:
    """Primes p <= limit for which g is a primitive root (handy suggestions)."""
    return [p for p in range(2, limit + 1) if is_prime(p) and is_primitive_root(g, p)]


def primes_with_root_two(limit: int) -> list[int]:
    return primes_with_root(2, limit)
