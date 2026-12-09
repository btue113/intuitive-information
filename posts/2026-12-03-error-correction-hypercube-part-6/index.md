---
title: "Error correction on the hypercube (part 6): Lists, larger cubes, and the limits of folding"
date: 2026-12-03
draft: true
slug: error-correction-hypercube-part-6
part: 6
description: "Part 5 tilted the cube so every corner gets a turn on the strong side of the folding tree, yet each copy still commits to one answer at every close fold. Keeping a short list of paths attacks the bias from the other end, brings a second exact optimality proof for free, and combines with tilting to beat 5G polar codes from n = 128 through n = 512 — before hitting two hard walls that force a different architecture."
series: "Error correction on the hypercube"
tags: [error-correcting-codes, reed-muller, polar-codes, hypercube, soft-decoding, algorithms]
---

## The problem: tilting alone is still greedy

[Part 5](/intuitive-information/error-correction-hypercube-part-5/) folded any hypercube in half on soft tallies and tilted the cube to break folding's left-to-right bias. On `(127, 64)` at 3 dB, 32 tilted copies cut word errors by more than 100× over a single fold (`7.9e-2` down to `7.2e-4`).

Yet every tilted copy in Part 5 still commits to **one** answer at every fold. If the first fold is a near coin flip, that copy locks in a guess and never looks back.

Push one dimension higher, to the 8-cube **`(256, 93)`** (`RM(3, 8)`) or the 9-cube **`(512, 256)`** (`RM(4, 9)`), and two questions show up at once:

1. **What happens when we keep more than one answer?** Instead of betting everything on a single greedy path, carry a short **list** of *L* candidate paths through the folding tree — and combine lists with Part 5's tilts.
2. **Where does folding one big cube stop?** How far can lists, tilts, and early stopping take Part 2's Reed–Muller code against 5G polar codes and the theoretical limit — and what finally stops it?

