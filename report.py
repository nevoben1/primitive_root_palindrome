"""Build human-readable and CSV reports from Analysis results."""

from __future__ import annotations  # allow list[...] hints on Python 3.7+

import csv
from datetime import datetime

from number_theory import Analysis


def yn(v: bool) -> str:
    return "YES" if v else "NO"


# name -> predicate; used by the GUI table, the text report and the CSV export
FILTERS = {
    "All primes": lambda r: r.prime,
    "All numbers (incl. non-primes)": lambda r: True,
    "2 IS a primitive root": lambda r: r.two_is_root,
    "2 is NOT a primitive root": lambda r: r.prime and not r.two_is_root,
    "Palindrome (order sequence)": lambda r: r.two_is_root and r.sequence_palindrome,
    "Palindrome (digit string)": lambda r: r.two_is_root and r.digit_palindrome,
    "NOT palindrome (digit string)": lambda r: r.two_is_root and not r.digit_palindrome,
    "Non-primes (skipped)": lambda r: not r.prime,
}
DEFAULT_FILTER = "All primes"


def apply_filter(results: list[Analysis], name: str = DEFAULT_FILTER) -> list[Analysis]:
    pred = FILTERS[name]
    return [r for r in results if pred(r)]


def status(res: Analysis) -> str:
    if not res.prime:
        return "not prime (skipped)"
    if not res.two_is_root:
        return "2 not a primitive root"
    return "palindrome" if res.sequence_palindrome else "NOT palindrome"


def describe(res: Analysis, include_phi: bool = False) -> str:
    """Detailed multi-line block for one number."""
    p = res.p
    lines = [f"p = {p}"]
    if not res.prime:
        lines.append("  prime: NO -> skipped")
        return "\n".join(lines)

    lines.append("  prime: YES")
    lines.append(f"  phi(p) = {res.phi}")
    if p == 2:
        lines.append("  2 = 0 (mod 2), not invertible -> 2 is NOT a primitive root")
        return "\n".join(lines)
    lines.append(f"  ord(2) mod {p} = {res.ord_two}")
    if not res.two_is_root:
        lines.append(f"  2 is NOT a primitive root (ord(2) = {res.ord_two} != phi = {res.phi})")
        return "\n".join(lines)

    lines.append("  2 IS a primitive root")
    rng = f"1 <= k <= {res.phi}" if include_phi else f"1 <= k < {res.phi}"
    lines.append(f"  k in {rng} with gcd(k, phi) != 1: {len(res.rows)} values")
    lines.append(f"    k      : {', '.join(str(r.k) for r in res.rows) or '-'}")
    lines.append(f"    gcd    : {', '.join(str(r.gcd) for r in res.rows) or '-'}")
    lines.append(f"    2^k    : {', '.join(str(r.power) for r in res.rows) or '-'}")
    lines.append(f"    orders : {res.order_string or '-'}   (ord(2^k) = phi / gcd(k, phi))")
    lines.append(f"  order sequence palindrome : {yn(res.sequence_palindrome)}")
    lines.append(f"  digit string '{res.digit_string}' palindrome : {yn(res.digit_palindrome)}")
    if res.verified:
        bad = [r.k for r in res.rows if r.order_check != r.order]
        lines.append("  brute-force check : " + ("all orders match" if not bad
                                                 else f"MISMATCH at k = {bad}"))
    else:
        lines.append("  brute-force check : skipped")
    return "\n".join(lines)


def summary(results: list[Analysis]) -> dict:
    primes = [r for r in results if r.prime]
    roots = [r for r in primes if r.two_is_root]
    return {
        "numbers checked": len(results),
        "primes": len(primes),
        "non-primes skipped": len(results) - len(primes),
        "primes with 2 as primitive root": len(roots),
        "order sequence palindromes": sum(r.sequence_palindrome for r in roots),
        "digit string palindromes": sum(r.digit_palindrome for r in roots),
        "verification mismatches": sum(
            any(row.order_check not in (None, row.order) for row in r.rows) for r in roots),
    }


def build_report(results: list[Analysis], start: int, end: int,
                 include_phi: bool = False, filter_name: str = DEFAULT_FILTER) -> str:
    shown = apply_filter(results, filter_name)
    out = [
        "PRIMITIVE ROOT 2 - ORDER PALINDROME REPORT",
        f"Generated: {datetime.now():%Y-%m-%d %H:%M:%S}",
        f"Range: {start} .. {end}    include k = phi(p): {yn(include_phi)}",
        f"Filter: {filter_name}  ({len(shown)} of {len(results)} numbers shown in details)",
        "Formula: ord(2^k) = phi(p) / gcd(k, phi(p)),  phi(p) = p - 1",
        "=" * 70,
        "SUMMARY",
    ]
    for k, v in summary(results).items():
        out.append(f"  {k:<34}: {v}")
    roots = [r.p for r in results if r.prime and r.two_is_root]
    out.append(f"  primes with 2 as root: {', '.join(map(str, roots)) or '-'}")
    out.append("=" * 70)
    out.append(f"DETAILS - {filter_name}")
    if not shown:
        out.append("  (no numbers match this filter)")
    for r in shown:
        out.append("-" * 70)
        out.append(describe(r, include_phi))
    out.append("=" * 70)
    return "\n".join(out) + "\n"


def write_csv(results: list[Analysis], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["p", "prime", "phi", "ord(2)", "2 primitive root", "count k",
                    "k values", "orders", "sequence palindrome", "digit palindrome", "verified"])
        for r in results:
            w.writerow([r.p, yn(r.prime), r.phi or "", r.ord_two or "", yn(r.two_is_root),
                        len(r.rows), " ".join(str(x.k) for x in r.rows), r.order_string,
                        yn(r.sequence_palindrome) if r.two_is_root else "",
                        yn(r.digit_palindrome) if r.two_is_root else "",
                        yn(r.verified) if r.two_is_root else ""])
