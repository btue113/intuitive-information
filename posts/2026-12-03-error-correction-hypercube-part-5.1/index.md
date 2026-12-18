---
title: "Error correction on the hypercube (part 5.1): The fast Walsh–Hadamard transform, one axis at a time"
date: 2026-12-18
draft: false
slug: error-correction-hypercube-part-5-1
part: 5.1
description: "Part 5 folded any cube down to simple pieces, but its code folded the first-order pieces further instead of scoring them at once with a fast Walsh–Hadamard transform. On a first-order cube — the square, the 3-cube, the tesseract, or Mariner 9's 5-cube — every codeword is a flip recipe across the cube's axes. Walking those axes with (x + y, x − y), the same sweep as Part 3's superset_xor, scores every codeword at once and returns the exact closest answers."
series: "Error correction on the hypercube"
tags: [error-correcting-codes, reed-muller, hypercube, soft-decoding, fwht, algorithms]
---

## The problem: opening Part 5's black box

[Part 5](/intuitive-information/error-correction-hypercube-part-5/) folded any hypercube in half until it hit simple pieces. For one kind of piece, its code took a shortcut:

```rust
// first order: folded further here; the crate scores it at once
Subtree::FirstOrder | Subtree::Mixed => {}
```

Folding a first-order piece further is correct, but slower and a little less accurate than scoring it at once. This post opens that box: it scores every codeword of a first-order piece in one sweep and returns the exact closest one.

