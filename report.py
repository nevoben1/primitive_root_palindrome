"""Build human-readable and CSV reports from Analysis results."""

from __future__ import annotations  # allow list[...] hints on Python 3.7+

import csv
from datetime import datetime

from number_theory import DEFAULT_G, Analysis


def yn(v: bool) -> str:
    return "YES" if v else "NO"


# name -> predicate; used by the GUI table, the text report and the CSV export.
# "g" is the base chosen by the user.
FILTERS = {
    "All primes": lambda r: r.prime,
    "All numbers (incl. non-primes)": lambda r: True,
    "g IS a primitive root": lambda r: r.is_root,
    "g is NOT a primitive root": lambda r: r.prime and not r.is_root,
    "Palindrome (order sequence)": lambda r: r.is_root and r.sequence_palindrome,
    "Palindrome (digit string)": lambda r: r.is_root and r.digit_palindrome,
    "NOT palindrome (digit string)": lambda r: r.is_root and not r.digit_palindrome,
    "Non-primes (skipped)": lambda r: not r.prime,
}
DEFAULT_FILTER = "All primes"


def apply_filter(results: list[Analysis], name: str = DEFAULT_FILTER) -> list[Analysis]:
    pred = FILTERS[name]
    return [r for r in results if pred(r)]


def status(res: Analysis) -> str:
    if not res.prime:
        return "not prime (skipped)"
    if not res.is_root:
        return f"{res.g} not a primitive root"
    return "palindrome" if res.sequence_palindrome else "NOT palindrome"


def describe(res: Analysis, include_phi: bool = False) -> str:
    """Detailed multi-line block for one number."""
    p, g = res.p, res.g
    lines = [f"p = {p}   (g = {g})"]
    if not res.prime:
        lines.append("  prime: NO -> skipped")
        return "\n".join(lines)

    lines.append("  prime: YES")
    lines.append(f"  phi(p) = {res.phi}")
    if res.ord_g is None:
        lines.append(f"  {g} = 0 (mod {p}), not invertible -> {g} is NOT a primitive root")
        return "\n".join(lines)
    lines.append(f"  ord({g}) mod {p} = {res.ord_g}")
    if not res.is_root:
        lines.append(f"  {g} is NOT a primitive root (ord({g}) = {res.ord_g} != phi = {res.phi})")
        return "\n".join(lines)

    lines.append(f"  {g} IS a primitive root")
    rng = f"1 <= k <= {res.phi}" if include_phi else f"1 <= k < {res.phi}"
    lines.append(f"  k in {rng} with gcd(k, phi) != 1: {len(res.rows)} values")
    lines.append(f"    k      : {', '.join(str(r.k) for r in res.rows) or '-'}")
    lines.append(f"    gcd    : {', '.join(str(r.gcd) for r in res.rows) or '-'}")
    lines.append(f"    {g}^k mod p : {', '.join(str(r.power) for r in res.rows) or '-'}")
    lines.append(f"    orders : {res.order_string or '-'}   (ord({g}^k) = phi / gcd(k, phi))")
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
    roots = [r for r in primes if r.is_root]
    return {
        "numbers checked": len(results),
        "primes": len(primes),
        "non-primes skipped": len(results) - len(primes),
        "primes with g as primitive root": len(roots),
        "order sequence palindromes": sum(r.sequence_palindrome for r in roots),
        "digit string palindromes": sum(r.digit_palindrome for r in roots),
        "verification mismatches": sum(
            any(row.order_check not in (None, row.order) for row in r.rows) for r in roots),
    }


def build_report(results: list[Analysis], start: int, end: int,
                 include_phi: bool = False, filter_name: str = DEFAULT_FILTER,
                 g: int | None = None) -> str:
    if g is None:
        g = results[0].g if results else DEFAULT_G
    shown = apply_filter(results, filter_name)
    out = [
        f"PRIMITIVE ROOT g = {g} - ORDER PALINDROME REPORT",
        f"Generated: {datetime.now():%Y-%m-%d %H:%M:%S}",
        f"Range: {start} .. {end}    g = {g}    include k = phi(p): {yn(include_phi)}",
        f"Filter: {filter_name}  ({len(shown)} of {len(results)} numbers shown in details)",
        f"Formula: ord({g}^k) = phi(p) / gcd(k, phi(p)),  phi(p) = p - 1",
        "=" * 70,
        "SUMMARY",
    ]
    for k, v in summary(results).items():
        out.append(f"  {k:<34}: {v}")
    roots = [r.p for r in results if r.prime and r.is_root]
    out.append(f"  primes with {g} as root: {', '.join(map(str, roots)) or '-'}")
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
        w.writerow(["p", "g", "prime", "phi", "ord(g)", "g primitive root", "count k",
                    "k values", "orders", "sequence palindrome", "digit palindrome", "verified"])
        for r in results:
            w.writerow([r.p, r.g, yn(r.prime), r.phi or "", r.ord_g or "", yn(r.is_root),
                        len(r.rows), " ".join(str(x.k) for x in r.rows), r.order_string,
                        yn(r.sequence_palindrome) if r.is_root else "",
                        yn(r.digit_palindrome) if r.is_root else "",
                        yn(r.verified) if r.is_root else ""])