*(One small convention change from Part 5: in the measurements below, we keep corner `0…0` in the transmitted block as layer 0 — giving `(128, 64)`, `(256, 93)`, `(256, 163)`, `(512, 256)`, and `(1024, 386)` — so we can compare apples-to-apples against 5G polar codes of the exact same `(n, k)`. To run on Part 5's punctured code without `0…0`, simply set `tallies[0] = 0`.)*

## Keeping a short list: don't bet everything on one close call

### A close fold fools greedy decoding

Look back at the exact 8-corner 3-cube `(8, 4)` block from [Part 5.1](/intuitive-information/error-correction-hypercube-part-5-1/#three-passes-on-the-3-cube-8-4). All zeros was sent; two corners on the front half (`001 = −0.6`, `010 = −0.5`) arrived wrong, while `000` (`+0.4`) and `111` (`+0.5`) are hesitant:

| Corner | `000` | `001` | `010` | `011` | `100` | `101` | `110` | `111` |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Tally | +0.4 | **−0.6** | **−0.5** | +1.0 | +1.0 | +1.0 | +1.0 | +0.5 |

In Part 5.1, the fast Walsh–Hadamard transform scored all 16 codewords directly and ranked **`0000 0000` first (cost `1.1`)** and **`1111 0000` second (cost `1.4`)**.

Now watch what happens if we fold this cube once along its first bit (`0xy` paired with `1xy`) using [Part 5's min-sum rule](/intuitive-information/error-correction-hypercube-part-5/#two-corners-two-questions):

- `000–100`: *f*(+0.4, +1.0) = **+0.4**
- `001–101`: *f*(−0.6, +1.0) = **−0.6**
- `010–110`: *f*(−0.5, +1.0) = **−0.5**
- `011–111`: *f*(+1.0, +0.5) = **+0.5**

The four wires sum to `+0.4 − 0.6 − 0.5 + 0.5 = −0.2`. Greedy folding (`L = 1`) sees a negative sum and locks in ***u* = 1 ("opposite")** — even though the vote was a near coin flip.

### Keep both branches, and track the exact cost

Instead of committing at a close call, keep the ***L* cheapest paths** alive as the decoder walks the tree. Whenever a path's decided bit disagrees with a tally's sign, the path pays **`|tally|`** into its running cost.

Watch a list of just ***L* = 2** handle the exact same block:

![Left: the 3-cube with received tallies and wire values +0.4, −0.6, −0.5, +0.5 summing to −0.2 (narrowly leaning u = 1). Right: two branches side by side. Branch A (u = 1) starts ahead with cost 0.9, but its combined back square [+0.6, +1.6, +1.5, −0.5] is odd and pays +0.5 to flip 111, finishing at 1.4. Branch B (u = 0) starts behind at 1.1, gets an all-positive even back square [+1.4, +0.4, +0.5, +1.5] for +0.0, and wins at 1.1.](figures/list_fork.svg)

Look at the two branches as the back square weighs in:

- **Branch A (*u* = 1, the bait):** disagrees with wires `+0.4` and `+0.5`, paying `0.9` at Step 1 (ahead by `0.2`). Combining `b − a` gives `[+0.6, +1.6, +1.5, −0.5]` — one negative corner (`111`), which is **odd**. Restoring even parity flips `111` for `+0.5`, landing on total cost **`1.4`** (codeword `1111 0000`).
- **Branch B (*u* = 0, the truth):** disagrees with wires `−0.6` and `−0.5`, paying `1.1` at Step 1 (behind by `0.2`). Combining `b + a` gives `[+1.4, +0.4, +0.5, +1.5]` — all positive and **even**, paying `+0.0`, landing on total cost **`1.1`** (codeword `0000 0000`) — **winner!**

Now check both totals against the **original 8 received tallies**:

- `0000 0000` disagrees with `001` (`−0.6`) and `010` (`−0.5`): `0.6 + 0.5 = 1.1`.
- `1111 0000` disagrees with `000` (`+0.4`) and `011` (`+1.0`): `0.4 + 1.0 = 1.4`.

That match is exact on **every** block and **every** cube size. **Accumulating min-sum penalties down the folding tree ALWAYS equals the exact disagreement cost of the finished codeword against the original received tallies** ([proved in four lines below](#min-sum-costs-equal-exact-disagreement-cost)). So a list decoder is not ranking paths with a rough heuristic: it is searching for the true **maximum-likelihood (ML)** codeword.

### How the four simple pieces fork a list

On any *m*-cube, keeping *L* paths leaves `min_sum` and `b ± a` untouched (each path simply folds and combines its own tallies) and upgrades [Part 5's four base pieces](/intuitive-information/error-correction-hypercube-part-5/#the-same-steps-on-the-m-cube):

- **All parity (`Frozen`):** no fork — every path is forced to `0` and pays `|tally|` for every negative tally. These are the **checkpoints** that tax wrong branches and expose lies.
- **One data corner (`Repetition`):** each of the *L* paths forks into two children (all 0s and all 1s); sort the 2*L* children by running cost and keep the *L* cheapest.
- **First order (`RM(1, d)`):** plug directly into [Part 5.1's `fwht`](/intuitive-information/error-correction-hypercube-part-5-1/#the-code)! For each path, one Walsh–Hadamard sweep computes the exact cost `(total ∓ H[a]) / 2` of all 2<sup>*d*+1</sup> codewords of the piece; keep the *L* cheapest path-and-codeword pairs overall.
- **All data (`Free`):** for *L* = 1, every corner takes its own sign; for *L* > 1, keep splitting down to single corners so shaky free bits can fork too.

This is **Dumer–Shabunov recursive list decoding** [[1]](#ref-1) (and, when split down to single leaves with min-sum costs, **Tal–Vardy / Balatsoukas-Stimming SCL** [[3]](#ref-3), [[4]](#ref-4)).

### What a plain list buys — and where it hits a wall

On the 7-cube `(128, 64)` at 3.5 dB, keeping a list without any tilting is already dramatic:

- Part 3's hard voter loses **56%** of blocks (`5.6e-1`).
- Single-path soft folding (`L = 1`) drops that 21× to **`2.7e-2`** (`1.9 µs`).
- Keeping `L = 8` paths drops it another 35× to **`7.6e-4`** (`12.5 µs`).
- Keeping `L = 32` paths drops it to **`1.4e-4`** (`33.2 µs`) — **4,000×** fewer errors than hard voting, tying 5G NR polar at `L = 32`.

Then move up to the 8-cube **`(256, 93)`** (`RM(3, 8)`) at 2.5 dB. Plain `L = 32` still loses **`9.5e-3`** of blocks (almost 1 in 100) and takes `91 µs` — more than 10× worse than tilting alone (`7.0e-4`). Work grows linearly with *L*, and **one fixed fold order still puts too many weak folds at the front** for a single list to survive every bad noise pattern.

## Lists plus tilts — and proving when to stop

Part 5 attacked left-to-right bias from the outside (tilting the cube); lists attack it from the inside (keeping close calls alive). Putting them together gives an ***M* × *L* automorphism-ensemble list decoder** [[5]](#ref-5): run up to *M* random affine tilts \(x \mapsto Ax \oplus b\), each with a **short** list (`L = 4` or `L = 8`), untilt each copy's winner, and keep the cheapest codeword overall.

*(Recall why Reed–Muller codes can do this and 5G polar codes can't: Reed–Muller codes survive the entire affine group \(\operatorname{GA}(m, 2)\) — \(2.1 \times 10^{16}\) maps on the 7-cube — because [every tilted subcube stays even](/intuitive-information/error-correction-hypercube-part-5/#a-tilt-keeps-the-code). Polar codes tune their frozen set to one fixed fold order, so only a small lower-triangular subgroup preserves them, and folding makes the exact same choices under those maps. Polar codes rely on an appended CRC instead of tilting.)*

### Two exact proofs that make `8 × 4` faster than plain `1 × 8`

Running 8 tilted copies with `L = 4` sounds like 4× the work of a single `L = 8` pass. Yet on `(128, 64)` at 3.5 dB, **`8 × 4` averages just `3.1 µs`** — **4× faster** than plain `1 × 8` (`12.5 µs`) and **10× faster** than plain `1 × 32` (`33.2 µs`), while beating both on error rate!

Why? Because clean blocks stop almost immediately, backed by **two exact proofs** that no codeword in the entire code can beat the current answer:

1. **The minimum-distance proof (Taipale & Pursley [[2]](#ref-2)).** Part 5 mentioned this test by name; here is how it works. Every other codeword differs from our candidate *w* in at least \(d = 2^{p+1}\) corners. Suppose *w* disagrees with the received signs on *k* corners, paying cost *C*. Even if a rival codeword fixed all *k* of those disagreements for free, it would still have to flip at least *d* − *k* corners where *w* *agreed* with the channel. Add up the *d* − *k* smallest agreeing `|tally|` values: if that sum exceeds *C*, **no rival codeword can possibly cost less than *w*!**
   *Example:* on `(8, 4)` (*d* = 4), if all zeros disagrees with two shaky corners costing `1.1`, any other codeword must flip at least `4 − 2 = 2` agreeing corners. If the two weakest agreeing corners are `+0.5` and `+0.8`, then `0.5 + 0.8 = 1.3 > 1.1` — **proved optimal.**
2. **The pruning bound (`pruned_min`) — a free bonus of keeping a list.** Because path costs only increase as the list walks down the tree, remember the smallest cost of any candidate ever **dropped** from the list (`pruned_min`). No codeword dropped outside the list can finish below `pruned_min`. Better still, every tilted copy decodes the **exact same code**, so a bound from *any* copy covers the whole code: as soon as our best codeword costs no more than the largest `pruned_min` seen so far, **no dropped candidate can beat it!**

Look at how well the two proofs complement each other on `(128, 64)` at 3.5 dB: the Taipale–Pursley distance test alone only certifies about **20%** of blocks (and **0%** at `n = 256`, where minimum distance grows slower than block length). Adding the list's `pruned_min` bound pushes ML certification to **97%** of blocks!

In `ecc-hypercube`, the ensemble pairs those two exact proofs with four fast shortcuts on easy blocks:

- **Zero-cost fast path:** if the rounded signs already pass Part 3's `superset_xor`, return immediately at cost `0`.
- **Progressive probing:** try a cheap `L = 1` pass on copy 0 first; only allocate a wider list if `L = 1` isn't certified.
- **Distance heuristic:** stop if the winner is within \(d/2 - 1\) flips of the rounded signs.
- **Scale-invariant margin / consensus (`L ≥ 4`):** stop if the list's runner-up costs more than `1.8×` the winner, or if 3 tilted copies land on the exact same codeword.

**What "proved ML" does — and does not — mean.** A certificate proves *"no codeword is closer to what arrived."* If severe noise pushes the received voltages closer to a *wrong* codeword than to the one sent, the decoder certifies that wrong codeword too. So the certificate tells the decoder **when to stop searching**, not whether the block is error-free.

## Scaling to bigger cubes: nested folding at *n* = 512 and 1024

Flat tilting works remarkably well up to the 8-cube (`n = 256`). Move up to the 9-cube **`(512, 256)`** (`RM(4, 9)`), and flat tilting starts to stumble: even after tilting, the left half *u* = inner ⊕ outer is itself a **256-corner cube** (`RM(3, 8)`) sitting behind a min-sum fold. A single flat list of `L = 8` loses track of *u* before the stronger right half *c* (`RM(4, 8)`) ever gets a chance.

To push one dimension further, `ecc-hypercube` switches at *n* ≥ 512 to a **nested Plotkin ensemble** ([`decode_vertices_nested_ensemble`](https://github.com/btue113/ECC-HyperCube/blob/main/src/cube_code.rs#L633-L769)):

![Two-panel architecture diagram comparing flat tilting (n ≤ 256) with nested Plotkin ensemble decoding (n ≥ 512). Left: flat tilting sends each tilted copy through one list decoder. Right: nested folding splits the 9-cube (512, 256) once along an axis or random affine tilt into the weaker 8-cube u = RM(3, 8) solved by an inner tilted ensemble (up to 16 × L), combines b ± a (+3 dB), and solves the stronger 8-cube c = RM(4, 8) with a smaller inner ensemble (up to 4 × 4), rebuilding (c ⊕ u, c).](figures/nested_fold.svg)

After copy 0 runs flat SCL (preserving its `pruned_min` bound), each outer copy picks a fresh top split — first cycling through all *m* coordinate axes, then random affine tilts — and runs **two inner tilted ensembles**:

1. **Fold the top axis** via `min_sum` to get 256 tallies for *u* ∈ `RM(3, 8)`, and decode *u* with an inner ensemble (up to `16 × L`).
2. **Combine `b ± a`** (+3 dB of signal!) to get 256 tallies for *c* ∈ `RM(4, 8)`, and decode *c* with a smaller inner ensemble (up to `4 × 4`).
3. **Rebuild `(c ⊕ u, c)`**, score it against the original 512 tallies, and check the early-stop conditions.

That extra level of nesting keeps Reed–Muller ahead of 5G polar on error rate at *n* = 512 — at the price of multiplying the inner work by the outer copies. Push one more step to *n* = 1024 (`(1024, 386)`), and even nested folding runs into both slow runtime and falling accuracy.

## Measured speeds and error rates

All measurements below come from `ecc-hypercube` (`examples/wer.rs`) and [AFF3CT](https://aff3ct.github.io/) v3.0.2 on an Apple M3 Pro, over BPSK on Gaussian noise, with random codewords and **equal user payload *k*** (the 5G polar baselines add an 11-bit CRC on top of *k* and are timed on pure `decode_siho` only). Full methodology and interactive charts live on the crate's [results page](https://github.com/btue113/ECC-HyperCube/blob/main/docs/RESULTS.md).

### Step by step on the 7-cube `(128, 64)`

Watch each layer earn its keep on `RM(3, 7)` (`k = 64`):

![Two panels for (128, 64). Left: word error rate vs Eb/N0 showing Part 3's hard voter at top, then soft folding (1×1), 5G Polar SCL8 + CRC-11, plain list (1×8 and 1×32), tilted + list (8×4), and the dashed theoretical limit. Right: at 3.5 dB, 1-thread decode time vs error rate showing 8×4 (3.1 µs, 1.1e-4) and 32×8 (4.0 µs, 1.0e-4) dominating plain lists (1×32 at 33.2 µs) and beating 5G SCL8 (9.2 µs, 1.6e-3) in both speed and accuracy, while 5G ASCL128 sits further left at 0.94 µs.](figures/rm_ladder.svg)

| Decoder on `(128, 64)` | WER at 2.5 dB | WER at 3.0 dB | WER at 3.5 dB | 1-thread time at 3.5 dB |
| --- | :---: | :---: | :---: | :---: |
| Part 3 hard voter | `8.6e-1` | `7.3e-1` | `5.6e-1` | 6.3 µs |
| Soft folding (`1 × 1`) | `1.7e-1` | `7.6e-2` | `2.7e-2` | 1.9 µs |
| Plain list (`1 × 8`) | `2.0e-2` | `4.9e-3` | `7.6e-4` | 12.5 µs |
| Plain list (`1 × 32`) | `5.8e-3` | `1.1e-3` | `1.4e-4` | 33.2 µs |
| Tilts only (`32 × 1`) | `4.1e-3` | `6.9e-4` | `9.8e-5` | 4.4 µs |
| **Tilted + list (`8 × 4`)** | **`3.7e-3`** | **`8.9e-4`** | **`1.1e-4`** | **3.1 µs** |
| **Tilted + list (`32 × 8`)** | **`3.6e-3`** | **`7.2e-4`** | **`1.0e-4`** | **4.0 µs** |
| 5G Polar `SCL8` + CRC-11 | `3.7e-2` | `8.3e-3` | `1.6e-3` | 9.2 µs |
| 5G Polar `ASCL128` + CRC-11 | `4.6e-3` | `9.3e-4` | `1.5e-4` | **0.94 µs** |

Look at `8 × 4` at 3.5 dB: **5,000× fewer errors** than Part 3's hard voter (~3.4 dB of gain), **10× faster** than plain `L = 32` at lower error rate, and **15× fewer errors** than 5G `SCL8` at **3× the speed**.

### Why bigger cubes need *both* lists and tilts

On the 7-cube above, Part 5's tilts alone (`32 × 1`) already reach `9.8e-5`. Move up to the 8-cube **`(256, 93)`** (`RM(3, 8)`) at 2.5 dB, and neither trick alone is enough:

| Decoder on `(256, 93)` at 2.5 dB | Word error rate | 8-thread time / word |
| --- | :---: | :---: |
| Soft folding (`1 × 1`) | `2.4e-1` | 7 µs |
| Plain list (`1 × 32`, no tilts) | `9.5e-3` | 91 µs |
| Tilts only (`32 × 1`, no list) | `7.0e-4` | 96 µs |
| Tilted + short list (`8 × 4`) | `8.3e-4` | 42 µs |
| **Tilted + list (`32 × 8`)** | **`1.0e-4`** | **71 µs** |

Tilts alone beat a big list by 13× (`7.0e-4` vs `9.5e-3`), and combining lists with tilts (`32 × 8`) cuts errors **another 7×** — while running **faster** than `32 × 1`, because the list's `pruned_min` bound and `1.8×` runner-up margin stop easy blocks much sooner.

### Against 5G polar codes from `n = 128` to `n = 1024`

![Top row: word error rate vs Eb/N0 for the RM ensemble (8×4 and 32×8) against 5G polar SCL8 and ASCL128 with CRC-11, and the dashed finite-length limit, at (128, 64) and (256, 163). Bottom row: single-thread decode time per word at the same points.](figures/rm_overview.svg)

Across the whole block-length range, measured by the Eb/N0 needed to reach **WER 10<sup>−4</sup>** (and single-thread decode time near that point):

| Code | Limit | RM `32 × 8` | 5G `SCL8` + CRC-11 | 5G `ASCL128` + CRC-11 | 1-thread time (RM `8×4` / `32×8` vs `SCL8` / `ASCL128`) |
| --- | :---: | :---: | :---: | :---: | :---: |
| `(128, 64)` `RM(3, 7)` | 2.92 dB | **3.49 dB** (`8×4`: 3.50) | 4.09 dB | 3.61 dB | **3.1** / 4.0 µs vs 9.2 / **0.94** µs |
| `(256, 93)` `RM(3, 8)` | 2.04 dB | **2.49 dB** | 3.10 dB | 2.77 dB | — |
| `(256, 163)` `RM(4, 8)` | 2.73 dB | **3.32 dB** | 3.81 dB | 3.61 dB | 14.8 / 24.7 µs vs 16.6 / **1.28** µs |
| `(512, 256)` `RM(4, 9)` | 1.73 dB | **2.48 dB** | 2.79 dB | 2.62 dB | 327 / 437 µs vs 29.6 / **2.64** µs |
| `(1024, 386)` `RM(4, 10)` | 0.96 dB | 2.71 dB | 2.12 dB | **≈1.9 dB** | ~2,500 µs (8T) vs 63 / **4.7** µs |

*Limit = finite-length normal approximation for BPSK/AWGN [[6]](#ref-6). `(256, 93)` and `(1024, 386)` were timed on 8 threads in [docs/RESULTS.md](https://github.com/btue113/ECC-HyperCube/blob/main/docs/RESULTS.md): at `(256, 93)` `32 × 8` takes 75 µs vs 19.4 µs for `SCL8`.*

- **Where RM wins:** lower error rate than both `SCL8` (by **0.31–0.61 dB**) and `ASCL128` (by **0.12–0.29 dB**) from *n* = 128 through 512, sitting 0.45–0.75 dB from the theoretical limit. At `(128, 64)` `8 × 4` is 3× faster than software `SCL8`; at `(256, 163)` it matches `SCL8`'s speed.
- **Where 5G polar wins:** adaptive `ASCL128` is far faster on average (`0.9–2.6 µs`), because polar codes are tuned for greedy `L = 1` decoding: on most blocks a single `L = 1` pass passes the 11-bit CRC and exits immediately. From *n* = 512 up, nested RM slows to hundreds of microseconds, and at *n* = 1024 its search falls behind polar on error rate too.

### Hard flips as ±1 tallies

Feeding hard bits as ±1 into the exact same folding decoder also upgrades [Part 3](/intuitive-information/error-correction-hypercube-part-3/). Every level halves the block, so one decode takes *O*(*n* log *n*) instead of Part 3's *O*(*k* · *n*):

| (*m*, *p*) | (*n*, *k*) | Part 3 voting | Folding (`1 × 1`) | Speedup |
| --- | --- | :---: | :---: | :---: |
| (7, 3) | (128, 64) | 2.60 µs | **0.88 µs** | 3× |
| (10, 4) | (1024, 638) | 57.2 µs | **6.59 µs** | 9× |
| (15, 7) | (32768, 16384) | 24,707 µs | **239 µs** | **103×** |

*Measured on one CPU core with \(2^p - 1\) random flips; both decoders fix 100% of blocks.*

Past the guarantee (*t* = 7 flips on `(128, 64)`), hard folding and `8 × 4` also recover far more random error patterns than voting (2,000 trials per row): at 10 flips, voting fixes **2.9%**, folding **71.8%**, and `8 × 4` **98.0%**; at 12 flips, voting **0.9%**, folding **32.4%**, and `8 × 4` **87.4%**; at 14 flips, voting **0%**, folding **8.4%**, and `8 × 4` **52.2%**.

## Two walls: why folding one big cube stops at *n* = 512

### Wall 1: at *n* = 128, the decoder has hit the code's ceiling

At `(128, 64)` and 3.5 dB, `32 × 8` reaches WER `1.0e-4` — still 0.57 dB from the theoretical limit. Would a bigger list or more tilts close that gap?

No. In a 7.1-million-word test, `32 × 8` failed on 682 blocks — and in **665 of them (97.5%)**, the wrong codeword it returned was **strictly closer** to the received voltages than the codeword that was sent. No decoder on earth can fix those: a perfect maximum-likelihood decoder picks the closest codeword, and it cannot make the sent one closer.

The geometry explains why. Every tilted 4-dimensional subcube of the 7-cube is a codeword of weight 16, by the exact same tilt invariance that powers our ensemble. Only 280 of them are straight subcubes from Part 2; counting every tilt gives **94,488** codewords sitting at distance 16 from all zeros. That crowd of close neighbours is `RM(3, 7)`'s ceiling. *(A better decoder can't help; only a different code can.)*

### Wall 2: at *n* ≥ 512, search explodes — and folding never knows when it failed

Push past *n* = 256 and three structural limits appear:

1. **Speed and tail latency.** Single-thread decode time jumps from `3 µs` (`n = 128`) to `25 µs` (`n = 256`) to `437 µs` (`n = 512`) and `~2.5 ms` (`n = 1024`), where error rate falls behind polar too. An uncertified block runs every copy, creating a worst-case tail of tens to hundreds of milliseconds.
2. **Zero built-in error detection.** Because folding forces every parity corner (`Frozen`) to `0` by construction, **every output of the decoder is a valid codeword — even when you feed it pure static.** Unlike [Part 4](/intuitive-information/error-correction-hypercube-part-4/#more-flips-than-the-guarantee)'s line code (which stops and flags a failure whenever lines stay odd), a folded RM decoder returns wrong words silently. *(Notice the contrast with 5G polar codes: RM's hypercube parity shells replace polar's CRC for **minimum distance**, which is why pure RM beats Polar + CRC-11 through n = 512, but they cannot replace polar's CRC for **error detection**. Bolting an 11-bit CRC inside the RM ensemble even backfires at n ≥ 512: testing dozens of independent wrong candidates across copies gives a wrong candidate roughly a `2e-4–6e-4` chance of passing CRC-11 by accident.)*
3. **Hard bits out, not tallies out.** Folding takes tallies in and hands back hard bits. To build a longer, stronger code out of many small cubes that check each other, each small cube has to return **tallies**, so its neighbours know how sure it is.

## The code

Building on Part 5's `min_sum` and [Part 5.1's `fwht`](/intuitive-information/error-correction-hypercube-part-5-1/#the-code), here is the complete soft list and automorphism-ensemble decoder in Rust, with all four base pieces, random affine tilts (`Ax ^ b`), and both ML proofs (`is_ml_certified` and `pruned_bound`). Every line below compiles and passes tests in `source/post.rs`:

```rust
/// Recursive soft list decoder on the `dim`-cube with `p` parity layers
/// (plus corner 0...0 as layer 0).
/// Tracks `pruned_min`, the cheapest cost among all candidates ever dropped.
/// Returns up to `list_size` cheapest `(total_cost, parent_index, codeword)` tuples.
fn fold_list(
    paths: &[(f32, Vec<f32>)],
    dim: u32,
    p: i32,
    list_size: usize,
    pruned_min: &mut f32,
) -> Vec<(f32, usize, Vec<bool>)> {
    let len = 1usize << dim;

    // 1. All parity: every bit is 0; pay for each negative tally.
    if p >= dim as i32 {
        return paths
            .iter()
            .enumerate()
            .map(|(i, (cost, t))| {
                let pen: f32 = t.iter().map(|&x| (-x).max(0.0)).sum();
                (cost + pen, i, vec![false; len])
            })
            .collect();
    }

    // 2. Repetition (one data corner, including a single free corner at dim = 0):
    //    try all 0s and all 1s; keep the cheapest L.
    if dim == 0 || p == dim as i32 - 1 {
        let mut cands = Vec::with_capacity(2 * paths.len());
        for (i, (cost, t)) in paths.iter().enumerate() {
            let c0: f32 = t.iter().map(|&x| (-x).max(0.0)).sum();
            let c1: f32 = t.iter().map(|&x| x.max(0.0)).sum();
            cands.push((cost + c0, i, false));
            cands.push((cost + c1, i, true));
        }
        cands.sort_by(|a, b| a.0.total_cmp(&b.0));
        if cands.len() > list_size {
            *pruned_min = pruned_min.min(cands[list_size].0);
            cands.truncate(list_size);
        }
        return cands
            .into_iter()
            .map(|(cost, i, bit)| (cost, i, vec![bit; len]))
            .collect();
    }

    // 3. First order (RM(1, dim)): score all 2^(dim+1) codewords at once via Part 5.1's fwht.
    if p == dim as i32 - 2 && dim >= 2 {
        let mut cands = Vec::with_capacity(paths.len() * 2 * len);
        for (i, (cost, t)) in paths.iter().enumerate() {
            let total: f32 = t.iter().map(|x| x.abs()).sum();
            let mut h = t.clone();
            fwht(&mut h);
            for (a, &ha) in h.iter().enumerate() {
                cands.push((cost + (0.5 * (total - ha)).max(0.0), i, a, false));
                cands.push((cost + (0.5 * (total + ha)).max(0.0), i, a, true));
            }
        }
        cands.sort_by(|a, b| a.0.total_cmp(&b.0));
        if cands.len() > list_size {
            *pruned_min = pruned_min.min(cands[list_size].0);
            cands.truncate(list_size);
        }
        return cands
            .into_iter()
            .map(|(cost, i, a, b)| {
                let word = (0..len)
                    .map(|x| ((a & x).count_ones() & 1 != 0) ^ b)
                    .collect();
                (cost, i, word)
            })
            .collect();
    }

    // 4. All data (greedy L = 1 fast path): each corner takes its own sign.
    if p < 0 && list_size == 1 {
        let (cost, t) = &paths[0];
        let weakest = t.iter().map(|x| x.abs()).fold(f32::INFINITY, f32::min);
        *pruned_min = pruned_min.min(cost + weakest);
        return vec![(*cost, 0, t.iter().map(|&x| x < 0.0).collect())];
    }

    // 5. Split in half: inner `0...` and outer `1...`.
    let half = len / 2;
    let u_in: Vec<(f32, Vec<f32>)> = paths
        .iter()
        .map(|(cost, t)| {
            let f = (0..half).map(|x| min_sum(t[x], t[half + x])).collect();
            (*cost, f)
        })
        .collect();
    let u_out = fold_list(&u_in, dim - 1, p, list_size, pruned_min);

    let c_in: Vec<(f32, Vec<f32>)> = u_out
        .iter()
        .map(|(cost, parent, u)| {
            let t = &paths[*parent].1;
            let g = (0..half)
                .map(|x| if u[x] { t[half + x] - t[x] } else { t[half + x] + t[x] })
                .collect();
            (*cost, g)
        })
        .collect();
    let c_out = fold_list(&c_in, dim - 1, p - 1, list_size, pruned_min);

    // Rebuild (c XOR u, c) for each surviving path.
    c_out
        .into_iter()
        .map(|(cost, u_idx, c)| {
            let (_, parent, u) = &u_out[u_idx];
            let mut word = Vec::with_capacity(len);
            word.extend(c.iter().zip(u).map(|(&cb, &ub)| cb ^ ub));
            word.extend_from_slice(&c);
            (cost, *parent, word)
        })
        .collect()
}
```

Now wrap `fold_list` with affine tilts and both ML proofs:

```rust
/// Taipale-Pursley proof: returns true when no codeword can cost less than `word`.
fn is_ml_certified(word: &[bool], tallies: &[f32], min_distance: usize) -> bool {
    let mut cost = 0.0f32;
    let mut disagrees = 0usize;
    let mut agreeing = Vec::with_capacity(tallies.len());
    for (&bit, &t) in word.iter().zip(tallies) {
        if bit != (t < 0.0) {
            cost += t.abs();
            disagrees += 1;
        } else {
            agreeing.push(t.abs());
        }
    }
    if disagrees >= min_distance {
        return false;
    }
    agreeing.sort_by(f32::total_cmp);
    cost < agreeing[..min_distance - disagrees].iter().sum::<f32>()
}

/// Random invertible m x m bit matrix + shift, as a corner permutation `perm[x] = Ax ^ b`.
fn random_affine_tilt(m: u32, seed: &mut u64) -> Vec<usize> {
    let n = 1usize << m;
    let mut next = || {
        *seed = seed.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = *seed;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        (z ^ (z >> 31)) as usize & (n - 1)
    };
    let cols = loop {
        let cols: Vec<usize> = (0..m).map(|_| next()).collect();
        let mut basis = [0usize; 32];
        let ok = cols.iter().all(|&col| {
            let mut c = col;
            while c != 0 {
                let bit = c.trailing_zeros() as usize;
                if basis[bit] == 0 {
                    basis[bit] = c;
                    return true;
                }
                c ^= basis[bit];
            }
            false
        });
        if ok {
            break cols;
        }
    };
    let mut perm = vec![0usize; n];
    perm[0] = next(); // shift b
    for x in 1..n {
        perm[x] = perm[x & (x - 1)] ^ cols[x.trailing_zeros() as usize];
    }
    perm
}

/// Automorphism-ensemble list decoder: decode up to `copies` tilted cubes and keep
/// the cheapest codeword, stopping early as soon as ML is proved.
fn decode_ensemble(tallies: &[f32], p: i32, list_size: usize, copies: usize) -> (Vec<bool>, bool) {
    let n = tallies.len();
    let m = n.trailing_zeros();
    let min_distance = 1usize << (p + 1);
    let mut seed = 0x9E37_79B9_7F4A_7C15u64;
    let mut best_cost = f32::INFINITY;
    let mut best_word = vec![false; n];
    let mut pruned_bound = 0.0f32;
    let mut distance_cert = false;

    for copy in 0..copies {
        let perm: Vec<usize> = if copy == 0 {
            (0..n).collect()
        } else {
            random_affine_tilt(m, &mut seed)
        };
        let tilted: Vec<f32> = perm.iter().map(|&idx| tallies[idx]).collect();
        let mut pruned_min = f32::INFINITY;
        let (cost, _, word) =
            fold_list(&[(0.0, tilted)], m, p, list_size, &mut pruned_min).remove(0);
        pruned_bound = pruned_bound.max(pruned_min);
        if cost < best_cost - 1e-5 {
            best_cost = cost;
            for (&bit, &idx) in word.iter().zip(&perm) {
                best_word[idx] = bit;
            }
            distance_cert = is_ml_certified(&best_word, tallies, min_distance);
        }
        if distance_cert || best_cost <= pruned_bound + 1e-5 {
            return (best_word, true);
        }
    }
    (best_word, false)
}
```

**How the crate makes this fast (`#![forbid(unsafe_code)]`).** In [`src/list_decoder.rs`](https://github.com/btue113/ECC-HyperCube/blob/main/src/list_decoder.rs) and [`src/cube_code.rs`](https://github.com/btue113/ECC-HyperCube/blob/main/src/cube_code.rs), `ReedMuller::decode_soft_ensemble_checked` replaces the heap-allocated `Vec`s above with a flat workspace (`RmScratch`) where every corner stores all *L* paths side by side as `[f32; L]`. Every `min_sum`, `b ± a`, and `fwht` loop runs across all *L* lanes in lockstep, so LLVM auto-vectorizes across paths on ARM NEON and x86 AVX with zero `unsafe` code. *(One sign detail: the crate's public API uses `+` for 1 and `−` for 0, and negates the tallies on entry into the folding tree.)*

## Why it works

### Min-sum costs equal exact disagreement cost

Define the disagreement cost of a single bit *x* ∈ {0, 1} against a tally *t* (`+` leans 0, `−` leans 1) as

$$
\phi(t, x) = \begin{cases} |t| & \text{if } x \text{ disagrees with the sign of } t, \\ 0 & \text{otherwise.} \end{cases}
$$

**Claim:** for any two real tallies *a*, *b* and any two bits *u*, *c*,

$$
\phi\bigl(f(a, b),\, u\bigr) + \phi\bigl(g(a, b, u),\, c\bigr) = \phi(a,\, c \oplus u) + \phi(b,\, c).
$$

**Proof:** By symmetry of signs, assume *u* = 0 and *c* = 0 (flipping *a* flips *u*, flipping both *a* and *b* flips *c*, preserving both sides). Then \(g = b + a\) and the right-hand side is \(\phi(a, 0) + \phi(b, 0)\). Check the four sign cases:

- **\(a \ge 0,\; b \ge 0\):** \(f \ge 0,\; b + a \ge 0\). Both sides are \(0\).
- **\(a < 0,\; b < 0\):** \(f \ge 0,\; b + a = -(|a| + |b|) < 0\). Left = \(0 + |a| + |b|\); right = \(|a| + |b|\).
- **\(a < 0,\; b \ge 0,\; |a| \le |b|\):** \(f = -|a| < 0,\; b + a \ge 0\). Left = \(|a| + 0\); right = \(|a| + 0\).
- **\(a < 0,\; b \ge 0,\; |a| > |b|\):** \(f = -|b| < 0,\; b + a = -(|a| - |b|) < 0\). Left = \(|b| + (|a| - |b|) = |a|\); right = \(|a| + 0\).

Applying this identity at every split down the tree (and recalling from [Part 5.1](/intuitive-information/error-correction-hypercube-part-5-1/#why-total--score--2-is-the-cost) that `fwht` computes the exact disagreement cost \(( \sum |t| - (-1)^b H[a] ) / 2\) on first-order subcubes) proves by induction that a finished path's accumulated cost **equals** its codeword's exact disagreement cost against the received tallies. Because \(\phi \ge 0\), costs never decrease along a branch, so any path dropped at cost *P* can never yield a codeword costing less than *P* — which makes `pruned_bound` a rigorous ML certificate.

*(For why the code splits into \((c \oplus u, c)\), why affine tilts preserve the code, and why multiplying every tally by a positive constant leaves every choice unchanged, see [Part 5](/intuitive-information/error-correction-hypercube-part-5/#why-it-works).)*

### Why the Taipale–Pursley test proves optimality

Let *w* be a candidate codeword that disagrees with the received signs on a set *D* of *k* corners, at total cost \(C = \sum_{x \in D} |t_x|\), and let *w'* be any other codeword. Because the code has minimum distance *d*, *w'* differs from *w* on at least *d* corners. At most *k* of those can lie inside *D*; the remaining at least *d* − *k* corners lie outside *D*, where *w* *agreed* with the received signs — so *w'* **disagrees** with the received signs on every one of them. Therefore the cost of *w'* is at least the sum of the *d* − *k* smallest agreeing `|t_x|`. Whenever that sum exceeds *C*, no other codeword can cost as little as *w*.

### What was checked by computer

The verification script (`source/post.rs`) checks all claims in this post directly:

- the `(8, 4)` close-call example fools `L = 1` (`1111 0000`, cost `1.4`) and is rescued by `L = 2` (`0000 0000`, cost `1.1`);
- across 300 random noisy blocks of `RM(2, 4)`, `RM(2, 5)`, and `RM(3, 7)`, every output of `fold_list` is a valid codeword whose accumulated cost equals its exact disagreement cost;
- every ML-certified output of `decode_ensemble` on `RM(2, 4)` was checked by brute force against all 2,048 codewords with zero false certifications;
- on 2,000 random noisy `(128, 64)` blocks at 3.5 dB, the printable `decode_ensemble(..., 3, 4, 8)` certified 97.9% of blocks and made zero word errors.

## What's next: many small cubes

Folding one big cube takes Part 2's Reed–Muller code all the way to its own ceiling at *n* = 128 and beats 5G polar codes through *n* = 512 — then runs into slow search, zero error detection, and hard-bits-only output.

Part 7 flips the architecture around. Instead of folding one giant 10-cube, break a 512-, 1,024-, or 2,048-bit block into **many small cubes from Part 1** — `(16, 11)` Hamming tesseracts and `(32, 26)` 5-cubes — wired together so every bit belongs to multiple small checks. Each small cube is decoded **exactly** by [Part 5.1](/intuitive-information/error-correction-hypercube-part-5-1/)'s Walsh–Hadamard transform, upgraded to return **soft tallies** instead of hard bits, and the small cubes pass what they learn back and forth until every check agrees. That is **Hypercube GLDPC**: `5–14 µs` at *n* = 512–1024, predictable worst-case time, and **built-in error detection** with no CRC bits.

## References

1. <span id="ref-1"></span>I. Dumer and K. Shabunov, ["Soft-decision decoding of Reed–Muller codes: recursive lists,"](https://doi.org/10.1109/TIT.2005.864443) *IEEE Transactions on Information Theory*, vol. 52, no. 3, pp. 1260–1266, 2006.
2. <span id="ref-2"></span>D. J. Taipale and M. B. Pursley, ["An improvement to generalized-minimum-distance decoding,"](https://doi.org/10.1109/18.61117) *IEEE Transactions on Information Theory*, vol. 37, no. 1, pp. 167–172, 1991.
3. <span id="ref-3"></span>I. Tal and A. Vardy, ["List decoding of polar codes,"](https://doi.org/10.1109/TIT.2015.2410251) *IEEE Transactions on Information Theory*, vol. 61, no. 5, pp. 2213–2226, 2015.
4. <span id="ref-4"></span>A. Balatsoukas-Stimming, M. B. Parizi and A. Burg, ["LLR-based successive cancellation list decoding of polar codes,"](https://doi.org/10.1109/TSP.2015.2439211) *IEEE Transactions on Signal Processing*, vol. 63, no. 19, pp. 5165–5179, 2015.
5. <span id="ref-5"></span>M. Geiselhart, A. Elkelesh, M. Ebada, S. Cammerer and S. ten Brink, ["Automorphism ensemble decoding of Reed–Muller codes,"](https://doi.org/10.1109/TCOMM.2021.3098798) *IEEE Transactions on Communications*, vol. 69, no. 10, pp. 6424–6438, 2021.
6. <span id="ref-6"></span>Y. Polyanskiy, H. V. Poor and S. Verdú, ["Channel coding rate in the finite blocklength regime,"](https://doi.org/10.1109/TIT.2010.2043769) *IEEE Transactions on Information Theory*, vol. 56, no. 5, pp. 2307–2359, 2010.
