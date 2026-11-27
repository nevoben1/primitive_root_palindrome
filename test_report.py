import csv
import os
import tempfile
import unittest

from number_theory import analyze
from report import apply_filter, build_report, describe, summary, write_csv


class TestReport(unittest.TestCase):
    def setUp(self):
        self.results = [analyze(n) for n in range(1, 31)]

    def test_summary_counts(self):
        s = summary(self.results)
        self.assertEqual(s["numbers checked"], 30)
        self.assertEqual(s["primes"], 10)
        self.assertEqual(s["primes with g as primitive root"], 6)   # 3, 5, 11, 13, 19, 29
        self.assertEqual(s["verification mismatches"], 0)

    def test_describe_variants(self):
        self.assertIn("skipped", describe(analyze(15)))
        self.assertIn("NOT a primitive root", describe(analyze(7)))
        d = describe(analyze(13))
        self.assertIn("6,4,3,2,3,4,6", d)
        self.assertIn("all orders match", d)

    def test_build_report_hides_skipped(self):
        txt = build_report(self.results, 1, 30)
        self.assertNotIn("p = 15 ", txt)
        self.assertIn("p = 13 ", txt)
        self.assertIn("SUMMARY", txt)

    def test_filters(self):
        ps = lambda name: [r.p for r in apply_filter(self.results, name)]
        self.assertEqual(ps("g IS a primitive root"), [3, 5, 11, 13, 19, 29])
        self.assertEqual(ps("g is NOT a primitive root"), [2, 7, 17, 23])
        self.assertEqual(ps("Palindrome (order sequence)"), [3, 5, 11, 13, 19, 29])
        self.assertEqual(ps("Palindrome (digit string)"), [3, 5, 11, 13, 19])
        self.assertEqual(ps("NOT palindrome (digit string)"), [29])
        self.assertEqual(len(ps("Non-primes (skipped)")), 20)
        self.assertEqual(len(ps("All numbers (incl. non-primes)")), 30)

    def test_report_respects_filter(self):
        txt = build_report(self.results, 1, 30, filter_name="g is NOT a primitive root")
        self.assertIn("p = 7 ", txt)
        self.assertNotIn("p = 13 ", txt)

    def test_report_other_g(self):
        res = [analyze(n, g=3) for n in range(1, 30)]
        txt = build_report(res, 1, 29, filter_name="g IS a primitive root")
        self.assertIn("PRIMITIVE ROOT g = 3", txt)
        self.assertIn("primes with 3 as root: 2, 5, 7, 17, 19, 29", txt)
        self.assertIn("ord(3^k)", txt)

    def test_csv(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "r.csv")
            write_csv(self.results, path)
            with open(path, encoding="utf-8") as f:
                rows = list(csv.reader(f))
        self.assertEqual(len(rows), 31)
        row13 = next(r for r in rows if r[0] == "13")
        self.assertEqual(row13[8], "6,4,3,2,3,4,6")


if __name__ == "__main__":
    unittest.main()
