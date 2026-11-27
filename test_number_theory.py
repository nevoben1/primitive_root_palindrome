import unittest

from number_theory import (analyze, is_prime, is_primitive_root, order_brute_force,
                           order_mod_prime, primes_with_root_two)


class TestNumberTheory(unittest.TestCase):
    def test_is_prime(self):
        self.assertEqual([n for n in range(30) if is_prime(n)], [2, 3, 5, 7, 11, 13, 17, 19, 23, 29])

    def test_primes_with_root_two(self):
        # OEIS A001122
        self.assertEqual(primes_with_root_two(61), [3, 5, 11, 13, 19, 29, 37, 53, 59, 61])

    def test_order_matches_brute_force(self):
        for p in [3, 5, 7, 11, 13, 17, 31, 101, 997]:
            for a in range(1, p):
                self.assertEqual(order_mod_prime(a, p), order_brute_force(a, p))

    def test_not_prime_skipped(self):
        res = analyze(15)
        self.assertFalse(res.prime)
        self.assertEqual(res.rows, [])

    def test_two_not_root(self):
        res = analyze(7)  # 2^3 = 8 = 1 mod 7
        self.assertTrue(res.prime)
        self.assertFalse(res.two_is_root)
        self.assertEqual(res.ord_two, 3)

    def test_p13(self):
        res = analyze(13)
        self.assertTrue(res.two_is_root)
        self.assertEqual([r.k for r in res.rows], [2, 3, 4, 6, 8, 9, 10])
        self.assertEqual(res.orders, [6, 4, 3, 2, 3, 4, 6])
        self.assertTrue(res.sequence_palindrome)
        self.assertTrue(all(r.order == r.order_check for r in res.rows))

    def test_include_phi_breaks_symmetry(self):
        res = analyze(13, include_phi=True)
        self.assertEqual(res.orders[-1], 1)
        self.assertFalse(res.sequence_palindrome)

    def test_sequence_always_palindrome(self):
        # gcd(k, n) = gcd(n - k, n)  =>  symmetric for 1 <= k < n
        for p in primes_with_root_two(2000):
            self.assertTrue(analyze(p).sequence_palindrome, p)


if __name__ == "__main__":
    unittest.main()
