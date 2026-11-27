import unittest

from number_theory import (analyze, primes_with_root, is_prime, is_primitive_root, order_brute_force,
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
        self.assertFalse(res.is_root)
        self.assertEqual(res.ord_g, 3)

    def test_p13(self):
        res = analyze(13)
        self.assertTrue(res.is_root)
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


    def test_other_g(self):
        # OEIS A019334: primes with primitive root 3
        self.assertEqual(primes_with_root(3, 60), [2, 5, 7, 17, 19, 29, 31, 43, 53])
        res = analyze(7, g=3)
        self.assertTrue(res.is_root)
        self.assertEqual(res.orders, [3, 2, 3])          # k = 2, 3, 4
        self.assertEqual([r.power for r in res.rows], [2, 6, 4])
        self.assertTrue(all(r.order == r.order_check for r in res.rows))

    def test_g_multiple_of_p(self):
        res = analyze(7, g=14)
        self.assertTrue(res.prime)
        self.assertFalse(res.is_root)
        self.assertIsNone(res.ord_g)

    def test_g_reduced_mod_p(self):
        self.assertEqual(analyze(7, g=10).orders, analyze(7, g=3).orders)

    def test_palindrome_middle_two_any_g(self):
        for g in (3, 5, 6, 7):
            for p in primes_with_root(g, 600):
                if p < 5:
                    continue
                o = analyze(p, g=g).orders
                self.assertEqual(o, o[::-1], (g, p))
                self.assertEqual(len(o) % 2, 1, (g, p))
                self.assertEqual(o[len(o) // 2], 2, (g, p))
                self.assertEqual(o.count(2), 1, (g, p))


if __name__ == "__main__":
    unittest.main()