Recall [Part 5's tallies](/intuitive-information/error-correction-hypercube-part-5/#tallies): every corner arrives with a signed number (`+` leans 0, `−` leans 1, and the size is how sure), and corner `0…0` sits in layer 0 as the parity of the whole cube (or holds tally `0` when omitted, as in Parts 1–5). The best codeword to return — the **maximum-likelihood (ML)** codeword — is the one with the lowest **cost**: the sum of `|tally|` over the corners where it disagrees with the received signs.

## First-order codes, built from Part 2's layers

[Part 2](/intuitive-information/error-correction-hypercube-part-2/) built its codes in **layers**: sort the corners by how many 1s their address has, make the lowest *p* layers parity, and put the data on the rest. Each parity corner makes its **group** even: every corner whose address has 1s wherever the parity corner has them.

A **first-order** code `RM(1, m)` stops two layers short of all parity — leaving only the top corner and its *m* neighbours as data — and puts corner `0…0` back:

- **parity layers 1 to *m* − 2**: every corner with up to *m* − 2 ones (empty on the square);
- **layer 0**: corner `0…0`, the parity of the whole cube;
- **data**: what's left, the top corner `1…1` and its *m* neighbours, so *m* + 1 data bits.

| Cube | Parity layers *p* | Code (*n*, *k*) | Distance *d* | Codewords | Name |
| --- | :---: | :---: | :---: | :---: | --- |
| 2-cube (square) | 0 | `(4, 3)` | 2 | 8 | single even parity |
| 3-cube | 1 | `(8, 4)` | 4 | 16 | extended Hamming |
| 4-cube (tesseract) | 2 | `(16, 5)` | 8 | 32 | Part 2's tesseract (with `0000`) |
| 5-cube | 3 | `(32, 6)` | 16 | 64 | **Mariner 9's Mars code** |

Any bigger cube in Part 5 — like `(127, 64)` or `(255, 163)` — folds down into pieces of this exact family at the bottom of its tree.

### Encoding the 3-cube

On the 3-cube, *p* = 1 is [Part 1](/intuitive-information/error-correction-hypercube-part-1/)'s Hamming cube, plus corner `000`. The data sits on `111`, `110`, `101` and `011`; the three faces `100`, `010`, `001` are layer 1. Encode the data `1110`, one layer at a time:

{{< cube widget="face-flip" m="3" message="1110" caption="Data `1110` on `111`, `110`, `101`, `011` sets face corner `100` to 1 and `010`, `001` to 0. Hover over a face to check its corners; click a corner to flip it. Corner `000` is drawn missing, as in Parts 1 and 2; layer 0 puts it back." >}}

- **Layer 1.** The face of `100` is the back face: `101`, `110`, `111` are 1, 1, 1, three 1s, so `100` is 1. The face of `010` holds `011`, `110`, `111` = 0, 1, 1, so `010` is 0, and likewise `001` is 0.
- **Layer 0.** Corner `000`, missing from the drawing, comes back as the parity of the whole cube. The other seven corners hold four 1s, so `000` is 0.

On the cube, the four corners whose address starts with `0` (the front square, with `000`) all hold 0, and the four that start with `1` (the back square) all hold 1. From here on a codeword is written as one string of 8 bits, one per corner in address order, `000` first and `111` last:

| Corner | `000` | `001` | `010` | `011` | `100` | `101` | `110` | `111` |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Bit | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 |
| Role | layer 0 | face | face | data | face | data | data | data |

So this codeword is `0000 1111`. The data `1110` is still in it, on `111`, `110`, `101` and `011`, read from the right.

### Every codeword flips halves of the cube

Stay with the codeword just encoded, `0000 1111`, and run [Part 3](/intuitive-information/error-correction-hypercube-part-3/#step-1-every-check-in-one-sweep)'s sweep on it. Every corner comes out holding its **switch**, the XOR of its group:

- the four parity corners, `000`, `100`, `010` and `001`, hold 0: their groups are even, which is what makes the word a codeword;
- of the four data corners, two hold 1: `011` and `111`.

The sweep also runs backwards: give it the switches and it rebuilds the word. A switch that is 1 flips every corner **below** it, every corner whose 1s are a subset of its own. Rebuild `0000 1111` from its two switches, starting from all zeros:

1. **Switch `011`** flips `000`, `001`, `010`, `011`, the front half of the cube: `0000 0000` → `1111 0000`.
2. **Switch `111`** flips every corner: `1111 0000` → `0000 1111`, the codeword again.

Every codeword works the same way. Its parity corners' switches are always 0, so only the four data corners can switch, and each one flips a fixed part of the cube. The example used the first and last rows:

| Switch on | Flips the corners | Word | Which part of the cube |
| --- | --- | --- | --- |
| `011` | `000`, `001`, `010`, `011` | `1111 0000` | the front half (first digit 0) |
| `101` | `000`, `001`, `100`, `101` | `1100 1100` | the top half (middle digit 0) |
| `110` | `000`, `010`, `100`, `110` | `1010 1010` | the left half (last digit 0) |
| `111` | all eight | `1111 1111` | the whole cube |

So **every codeword is a choice of halves to flip, and whether to flip the whole cube**: 2 × 2 × 2 × 2 = 16 words, all of `(8, 4)`. Our `0000 1111` is the front half, then the whole cube.

Flipping a half makes the bit change every time you step across that half's axis. So read a codeword by the axes it **flips across**: a 3-bit **recipe** `(front–back, top–bottom, left–right)`, where `1` means the bit changes across that axis and `0` means it stays the same. That gives 8 patterns, each with its whole-cube flip:

![All 8 basic patterns of the 3-cube arranged in two rows of four mini cubes: slot 000 solid cube (0000 0000), slot 001 left/right (0101 0101), slot 010 top/bottom (0011 0011), slot 011 front/back checks (0110 0110), slot 100 front/back (0000 1111), slot 101 top/bot checks (0101 1010), slot 110 left/right checks (0011 1100), and slot 111 3D checkerboard (0110 1001).](figures/cube_8_patterns.svg)

- **Recipe `000`** flips across no axis: `0000 0000` (and its flip `1111 1111`).
- **Recipe `100`** flips only front–back: `0000 1111`, the codeword encoded above (and its flip `1111 0000`).
- **Recipe `111`** flips across every axis, a 3-D checkerboard: corner *x* is 1 when its address has an odd number of 1s, `0110 1001` (and its flip `1001 0110`).

The same holds on every *m*-cube ([proved below](#every-first-order-codeword-is-a-flip-recipe)): *m* data switches flip the *m* halves through `0…0` and one flips the whole cube, so a codeword is a recipe *a* (which axes it flips across, 2<sup>*m*</sup> choices) plus a whole-cube flip (2 choices). Corner *x* holds a `1` when *x* crosses an odd number of *a*'s axes (`(a & x).count_ones() & 1`), flipped if the whole cube is.

**The square** is the smallest case. With *p* = 0 only layer 0 is left: the four corners must hold an even number of 1s, and the data is the other three. Its 8 codewords are 4 recipes and their flips:

![Four 2×2 squares showing the four basic patterns of the square: recipe 00 flat (0000), recipe 01 vertical stripe (0101), recipe 10 horizontal stripe (0011), and recipe 11 checkerboard (0110). Blue corners are 0 (+), orange corners are 1 (−).](figures/square_patterns.svg)

Recipe `01` flips left–right (a vertical stripe, `0101`), `10` flips top–bottom (`0011`), and `11` flips across both, a checkerboard `0110`: crossing both axes flips the bit twice, back to where it started.

## Score and cost: two sides of the same bar

There are two equivalent ways to judge a candidate codeword against the received tallies:

- **Disagreement cost (lower is better):** add up `|tally|` on every corner where the codeword disagrees with the received sign. A codeword that matches every sign costs `0`.
- **Agreement score (higher is better):** on every corner, **add** `+size` if the codeword agrees with the received sign (`+` on `0` corners, `−` on `1` corners), and **subtract** `size` if it disagrees.

Why switch from cost to score? Two reasons:

1. **You never have to score a pattern's bit-flip separately:** flipping every bit just negates the agreement score. If `0011` scores `−0.6`, its opposite `1100` automatically scores `+0.6`. So scoring the 2<sup>*m*</sup> basic patterns automatically scores all 2<sup>*m*+1</sup> codewords — a negative score means the flipped pattern has a positive score of the same size.
2. **Converting any score back into its exact cost** takes one subtraction and a divide by 2, and adding and subtracting across a cube computes all of those scores at once.

Take a 3-cube `(8, 4)` block where all zeros was sent. Two corners arrive wrong, `001` at `−0.6` and `010` at `−0.5`, and two more are unsure, `000` at `+0.4` and `111` at `+0.5` (`[+0.4, −0.6, −0.5, +1.0, +1.0, +1.0, +1.0, +0.5]`). Add up all 8 sizes (ignoring signs):

$$
\text{total} = 0.4 + 0.6 + 0.5 + 1.0 + 1.0 + 1.0 + 1.0 + 0.5 = 6.0.
$$

That `6.0` is the highest score any codeword could get if it agreed with every corner. Now test all zeros (`0000 0000`): it agrees with six corners (`4.9`) and disagrees with `001` and `010` (`0.6 + 0.5 = 1.1`):

![A two-row bar diagram. Top row: total size 6.0 split into green agree (4.9) and red disagree (1.1). Bottom row: blue score bar agree minus disagree (+3.8), leaving a gap of two red 1.1 blocks (2.2 = 2 × disagree) up to 6.0. Formula below: cost = (total − score) / 2 = (6.0 − 3.8) / 2 = 1.1.](figures/score_vs_penalty.svg)

Because `total = agree + disagree` and `score = agree − disagree`, subtracting them leaves **twice** the disagreement ([short proof below](#why-total--score--2-is-the-cost)):

$$
\text{cost} = \frac{\text{total} - \text{score}}{2}.
$$

So the codeword with the **largest `|score|`** is always the exact codeword with the **lowest disagreement cost**. All zeros scores `+3.8` and costs `(6.0 − 3.8) / 2 = 1.1`.

## The slow way: score every pattern

Decoding now has a plain recipe: compute the score of every pattern, pick the largest size, and read off the codeword and its cost. The score itself is simple in terms of the tallies: **add the tally on every corner where the pattern holds 0, and subtract it on every corner where the pattern holds 1.** (That is the agree-minus-disagree rule above: a `+` tally on a 0 corner agrees, a `−` tally on a 0 corner disagrees, and the other way round on a 1 corner.)

On the example `[+0.4, −0.6, −0.5, +1.0, +1.0, +1.0, +1.0, +0.5]`:

- **Pattern `000`** (`0000 0000`) adds all eight: 0.4 − 0.6 − 0.5 + 1.0 + 1.0 + 1.0 + 1.0 + 0.5 = **+3.8**.
- **Pattern `100`** (`0000 1111`) adds the front four and subtracts the back four: (0.4 − 0.6 − 0.5 + 1.0) − (1.0 + 1.0 + 1.0 + 0.5) = **−3.2**, so its flip `1111 0000` scores +3.2.

Do that for all 8 patterns and keep the largest size:

```rust
// Brute force: score each of the 2^m patterns against all 2^m tallies `t`.
let n = t.len();
let mut best = (0, 0.0f32);
for a in 0..n {
    let mut score = 0.0;
    for x in 0..n {
        let one = (a & x).count_ones() & 1 == 1; // does pattern `a` hold 1 at corner x?
        score += if one { -t[x] } else { t[x] };
    }
    if score.abs() > best.1.abs() {
        best = (a, score);
    }
}
```

It is correct, but it takes 2<sup>*m*</sup> × 2<sup>*m*</sup> additions: 64 on the 3-cube, 1,024 on Mariner's 5-cube, 65,536 on an 8-cube. And it does the same work again and again, because it never uses the shape of the code.

Look at the two patterns above. Both hold 0 on the whole front half, so both start from the same front sum, 0.4 − 0.6 − 0.5 + 1.0 = **+0.3**. They differ only on the back half, whose sum is 1.0 + 1.0 + 1.0 + 0.5 = **+3.5**: pattern `000` adds it, pattern `100` subtracts it.

$$
\text{score}(000) = 0.3 + 3.5 = +3.8, \qquad \text{score}(100) = 0.3 - 3.5 = -3.2.
$$

**Two scores from one sum and one difference.** The brute force computed each of them from scratch, 8 additions apiece. The same thing happens inside each half for the other two axes: patterns that agree on one side of an axis share that side's sum, and differ only in whether the other side's sum is added or subtracted. Computing those sums and differences once, one axis at a time, is a sweep across the cube, and you will meet +0.3 and +3.5 again in it: they are what slots `000` and `100` hold after its second pass.

## From Part 3's sweep to the fast Walsh–Hadamard transform

Part 3 had the same problem with groups: summing each group on its own read the same corners again and again. It solved it with a sweep: one pass per axis, and in each pass every pair of corners across that axis is combined once.

- **Part 3 (`superset_xor`, on bits):** in each pass, the corner with a `0` on that axis becomes `a ⊕ b` and its neighbour keeps `b`. After *m* passes every corner holds the XOR of its group: is the word even there?
- **This post (`fwht`, on tallies):** the same passes, the same pairs. The corner with a `0` becomes `x + y` and its neighbour becomes `x − y`.

Why the change? A pattern either **stays the same** across an axis or **flips** across it. If it stays the same, it agrees with the two tallies `x` and `y` alike, so it scores their sum `x + y`; if it flips, it agrees with one and disagrees with the other, so it scores `x − y`. On bits one answer was enough: XOR is the only question a parity check asks. On tallies both answers are needed, one for each kind of pattern, so the sweep keeps both, one in each corner of the pair.

That add-and-subtract sweep is the **fast Walsh–Hadamard transform (FWHT)**. After the last pass, the corner a number ends on is its **slot**, and the slot's address turns out to be the recipe of the pattern it scores. Here it is on the square first, then on the 3-cube.

### Two passes on the square

Suppose four tallies arrive on the square: `00 = +1.2`, `01 = −0.4`, `10 = +0.8`, `11 = +0.6` (total size `3.0`). We want the agreement scores of all 4 recipes (`00`, `01`, `10`, `11`).

Handle **one axis at a time**:

1. **Pass 1 (left–right axis).** Pair each row's two corners `(x, y)` and replace them with **`(x + y, x − y)`**:
   - **Top row** (`+1.2`, `−0.4`):
     - left slot (`top +`, left–right **same**): `+1.2 + (−0.4) = +0.8`
     - right slot (`top −`, left–right **flip**): `+1.2 − (−0.4) = +1.6`
   - **Bottom row** (`+0.8`, `+0.6`):
     - left slot (`bot +`, left–right **same**): `+0.8 + 0.6 = +1.4`
     - right slot (`bot −`, left–right **flip**): `+0.8 − 0.6 = +0.2`

2. **Pass 2 (top–bottom axis).** Now pair each column's two row totals `(x, y)` and replace them with **`(x + y, x − y)`**:
   - **Left column** (`top +` = `+0.8`, `bot +` = `+1.4`):
     - top-left (`00`, same + same): `+0.8 + 1.4 = +2.2` → flat `0000`
     - bottom-left (`10`, flip + same): `+0.8 − 1.4 = −0.6` → horizontal stripe `0011` (negative means its flip `1100` scores `+0.6`)
   - **Right column** (`top −` = `+1.6`, `bot −` = `+0.2`):
     - top-right (`01`, same + flip): `+1.6 + 0.2 = +1.8` → vertical stripe `0101`
     - bottom-right (`11`, flip + flip): `+1.6 − 0.2 = +1.4` → checkerboard `0110`

![Three squares side by side. Left: received tallies +1.2, −0.4, +0.8, +0.6 (total size 3.0). Middle: Pass 1 replaces each left–right pair with (x + y, x − y), producing +0.8, +1.6 on top and +1.4, +0.2 on bottom. Right: Pass 2 replaces each top–bottom pair with (x + y, x − y), landing on all four pattern scores: +2.2 (slot 00, green winner), +1.8 (slot 01), −0.6 (slot 10), +1.4 (slot 11).](figures/fwht_square.svg)

Look at the bottom-right corner (`11`, checkerboard) in Pass 2:
`(t[00] − t[01]) − (t[10] − t[11]) = +t[00] − t[01] − t[10] + t[11]`.
Subtracting a subtraction automatically turned `11` back into a `+`.

Every single pattern's exact agreement score just landed in its own slot — in **8** additions/subtractions instead of 16. Slot `00` wins with **`+2.2`**, giving exact cost `(3.0 − 2.2) / 2 = 0.4` (matching the single error at `01 = −0.4`).

**Why each corner's address is its recipe.** Along each axis, the corner with a `0` in that axis's digit took the sum `x + y`, which counts the two sides alike (patterns that stay the **same** across that axis). The corner with a `1` took the difference `x − y`, which counts them opposite (patterns that **flip**). So each pass sorts the running totals by one more axis choice, and after *m* passes the address where a number lands records its exact flip recipe ([proved below](#why-m-passes-of-x--y-x--y-compute-every-recipe-score)).

### Three passes on the 3-cube `(8, 4)`

The 3-cube adds one axis and nothing new: one pass per axis, `(x + y, x − y)` on every pair. Here it is on the running example (`001` and `010` arrived wrong; `total = 6.0`):

{{< cube widget="fwht" tallies="0.4,-0.6,-0.5,1,1,1,1,0.5" flips="001,010" fallback="figures/fwht_cube_passes.svg" alt="Four 3-cubes showing the fast Walsh–Hadamard transform one axis at a time on [+0.4, −0.6, −0.5, +1.0 | +1.0, +1.0, +1.0, +0.5]. Start highlights 001 and 010 in red. Pass 1 pairs left–right edges; Pass 2 pairs top–bottom edges; Pass 3 pairs front–back edges, landing on +3.8 at slot 000 (green), −3.2 at slot 100 (blue), and +3.0 at slot 111 (orange). Three summary cards below rank the top three codewords: 0000 0000 (cost 1.1), 1111 0000 (cost 1.4), and 0110 1001 (cost 1.5)." caption="Press **Next pass** to run `fwht` one axis at a time. The thick blue edges are the pairs combined in that pass: each `(x, y)` becomes `(x + y, x − y)`. Red rings: the two corners that arrived wrong; after the last pass, green rings the best codeword and blue the runner-up. Then click any corner to see the codeword its number scores." >}}

In numbers, one row per pass:

```
Start:   [+0.4, −0.6, −0.5, +1.0,  +1.0, +1.0, +1.0, +0.5]
Pass 1:  [−0.2, +1.0, +0.5, −1.5,  +2.0,  0.0, +1.5, +0.5]   (left–right pairs)
Pass 2:  [+0.3, −0.5, −0.7, +2.5,  +3.5, +0.5, +0.5, −0.5]   (top–bottom pairs)
Pass 3:  [+3.8,  0.0, −0.2, +2.0,  −3.2, −1.0, −1.2, +3.0]   (front–back pairs)
```

Pass 3 is the step from the [slow way](#the-slow-way-score-every-pattern): after two passes, slot `000` holds the front half's sum, +0.3, and slot `100` the back half's, +3.5. The front–back pass turns them into 0.3 + 3.5 = **+3.8** and 0.3 − 3.5 = **−3.2**.

Read the slots as on the square (address = recipe, sign = keep or flip, cost = (total − |number|) / 2, or click a corner in the widget):

| Rank | Slot | Pattern | Number | Codeword | Cost |
| :---: | :---: | --- | :---: | --- | :---: |
| **1st** | `000` | `0000 0000` | `+3.8` | **`0000 0000`** *(the word sent)* | **`1.1`** |
| **2nd** | `100` | `0000 1111` | `−3.2` | `1111 0000` *(flipped)* | `1.4` |
| **3rd** | `111` | `0110 1001` | `+3.0` | `0110 1001` | `1.5` |

In **24** adds and subtracts (instead of 8 × 8 = 64), the sweep scored all 16 codewords of `(8, 4)` at once and handed back their exact ranked costs. *(Hold on to this exact 8-corner block — in Part 6 we will see that greedy folding falls for 2nd place `1111 0000`, while a list of 2 rescues 1st place `0000 0000`.)*

Like Part 3's sweep, it takes *m* · 2<sup>*m*</sup> operations instead of 2<sup>*m*</sup> · 2<sup>*m*</sup>:

| Cube | Code | Checking one by one | FWHT (*m* passes) | Savings |
| --- | --- | :---: | :---: | :---: |
| 2-cube | `(4, 3)` | 16 ops | **8 ops** | 2× |
| 3-cube | `(8, 4)` | 64 ops | **24 ops** | 2.7× |
| 4-cube | `(16, 5)` | 256 ops | **64 ops** | 4× |
| 5-cube (Mariner 9) | `(32, 6)` | 1,024 ops | **160 ops** | **6.4×** |
| 8-cube | `(256, 9)` | 65,536 ops | **2,048 ops** | **32×** |

## Mariner 9: decoding pictures from Mars

Before this transform ever sat at the bottom of a folding tree, it decoded pictures from Mars: [Part 2's appendix](/intuitive-information/error-correction-hypercube-part-2/#appendix-a-the-mariner-decoder) tells how Mariner 6, 7 and 9 sent 6-bit pixels as `RM(1, 5)` on a **5-cube**, 32 bits for every 6 (rate 19%, distance 16, 64 codewords) [[3]](#ref-3), and how R. R. Green's machine at JPL scored all 64 codewords with this very sweep [[1]](#ref-1): five passes, 160 additions and subtractions per pixel. What Part 2 couldn't show is how much the soft scores were worth.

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

Here is the first-order decoder Part 5's [code](/intuitive-information/error-correction-hypercube-part-5/#the-code) skipped, complete and exact for every first-order Reed–Muller code `RM(1, m)` (verified against brute-force search across `m = 2..=5`):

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

To use it in Part 5's `fold_step`, give first-order pieces their own arm instead of folding them further:

```rust
Subtree::FirstOrder => {
    let (word, _) = decode_first_order(&llrs[level..level + len]);
    bits[offset..offset + len].copy_from_slice(&word);
    return;
}
Subtree::Mixed => {}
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

In `ecc-hypercube`, this exact transform runs inside [`SclDecoder::fork_first_order`](https://github.com/btue113/ECC-HyperCube/blob/deaf03121680e3b6596cb9f5d7b3c9e7ae5f7ae9/src/list_decoder.rs#L809-L977) (unrolled for 8- and 16-corner cubes on flat lane-major slices, keeping the top *L* candidates across active paths in a bounded max-heap), and again in [`src/gldpc.rs`](https://github.com/btue113/ECC-HyperCube/blob/deaf03121680e3b6596cb9f5d7b3c9e7ae5f7ae9/src/gldpc.rs#L136-L201) across 8 small cubes in lockstep (`[f32; 8]`).

## Why it works

### Every first-order codeword is a flip recipe

In Part 2's full *m*-cube with *p* = *m* − 2 parity layers (plus layer 0 at `0…0`), a parity corner has weight at most *m* − 2, so its group is a subcube of dimension at least 2 — built out of 2-dimensional squares.

Take any flip-recipe pattern \(w(x) = \text{parity}(a \mathbin{\&} x) \oplus b\), and check its XOR on any square \(\{x,\; x \oplus e_i,\; x \oplus e_j,\; x \oplus e_i \oplus e_j\}\) spanned by two axes *i* and *j*:

- Stepping along axis *i* changes *w* by bit *i* of *a* (\(a_i\)); stepping along axis *j* changes *w* by \(a_j\).
- So the four corners hold \(w(x)\), \(w(x) \oplus a_i\), \(w(x) \oplus a_j\), and \(w(x) \oplus a_i \oplus a_j\).
- Every term appears twice, so their XOR is `0`.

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

Plugged into Part 5's folding tree, `fwht` hands back only its **1st-place** winner. Two next steps both unlock more from this exact same butterfly:

1. **Part 6 — Lists, larger cubes, and the limits of folding:** hand Part 5's folding tree a short **list** of paths (`top_k_first_order` keeps the top *L* candidates at every first-order piece), combine lists with tilts, push up to *n* = 512 and 1024 against 5G polar codes, and see the two walls where folding one big cube runs out of road.
2. **Part 7 — Many small cubes (`HypercubeGldpc`):** break a 512-, 1,024-, or 2,048-bit block into many small Hamming tesseracts `(16, 11)` — the *duals* of this post's `(16, 5)` first-order tesseract — and upgrade `fwht` to return **soft tallies** so neighboring cubes can talk to each other until every check agrees.

## References

1. <span id="ref-1"></span>R. R. Green, ["A serial orthogonal decoder,"](https://descanso.jpl.nasa.gov/history/pdf/sps37-39v4_p247-252.pdf) *JPL Space Programs Summary* 37-39-IV, pp. 247–253, 1966.
2. <span id="ref-2"></span>I. S. Reed, ["A class of multiple-error-correcting codes and the decoding scheme,"](https://doi.org/10.1109/TIT.1954.1057465) *Transactions of the IRE Professional Group on Information Theory*, vol. 4, no. 4, pp. 38–49, 1954; D. E. Muller, "Application of Boolean algebra to switching circuit design and to error detection," *Transactions of the IRE Professional Group on Electronic Computers*, EC-3, pp. 6–12, 1954.
3. <span id="ref-3"></span>G. D. Forney, [*Principles of Digital Communication II*, Chapter 1](https://ocw.mit.edu/courses/6-451-principles-of-digital-communication-ii-spring-2005/586348b4c9923d82157938ca47aef270_chap1_3.pdf), MIT OpenCourseWare 6.451, 2005.
