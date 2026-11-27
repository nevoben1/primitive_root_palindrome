# Proof: the order string is a palindrome with 2 in the middle

This document proves the behaviour observed by the app: for every prime `p ≥ 5`
for which 2 is a primitive root, the sequence of orders is a palindrome, it has a
single middle term, that term is `2`, and `2` appears nowhere else.

---

## Setup

- `p` is a prime, `p ≥ 5`, and `2` is a primitive root mod `p`.
- `n = φ(p) = p − 1`. Since `p` is odd, **`n` is even**, and **`n ≥ 4`**.
- `S = { k : 1 ≤ k ≤ n − 1, gcd(k, n) ≠ 1 }`, with elements in increasing order
  `k₁ < k₂ < … < k_m`.
- `aᵢ = ord_p(2^{kᵢ})`. The order string is the sequence `(a₁, a₂, …, a_m)`.

## Theorem

1. `aᵢ = n / gcd(kᵢ, n)`.
2. The sequence `(a₁, …, a_m)` is a palindrome: `a_{m+1−i} = aᵢ` for every `i`.
3. `m` is odd, so the sequence has exactly one middle term `a_c`, with `c = (m+1)/2`.
4. The middle term is `k_c = n/2`, and `a_c = 2`.
5. `2` appears **exactly once** in the sequence.
6. `2^{n/2} ≡ −1 (mod p)`.

---

## Lemma 1 (order of a power)

If `ord(g) = n`, then `ord(g^k) = n / gcd(k, n)`.

*Proof.* Let `d = gcd(k, n)`. For any integer `t ≥ 1`:

```
g^{kt} ≡ 1  ⇔  n | kt  ⇔  (n/d) | (k/d)·t
```

Since `gcd(n/d, k/d) = 1`, Euclid's lemma gives `(n/d) | (k/d)·t ⇔ (n/d) | t`.
So the smallest such `t` is `n/d`. ∎

Taking `g = 2`, which has `ord(2) = n`, proves part (1).

## Lemma 2 (reflection)

Define `σ(k) = n − k`. Then `σ` maps `S` onto `S`, reverses order, and preserves
`gcd(k, n)`.

*Proof.*
- If `1 ≤ k ≤ n−1`, then `1 ≤ n−k ≤ n−1`.
- `gcd(n − k, n) = gcd(k, n)`, because any common divisor of `k` and `n` also
  divides `n − k`, and the reverse holds too. So `k ∈ S ⇔ σ(k) ∈ S`.
- `σ(σ(k)) = k`, so `σ` is a bijection of `S`.
- `k < k′ ⇔ n − k > n − k′`, so `σ` reverses order.

A bijection of a finite ordered set that reverses order sends the `i`-th smallest
element to the `i`-th largest. Therefore:

**`k_{m+1−i} = n − kᵢ`.** ∎

## Proof of (2): palindrome

By Lemma 1 and Lemma 2:

```
a_{m+1−i} = n / gcd(n − kᵢ, n) = n / gcd(kᵢ, n) = aᵢ
```
∎

## Proof of (3): `m` is odd

Among `1 ≤ k ≤ n−1`, exactly `φ(n)` values are coprime to `n` (`k = n` is not one
of them, since `gcd(n, n) = n > 1`). So

```
m = (n − 1) − φ(n)
```

- `n` is even, so `n − 1` is odd.
- **`φ(n)` is even for `n ≥ 3`.** The map `k ↦ n − k` pairs the units mod `n`. A
  unit fixed by this map would satisfy `k = n/2`, but `gcd(n/2, n) = n/2 > 1`, so
  `n/2` is not a unit. Therefore the units split into disjoint pairs `{k, n−k}`,
  and there are an even number of them.

odd − even = odd, so **`m` is odd**. Also `m ≥ 1`, because `n/2 ∈ S`. ∎

## Proof of (4): the middle term is 2

Let `c = (m+1)/2`. Then `m + 1 − c = c`, so Lemma 2 gives `k_c = n − k_c`, which
means **`k_c = n/2`**.

`gcd(n/2, n) = n/2`, so by Lemma 1:

```
a_c = n / (n/2) = 2
```
∎

## Proof of (5): 2 appears only once

```
aᵢ = 2  ⇔  gcd(kᵢ, n) = n/2  ⇒  (n/2) | kᵢ
```

The only multiple of `n/2` with `1 ≤ kᵢ ≤ n−1` is `kᵢ = n/2`. So only the middle
term equals `2`. ∎

## Proof of (6): the middle power is −1

Let `x = 2^{n/2}`. Then:
- `x² = 2ⁿ ≡ 1`, by Fermat's little theorem.
- `p | (x − 1)(x + 1)`, and `p` is prime, so `x ≡ 1` or `x ≡ −1`.
- `x ≢ 1`, because `ord(2) = n > n/2`.

So **`x ≡ −1 (mod p)`**. ∎

---

## Example: p = 947

`n = 946 = 2 · 11 · 43`. The order string has `m = 525` terms (odd). The middle
term is at `k = 473 = n/2`, its order is `946 / 473 = 2`, and
`2^473 ≡ 946 ≡ −1 (mod 947)`.

## Remarks

- **Edge cases.** `p = 2` is excluded, since `2 ≡ 0` is not invertible. For
  `p = 3`, `n = 2` and `S = ∅`, so the string is empty: trivially a palindrome, but
  with no middle term. That is why the theorem requires `p ≥ 5`.
- **Including `k = n` breaks the palindrome.** For `k = n`, `gcd(n, n) = n`, so the
  order is `1`. But `aᵢ = 1 ⇔ gcd(kᵢ, n) = n ⇔ kᵢ = n`, so no other term is `1`. The
  sequence would end in `1` without starting with `1`.
- **The digit string is not covered by this proof.** The theorem is about the
  sequence of numbers. Joining multi-digit orders with no separators can break the
  symmetry: for `p = 29` the sequence `14, 7, …, 14` becomes `"147…14"`, which
  reversed is `"41…741"`.
- **Nothing here is special to 2.** The proof only uses `ord(g) = n`, so the same
  result holds for any primitive root `g` of any prime `p ≥ 5`.
