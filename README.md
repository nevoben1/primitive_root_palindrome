# Primitive Root — Order Palindrome Checker

A desktop app (Python + Tkinter) that checks, for a prime `p` and a base `g`
(default `2`, set in the app header):

1. whether `g` is a primitive root mod `p` (non-primes are skipped);
2. for every `k` with `1 ≤ k < φ(p)` and `gcd(k, φ(p)) ≠ 1`, the order of `g^k`, using
   `ord(g^k) = φ(p) / gcd(k, φ(p))` (and optionally a brute-force check);
3. whether the resulting order string, in increasing `k`, is a palindrome.

See [PROOF.md](PROOF.md) for a proof that the order sequence is always a palindrome
with a single `2` in the middle (for any primitive root `g`).

## Requirements

Python 3.7+ (Tkinter is included with the standard Windows/macOS installers). No
third-party packages.

## Run

```bash
python app.py
```

- **Single number** tab: check one `p` in detail: status cards, the order string,
  and a table of `k`, `gcd`, `2^k mod p` and the order.
- **Range** tab: check every number from A to B in a row. Filter the results
  (g is / is not a primitive root, palindrome, non-primes, …), click a row for its
  detailed report, view the full report, or save it as `.txt` or `.csv`.

## Tests

```bash
python -m unittest
```

## Files

| File | Purpose |
|---|---|
| `number_theory.py` | primality, primitive root test, orders, palindrome check |
| `report.py` | text/CSV reports and result filters |
| `app.py` | Tkinter GUI |
| `test_*.py` | unit tests |
| `PROOF.md` | mathematical proof of the palindrome / middle-2 behaviour |
