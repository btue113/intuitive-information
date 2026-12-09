---
title: "Error correction on the hypercube (part 5.1): The fast Walsh–Hadamard transform, one axis at a time"
date: 2026-12-03
draft: true
slug: error-correction-hypercube-part-5-1
part: 5.1
description: "Part 5 folded any cube down to simple pieces and left the first-order case as a one-line comment: fast Walsh–Hadamard transform. On a first-order cube — the square, the 3-cube, the tesseract, or Mariner 9's 5-cube — every codeword is a flip recipe across the cube's axes. Walking those axes with (x + y, x − y), the same sweep as Part 3's superset_xor, scores every codeword at once and returns the exact closest answers."
series: "Error correction on the hypercube"
tags: [error-correcting-codes, reed-muller, hypercube, soft-decoding, fwht, algorithms]
---

## The problem: opening Part 5's black box

[Part 5](/intuitive-information/error-correction-hypercube-part-5/) folded any hypercube in half until it hit simple pieces — and left one line of its code as a comment:

```rust
Subtree::FirstOrder => { /* fast Walsh–Hadamard transform */ return; }
```

This post opens that box.

Recall [Part 5's tallies](/intuitive-information/error-correction-hypercube-part-5/#tallies): every corner arrives with a signed number (`+` leans 0, `−` leans 1, and the size is how sure), and corner `0…0` sits in layer 0 as the parity of the whole cube (or holds tally `0` when omitted, as in Parts 1–4). The best codeword to return — the **maximum-likelihood (ML)** codeword — is the one with the lowest **cost**: the sum of `|tally|` over the corners where it disagrees with the received signs.

A **first-order** cube `RM(1, m)` has *p* = *m* − 2 parity layers (two layers short of all parity, leaving just the top corner `1…1` and its *m* neighbours as data):

| Cube | Parity layers *p* | Code (*n*, *k*) | Distance *d* | Codewords | Name |
| --- | :---: | :---: | :---: | :---: | --- |
| 2-cube (square) | 0 | `(4, 3)` | 2 | 8 | single even parity |
| 3-cube | 1 | `(8, 4)` | 4 | 16 | extended Hamming |
| 4-cube (tesseract) | 2 | `(16, 5)` | 8 | 32 | Part 2's tesseract (with `0000`) |
| 5-cube | 3 | `(32, 6)` | 16 | 64 | **Mariner 9's Mars code** |

Any bigger cube in Part 5 — like `(127, 64)` or `(255, 163)` — folds down into pieces of this exact family at the bottom of its tree. Each piece has 2<sup>*m*+1</sup> codewords. Testing them one by one takes \(2^m \cdot 2^m\) additions; the fast Walsh–Hadamard transform scores **every codeword at once** in \(m \cdot 2^m\) additions and subtractions, using nothing but the axes of the cube.

### Agreement score and cost: two sides of the same bar

There are two equivalent ways to judge a candidate codeword against the received tallies:

- **Disagreement cost (lower is better):** add up `|tally|` on every corner where the codeword disagrees with the received sign. A codeword that matches every sign costs `0`.
- **Agreement score (higher is better):** on every corner, **add** `+size` if the codeword agrees with the received sign, and **subtract** `−size` if it disagrees.

Why switch from cost to score? Because adding and subtracting across a cube computes **agreement scores** for every codeword in one sweep — and converting any agreement score back into the exact disagreement cost takes one subtraction and a divide by 2.

Take an 8-corner example where the received tallies are `[+0.4, −0.6, −0.5, +1.0, +1.0, +1.0, +1.0, +0.5]`. Add up all 8 sizes (ignoring signs):

$$
\text{total} = 0.4 + 0.6 + 0.5 + 1.0 + 1.0 + 1.0 + 1.0 + 0.5 = 6.0.
$$

That `6.0` is the highest score any codeword could get if it agreed with every corner. Now test all zeros (`0000 0000`): it agrees with six corners (`4.9`) and disagrees with `001` and `010` (`0.6 + 0.5 = 1.1`):

![A two-row bar diagram. Top row: total size 6.0 split into green agree (4.9) and red disagree (1.1). Bottom row: blue score bar agree minus disagree (+3.8), leaving a gap of two red 1.1 blocks (2.2 = 2 × disagree) up to 6.0. Formula below: cost = (total − score) / 2 = (6.0 − 3.8) / 2 = 1.1.](figures/score_vs_penalty.svg)

Because `total = agree + disagree` and `score = agree − disagree`, subtracting them leaves **twice** the disagreement:

$$
\text{cost} = \frac{\text{total} - \text{score}}{2}.
$$

So the codeword with the **highest agreement score** is always the exact codeword with the **lowest disagreement cost**.

## What first-order codewords look like on a cube

Before touching any algorithm, look at the codewords themselves.

### The square `(4, 3)`

On the 2-cube (corners `00`, `01`, `10`, `11`), the only check is layer 0: all four corners hold an even number of 1s. Out of 16 possible 4-bit words, 8 pass — **4 basic patterns** and their exact bit-flips (where every 0 becomes 1 and every 1 becomes 0):

![Four 2×2 squares showing the four basic patterns of the square: recipe 00 flat (0000), recipe 01 vertical stripe (0101), recipe 10 horizontal stripe (0011), and recipe 11 checkerboard (0110). Blue corners are 0 (+), orange corners are 1 (−).](figures/square_patterns.svg)

Look at what separates those 4 patterns across the two axes of the square:

- Along the **horizontal** axis, does the bit stay the **same** (`0`) or **flip** (`1`)?
- Along the **vertical** axis, does it stay the **same** (`0`) or **flip** (`1`)?

That gives each pattern a 2-bit **flip recipe** `(vertical, horizontal)`:

- **`00` (same, same):** flat `0000` (and its flip `1111`).
- **`01` (same, flip):** vertical stripe `0101` (and its flip `1010`).
- **`10` (flip, same):** horizontal stripe `0011` (and its flip `1100`).
- **`11` (flip, flip):** checkerboard `0110` (and its flip `1001`) — moving across *either* axis flips the bit, so moving across *both* axes (`00 → 01 → 11`) flips twice and comes back to `0`!

To compute any pattern's agreement score against four tallies `t`: put `+` on every `0` corner and `−` on every `1` corner, and add them up. And you **never have to score a pattern's bit-flip separately**: flipping every bit just negates the agreement score. If `0011` scores `−0.6`, its opposite `1100` automatically scores `+0.6`.

### The 3-cube `(8, 4)`

Add a third dimension (`depth`). On the full 3-cube with *p* = 1, every face and the whole cube must be even. That leaves 16 valid codewords: **8 basic patterns** and their exact bit-flips.

Every one of the 8 patterns is built by the exact same **3-bit flip recipe** `(depth, vertical, horizontal)`: start with `0` at corner `000`, and for each of the 3 axes decide whether stepping along that axis stays the **same (`0`)** or **flips (`1`)**:

![All 8 basic patterns of the 3-cube arranged in two rows of four mini cubes: slot 000 solid cube (0000 0000), slot 001 left/right (0101 0101), slot 010 top/bottom (0011 0011), slot 011 front/back checks (0110 0110), slot 100 front/back (0000 1111), slot 101 top/bot checks (0101 1010), slot 110 left/right checks (0011 1100), and slot 111 3D checkerboard (0110 1001).](figures/cube_8_patterns.svg)

Look closely at three of those slots — we will see them again in a moment:

- **Slot `000` (solid cube):** stays the same on all 3 axes → `0000 0000` (flip: `1111 1111`).
- **Slot `100` (front / back):** flips only when stepping from front (`0xy`) to back (`1xy`) → `0000 1111` (flip: `1111 0000`).
- **Slot `111` (3D checkerboard):** flips across **every** axis. Corner `x` is `1` when reaching it from `000` takes an **odd** number of axis steps (an odd number of `1`s in `x`'s address), and `0` when even → **`0110 1001`** (flip: `1001 0110`).

The exact same rule holds on every *m*-cube ([proved below](#every-first-order-codeword-is-a-flip-recipe)): a codeword of `RM(1, m)` picks a subset of axes *a* to flip (2<sup>*m*</sup> choices) and whether corner `0…0` starts at `0` or `1` (2 choices), giving all 2<sup>*m*+1</sup> codewords. Corner *x* holds a `1` when *x* crosses an odd number of *a*'s flipped axes (`(a & x).count_ones() & 1`).

## Scoring every pattern at once: the add-and-subtract sweep

Now the payoff. Why compute each of the 2<sup>*m*</sup> recipe scores from scratch when neighboring recipes share the exact same partial sums along every axis?

### Two passes on the square

Suppose four tallies arrive on the square: `00 = +1.2`, `01 = −0.4`, `10 = +0.8`, `11 = +0.6` (total size `3.0`). We want the agreement scores of all 4 recipes (`00`, `01`, `10`, `11`).

Handle **one axis at a time**:

1. **Pass 1 (horizontal axis).** Pair each row's two corners `(x, y)` and replace them with **`(x + y, x − y)`**:
   - **Top row** (`+1.2`, `−0.4`):
     - left slot (`top +`, horizontal **same**): `+1.2 + (−0.4) = +0.8`
     - right slot (`top −`, horizontal **flip**): `+1.2 − (−0.4) = +1.6`
   - **Bottom row** (`+0.8`, `+0.6`):
     - left slot (`bot +`, horizontal **same**): `+0.8 + 0.6 = +1.4`
     - right slot (`bot −`, horizontal **flip**): `+0.8 − 0.6 = +0.2`

2. **Pass 2 (vertical axis).** Now pair each column's two row totals `(x, y)` and replace them with **`(x + y, x − y)`**:
   - **Left column** (`top +` = `+0.8`, `bot +` = `+1.4`):
     - top-left (`00`, same + same): `+0.8 + 1.4 = +2.2` → flat `0000`
     - bottom-left (`10`, flip + same): `+0.8 − 1.4 = −0.6` → horizontal stripe `0011` (negative means its flip `1100` scores `+0.6`!)
   - **Right column** (`top −` = `+1.6`, `bot −` = `+0.2`):
     - top-right (`01`, same + flip): `+1.6 + 0.2 = +1.8` → vertical stripe `0101`
     - bottom-right (`11`, flip + flip): `+1.6 − 0.2 = +1.4` → checkerboard `0110`!

![Three squares side by side. Left: received tallies +1.2, −0.4, +0.8, +0.6 (total size 3.0). Middle: Pass 1 replaces each horizontal row pair with (x + y, x − y), producing +0.8, +1.6 on top and +1.4, +0.2 on bottom. Right: Pass 2 replaces each vertical column pair with (x + y, x − y), landing on all four pattern scores: +2.2 (slot 00, green winner), +1.8 (slot 01), −0.6 (slot 10), +1.4 (slot 11).](figures/fwht_square.svg)

Look at the bottom-right corner (`11`, checkerboard) in Pass 2:
`(t[00] − t[01]) − (t[10] − t[11]) = +t[00] − t[01] − t[10] + t[11]`.
Subtracting a subtraction automatically turned `11` back into a `+`!

Every single pattern's exact agreement score just landed in its own slot — in **8** additions/subtractions instead of 16. Slot `00` wins with **`+2.2`**, giving exact cost `(3.0 − 2.2) / 2 = 0.4` (matching the single error at `01 = −0.4`).

### Three passes on the 3-cube `(8, 4)`

Do the exact same thing across all 3 axes on our 8-corner example (`all zeros` sent; `001 = −0.6` and `010 = −0.5` wrong; total size = `6.0`):

```
Start:   [+0.4, −0.6, −0.5, +1.0,  +1.0, +1.0, +1.0, +0.5]
Pass 1:  [−0.2, +1.0, +0.5, −1.5,  +2.0,  0.0, +1.5, +0.5]   (horizontal pairs)
Pass 2:  [+0.3, −0.5, −0.7, +2.5,  +3.5, +0.5, +0.5, −0.5]   (vertical pairs)
Pass 3:  [+3.8,  0.0, −0.2, +2.0,  −3.2, −1.0, −1.2, +3.0]   (depth pairs)
```

![Four 3-cubes showing the fast Walsh–Hadamard transform one axis at a time on [+0.4, −0.6, −0.5, +1.0 | +1.0, +1.0, +1.0, +0.5]. Start highlights 001 and 010 in red. Pass 1 pairs horizontal edges; Pass 2 pairs vertical edges; Pass 3 pairs depth edges, landing on +3.8 at slot 000 (green), −3.2 at slot 100 (blue), and +3.0 at slot 111 (orange). Three summary cards below rank the top three codewords: 0000 0000 (cost 1.1), 1111 0000 (cost 1.4), and 0110 1001 (cost 1.5).](figures/fwht_cube_passes.svg)

Read the three biggest numbers (by absolute value) straight off the final cube:

1. **1st place — slot `000` (`+3.8`):** positive means keep the solid pattern `0000 0000`. Cost = `(6.0 − 3.8) / 2 = 1.1`. That is the true codeword we sent!
2. **2nd place — slot `100` (`−3.2`):** negative means take the **flip** of the front/back split (`0000 1111` flipped → `1111 0000`). Cost = `(6.0 − 3.2) / 2 = 1.4`.
3. **3rd place — slot `111` (`+3.0`):** positive means keep the 3D checkerboard `0110 1001`. Cost = `(6.0 − 3.0) / 2 = 1.5`.

Not only did the sweep find the exact closest codeword in **24** adds/subtracts (instead of 16 × 8 = 128), it handed us the exact ranked cost of **every** codeword of `(8, 4)` at once. *(Hold on to this exact 8-corner block — in [Part 6](/intuitive-information/error-correction-hypercube-part-6/) we will see that greedy folding falls for 2nd place `1111 0000`, while a list of 2 rescues 1st place `0000 0000`!)*

### Part 3's butterfly, wearing a new hat

Compare this sweep with [Part 3's `superset_xor`](/intuitive-information/error-correction-hypercube-part-3/#step-1-every-check-in-one-sweep):

- **Part 3 (`superset_xor` on bits):** walk the *m* axes; replace every pair `(a, b)` with `(a ⊕ b, b)`.
- **Part 5.1 (`fwht` on tallies):** walk the **exact same *m* axes**; replace every pair `(x, y)` with `(x + y, x − y)`.

That add-and-subtract sweep is the **fast Walsh–Hadamard transform (FWHT)**. Like `superset_xor`, it runs in \(O(n \log n)\) — specifically *m* · 2<sup>*m*</sup> operations instead of \(2^m \cdot 2^m\):

| Cube | Code | Checking one by one | FWHT (*m* passes) | Savings |
| --- | --- | :---: | :---: | :---: |
| 2-cube | `(4, 3)` | 16 ops | **8 ops** | 2× |
| 3-cube | `(8, 4)` | 64 ops | **24 ops** | 2.7× |
| 4-cube | `(16, 5)` | 256 ops | **64 ops** | 4× |
| 5-cube (Mariner 9) | `(32, 6)` | 1,024 ops | **160 ops** | **6.4×** |
| 8-cube | `(256, 9)` | 65,536 ops | **2,048 ops** | **32×** |

## Mariner 9: decoding pictures from Mars

Before this transform ever sat at the bottom of a folding tree, it decoded pictures from Mars. In 1969 and 1971, NASA's Mariner 6, 7, and 9 spacecraft sent 6-bit pixel brightnesses (`0` to `63`) encoded onto a **5-cube** as `RM(1, 5)` — sending 32 bits for every 6 data bits (rate 19%, minimum distance 16, 64 codewords) [[3]](#ref-3).

To decode those weak Mars signals on the ground, R. R. Green at JPL built his 1966 "Green machine" [[1]](#ref-1): the exact 5-pass Walsh–Hadamard sweep above (160 additions/subtractions per pixel).

Look at what happens when we run `ecc-hypercube`'s decoders on Mariner 9's `(32, 6)` code over Gaussian noise, comparing **uncoded 6-bit pixels**, **Part 2/3 hard voting**, **hard FWHT** (feeding rounded ±1 bits into FWHT), and **soft FWHT** (Mariner 9's decoder):

![Word error rate of 6-bit pixels vs Eb/N0 on Gaussian noise for Mariner 9's RM(1, 5) = (32, 6) code. Part 2/3 hard voting (red) sits almost on top of uncoded 6-bit pixels (dashed grey). Hard FWHT on ±1 bits (orange) gains ~0.8 dB. Soft FWHT (thick blue) drops ~3.7 dB left of uncoded at WER 10⁻³, saving more than half the transmit power.](figures/mariner_wer.svg)

| Decoder on Mariner `(32, 6)` | WER at 4 dB | WER at 5 dB | WER at 6 dB | Eb/N0 for WER 10<sup>−3</sup> | 1-thread time |
| --- | :---: | :---: | :---: | :---: | :---: |
| Uncoded 6-bit pixels | `7.3e-2` | `3.5e-2` | `1.4e-2` | 8.1 dB | — |
| Part 2/3 hard voting | `9.3e-2` | `4.0e-2` | `1.2e-2` | 7.5 dB | 0.32 µs |
| Hard FWHT (±1 bits) | `3.5e-2` | `1.2e-2` | `3.1e-3` | 6.7 dB | 0.24 µs |
| **Soft FWHT (Mariner 9)** | **`2.2e-3`** | **`3.4e-4`** | **`2.5e-5`** | **4.4 dB** | **0.24 µs** |

Look at the red and dashed grey curves: **with hard voting, Mariner's 5-cube barely beats sending raw uncoded pixels.** Why? Because spreading a radio's fixed power per pixel across 32 bits instead of 6 makes every individual bit 5.3× weaker, so rounding every bit first destroys almost all the benefit of the extra parity.

Keeping soft tallies and decoding with FWHT unlocks the whole gain: **500× fewer pixel errors at 6 dB**, **~3.7 dB less power** than uncoded at WER 10<sup>−3</sup> (more than half the spacecraft's transmit power saved), and it runs in **0.24 µs** per pixel — faster than Part 3's hard voter.

*(Even on rounded ±1 bits, FWHT beats Part 2/3 hard voting by ~0.8 dB: voting only guarantees up to 7 flips on 31 corners, whereas FWHT includes corner `00000` and always finds the exact nearest of all 64 codewords.)*

## The code

Here is the missing `Subtree::FirstOrder` arm from [Part 5](/intuitive-information/error-correction-hypercube-part-5/#the-code), complete and exact for every first-order Reed–Muller code `RM(1, m)` (tested in `source/post.rs` against brute-force search across `m = 2..=5`):

```rust
/// Fast Walsh-Hadamard transform (in place).
/// One pass per axis of the cube: replaces each pair (x, y) with (x + y, x - y).
/// After m passes, buf[a] is the agreement score of flip-recipe `a`.
fn fwht(buf: &mut [f32]) {
    let mut half = 1;
    while half < buf.len() {
        for block in buf.chunks_exact_mut(2 * half) {
            let (lo, hi) = block.split_at_mut(half);
            for (x, y) in lo.iter_mut().zip(hi.iter_mut()) {
                (*x, *y) = (*x + *y, *x - *y);
            }
        }
        half *= 2;
    }
}

/// Build the codeword for flip-recipe `a`, optionally flipped (`invert = true`).
/// Corner `x` is 1 when `x` crosses an odd number of `a`'s flipped axes.
fn pattern(len: usize, a: usize, invert: bool) -> Vec<bool> {
    (0..len)
        .map(|x| ((a & x).count_ones() & 1 != 0) ^ invert)
        .collect()
}

/// Exact maximum-likelihood decoder for any first-order Reed-Muller code RM(1, m)
/// — including (4, 3), (8, 4), (16, 5), and Mariner 9's (32, 6).
/// Drops straight into Part 5's `Subtree::FirstOrder` arm.
/// Returns `(closest_codeword, disagreement_cost)`.
fn decode_first_order(tallies: &[f32]) -> (Vec<bool>, f32) {
    let total: f32 = tallies.iter().map(|t| t.abs()).sum();
    let mut h = tallies.to_vec();
    fwht(&mut h);

    // Largest |h[a]| = highest agreement score = lowest disagreement cost.
    let (best_a, &best_h) = h
        .iter()
        .enumerate()
        .max_by(|a, b| a.1.abs().total_cmp(&b.1.abs()))
        .unwrap();

    let invert = best_h < 0.0;
    let cost = (0.5 * (total - best_h.abs())).max(0.0);
    (pattern(tallies.len(), best_a, invert), cost)
}
```

And if a decoder wants not just the single winner, but the ***k* cheapest codewords** of a first-order subcube, `fwht` already computed all 2*n* costs at once:

```rust
/// Return the `k` cheapest `(cost, codeword)` candidates of RM(1, m) at once.
/// Part 6's list decoder plugs directly into this step whenever a cube folds down
/// to a first-order subcube.
fn top_k_first_order(tallies: &[f32], k: usize) -> Vec<(f32, Vec<bool>)> {
    let total: f32 = tallies.iter().map(|t| t.abs()).sum();
    let mut h = tallies.to_vec();
    fwht(&mut h);

    let mut cands = Vec::with_capacity(2 * tallies.len());
    for (a, &ha) in h.iter().enumerate() {
        cands.push(((0.5 * (total - ha)).max(0.0), a, false));
        cands.push(((0.5 * (total + ha)).max(0.0), a, true));
    }
    cands.sort_by(|x, y| x.0.total_cmp(&y.0));
    cands.truncate(k);
    cands
        .into_iter()
        .map(|(cost, a, inv)| (cost, pattern(tallies.len(), a, inv)))
        .collect()
}
```

In `ecc-hypercube`, this exact loop runs inside [`ListDecoder::fork_first_order`](https://github.com/btue113/ECC-HyperCube/blob/main/src/list_decoder.rs#L313-L341) across all *L* list paths side by side (`[f32; L]`), and again in [`src/gldpc.rs`](https://github.com/btue113/ECC-HyperCube/blob/main/src/gldpc.rs#L173-L190) across 8 small cubes at a time (`[f32; 8]`).

## Why it works

### Every first-order codeword is a flip recipe

In Part 2's full *m*-cube with *p* = *m* − 2 parity layers (plus layer 0 at `0…0`), a parity corner has weight at most *m* − 2, so its group is a subcube of dimension at least 2 — built out of 2-dimensional squares.

Take any flip-recipe pattern \(w(x) = \text{parity}(a \mathbin{\&} x) \oplus b\), and check its XOR on any square \(\{x,\; x \oplus e_i,\; x \oplus e_j,\; x \oplus e_i \oplus e_j\}\) spanned by two axes *i* and *j*:

- Stepping along axis *i* changes *w* by bit *i* of *a* (\(a_i\)); stepping along axis *j* changes *w* by \(a_j\).
- So the four corners hold \(w(x)\), \(w(x) \oplus a_i\), \(w(x) \oplus a_j\), and \(w(x) \oplus a_i \oplus a_j\).
- Every term appears twice, so their XOR is `0`!

Every square is even, therefore every higher-dimensional parity group (which is a union of disjoint squares) is even too. That proves all 2<sup>*m*+1</sup> distinct pairs `(a, b)` are valid codewords. Since `RM(1, m)` has *k* = *m* + 1 data corners (weight *m* and *m* − 1), there are only 2<sup>*m*+1</sup> codewords in total — so the flip recipes are **all** of them.

### Why *m* passes of `(x + y, x − y)` compute every recipe score

Follow the array `h` after the first *j* passes (axes `0` through `j − 1`). Claim: `h[a]` holds the agreement score over the *j*-dimensional subcube matching *a* on the remaining upper bits, using *a*'s lowest *j* bits as the flip recipe:

$$
h[a] = \sum_{x \text{ matches } a \text{ above } j} (-1)^{\operatorname{parity}(a_{\text{low}} \mathbin{\&} x_{\text{low}})}\, t[x].
$$

- **Before pass 1 (*j* = 0):** each subcube is a single corner, so `h[a] = t[a]`.
- **Pass for axis *j*:** pair each index `a0` (bit *j* = `0`) with its neighbor `a1 = a0 ^ (1 << j)` (bit *j* = `1`). Both already hold the exact partial sum over the lower *j* axes:
  - `a0` (recipe wants **same** across axis *j*) gets `h[a0] + h[a1]`;
  - `a1` (recipe wants **flip** across axis *j*) gets `h[a0] − h[a1]`.

After all *m* passes (*j* = *m*), no upper bits remain, so `h[a]` is the exact agreement score of recipe *a* over all 2<sup>*m*</sup> corners of the cube.

### Why `(total − score) / 2` is the cost

Write \(A\) for the sum of `|t[x]|` where codeword *w* agrees with the sign of `t[x]`, and \(D\) for the sum where *w* disagrees. Then \(\text{total} = \sum |t[x]| = A + D\), while the agreement score is \(S = A - D\). Subtracting gives \(\text{total} - S = 2D\), so \(D = (\text{total} - S) / 2\). For a negative `fwht` output \(H[a] < 0\), the flipped pattern has positive score \(S = -H[a] = |H[a]|\), so its cost is \((\text{total} - |H[a]|) / 2\).

As shown in [Part 5](/intuitive-information/error-correction-hypercube-part-5/#min-sum-and-why-the-tallies-scale-doesnt-matter), multiplying every tally by the same positive constant scales every `fwht` output and every cost by that constant, so raw voltages work without knowing the noise spread σ.

### What was checked by computer

The verification script (`source/post.rs`) checks every claim in this post directly:

- the 2-cube worked example `[+1.2, −0.4, +0.8, +0.6]` produces `H = [+2.2, +1.8, −0.6, +1.4]`, winning on `0000` at cost `0.4`;
- the 3-cube worked example `[+0.4, −0.6, −0.5, +1.0 | +1.0, +1.0, +1.0, +0.5]` produces `H = [+3.8, 0.0, −0.2, +2.0, −3.2, −1.0, −1.2, +3.0]`, ranking `0000 0000` (`1.1`), `1111 0000` (`1.4`), and `0110 1001` (`1.5`) as the top three;
- every recipe pattern for *m* = 2 through 6 passes all Part 2 parity checks via `superset_xor`;
- across 800 random noisy blocks (*m* = 2..5), `decode_first_order` and `top_k_first_order` match exhaustive brute-force ranking over all 2<sup>*m*+1</sup> codewords to floating-point precision.

## What's next

Part 5's single-path decoder only asks `fwht` for its **1st-place** winner. Two next steps both unlock more from this exact same butterfly:

1. **[Part 6](/intuitive-information/error-correction-hypercube-part-6/) — Lists, larger cubes, and the limits of folding:** hand Part 5's folding tree a short **list** of paths (`top_k_first_order` keeps the top *L* candidates at every first-order piece), combine lists with tilts, push up to *n* = 512 and 1024 against 5G polar codes, and see the two walls where folding one big cube runs out of road.
2. **Part 7 — Many small cubes (`HypercubeGldpc`):** break a 512-, 1,024-, or 2,048-bit block into many small Hamming tesseracts `(16, 11)` — the *duals* of this post's `(16, 5)` first-order tesseract — and upgrade `fwht` to return **soft tallies** so neighboring cubes can talk to each other until every check agrees.

## References

1. <span id="ref-1"></span>R. R. Green, ["A serial orthogonal decoder,"](https://descanso.jpl.nasa.gov/history/pdf/sps37-39v4_p247-252.pdf) *JPL Space Programs Summary* 37-39-IV, pp. 247–253, 1966.
2. <span id="ref-2"></span>I. S. Reed, ["A class of multiple-error-correcting codes and the decoding scheme,"](https://doi.org/10.1109/TIT.1954.1057465) *Transactions of the IRE Professional Group on Information Theory*, vol. 4, no. 4, pp. 38–49, 1954; D. E. Muller, "Application of Boolean algebra to switching circuit design and to error detection," *Transactions of the IRE Professional Group on Electronic Computers*, EC-3, pp. 6–12, 1954.
3. <span id="ref-3"></span>G. D. Forney, [*Principles of Digital Communication II*, Chapter 1](https://ocw.mit.edu/courses/6-451-principles-of-digital-communication-ii-spring-2005/586348b4c9923d82157938ca47aef270_chap1_3.pdf), MIT OpenCourseWare 6.451, 2005.
