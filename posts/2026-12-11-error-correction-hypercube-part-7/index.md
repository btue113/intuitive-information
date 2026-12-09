---
title: "Error correction on the hypercube (part 7): Small cubes that talk"
date: 2026-12-11
draft: true
slug: error-correction-hypercube-part-7
part: 7
description: "Folding one big cube stops scaling at n = 512. So build a long code from many small cubes instead: every bit sits in two of them, each cube is decoded exactly, and the cubes pass tallies back and forth until every check agrees. If they never agree, the decoder says so."
series: "Error correction on the hypercube"
tags: [error-correcting-codes, ldpc, gldpc, hypercube, soft-decoding, belief-propagation]
---

## The problem: one big cube stops scaling

[Part 6](/intuitive-information/error-correction-hypercube-part-6/) took the folding decoder as far as it goes. Up to *n* = 512 it beats 5G polar codes on error rate. Past that it runs into two walls:

- **Search grows too fast.** At *n* = 1024 one block takes milliseconds, and it still falls behind polar codes on error rate.
- **It never knows when it failed.** Folding always returns a codeword, right or wrong, so a wrong answer looks exactly like a right one.

Codes that come close to the limit are long, and a long code can't be decoded exactly: there are far too many codewords to weigh. This post goes the other way. It builds a long code out of many **small** cubes, each small enough to decode exactly, and lets the cubes agree by passing tallies back and forth. Codes built like this are called **generalized LDPC** (GLDPC) codes [[1]](#ref-1), [[2]](#ref-2), and the passing is called **belief propagation** [[5]](#ref-5).

## Tallies out, not just in

Every decoder so far took tallies in and gave bits out. To pass tallies between cubes, each cube must also give **tallies out**: for every bit, how sure the cube is about it, given everything else it sees.

One rule makes this work. When a cube reports on a bit, it uses only what the **other** bits said. A bit's own tally never comes back to it dressed up as new evidence. The report is called the cube's **hint** about that bit (the textbook word is *extrinsic*).

Start small, as Part 5 did.

### Two copies of one bit

Take the smallest code: one bit sent twice. What does the second copy say about the first? Exactly its own tally. If the second copy reads +1.5, the hint for the first is +1.5. Tallies of the same bit add up.

### An even square

Take a square whose four corners must hold an even number of 1s. What do three corners say about the fourth? The fourth must equal the XOR of the other three, and Part 5 already has a rule for "how sure is an XOR": *f*, the product of the signs and the smallest size.

```
corners:         +2.0   +2.0   −0.5   ?
hint for "?":  f(+2.0, +2.0, −0.5) = −0.5     (lean 1, a little)
```

One of the three leans 1, so the XOR leans 1, but only as much as the shakiest corner. **Part 5's fold was already a hint-out decoder for one parity check.**

### A whole tesseract

The real cubes are tesseracts with [Part 2](/intuitive-information/error-correction-hypercube-part-2/)'s code for *p* = 1, with corner `0000` kept: the whole cube and its four halves `1***`, `*1**`, `**1*`, `***1` must each hold an even number of 1s. That is 16 corners, 5 checks and 11 data bits, the code (16, 11), better known as the extended Hamming code. A corner's hint now depends on all 15 others through 5 overlapping checks, and *f* is only an approximation. The exact hint weighs every codeword of the tesseract that fits the other 15 corners, all 2,048 of them.

Hartmann and Rudolph found a shortcut in 1976 [[3]](#ref-3). Write each tally as a number *t* between −1 and 1, *t* = tanh(*L*/2): +1 is a sure 0, −1 a sure 1, 0 a coin toss. Then the exact hint for corner *x* is

$$t_x^{\text{hint}} = \frac{\displaystyle\sum_{w \,:\, w_x = 1} \; \prod_{j \ne x,\; w_j = 1} t_j}{\displaystyle\sum_{w \,:\, w_x = 0} \; \prod_{j \ne x,\; w_j = 1} t_j},$$

where *w* runs over the words of the **dual** code: the words whose 1s every codeword overlaps an even number of times. They are the checks and all their XORs. The two small codes above fall out at once:

- **Two copies:** the dual of "same bit twice" is {00, 11}. The top sum is *t*<sub>2</sub>, the bottom is 1: the hint is the other copy's tally.
- **An even square:** the dual is {0000, 1111}. The top is *t*<sub>1</sub>*t*<sub>2</sub>*t*<sub>3</sub>, the bottom is 1: the exact version of *f*, called the tanh rule.

For the tesseract, the dual has only 32 words: it is the first-order code of [Part 5.1](/intuitive-information/error-correction-hypercube-part-5-1/), the one Mariner decoded. Both sums, for all 16 corners at once, come out of one butterfly of products and one Walsh–Hadamard transform: Part 5.1's step, now giving tallies out instead of a single best codeword. The 5-cube works the same way, with 64 dual words.

## Two groups that check each other

A single cube is a short code. A long code needs every bit to be checked by more than one cube. Here is the idea on a grid small enough to work by hand.

### The toy code: a grid

Put 16 bits in a 4 × 4 grid. Every **row** is an even square, and so is every **column**. Each bit sits in one row and one column. Send all zeros, so every tally should be positive. Thirteen cells arrive sure, at +2.0. Three arrive wrong but shaky, at −0.5, in an L:

![A 4 by 4 grid of tallies: +2.0 everywhere except the cells (0,0), (0,1) and (1,0), which read −0.5 and are ringed red](figures/grid_received.svg)

Neither group can fix this alone:

- **Rows alone:** row 0 holds two errors, so it is still even. It can't see them. Worse, each of its two wrong cells hears the other one leaning 1, and leans further the wrong way.
- **Columns alone:** column 0 holds two errors, and is just as blind.

### Rows speak

Each row sends every cell a hint: *f* of the row's other three cells.

```
row 0:  cells −0.5  −0.5  +2.0  +2.0
        hints −0.5  −0.5  +0.5  +0.5       e.g. (0,0) gets f(−0.5, +2.0, +2.0) = −0.5
row 1:  cells −0.5  +2.0  +2.0  +2.0
        hints +2.0  −0.5  −0.5  −0.5       (1,0) gets f(+2.0, +2.0, +2.0) = +2.0
```

Each cell's total is its own tally plus its hint. Cell (1,0) becomes −0.5 + 2.0 = +1.5: fixed, because its row's other three cells were sure. Row 0's two errors get worse, −1.0 each.

![The grid after the rows' hints: row 0 reads −1.0, −1.0, +2.5, +2.5, row 1 reads +1.5 everywhere, rows 2 and 3 read +4.0. The two remaining errors (0,0) and (0,1) are ringed red](figures/grid_rows.svg)

### Columns speak

Now each column hears every cell's tally **plus the row's hint**, and sends back *f* of its other three cells:

```
column 0 hears:  (0,0) −1.0   (1,0) +1.5   (2,0) +4.0   (3,0) +4.0
hint for (0,0):  f(+1.5, +4.0, +4.0) = +1.5
```

The column's hint for (0,0) never includes (0,0)'s own −1.0; it is built only from the other three. Cell (0,0)'s total is its tally, its row hint and its column hint: −0.5 − 0.5 + 1.5 = +0.5. Fixed. Column 1 does the same for (0,1).

![The grid after the columns' hints: every total is positive, +0.5 in the four top-left cells, +3.0, +4.0 or +5.5 elsewhere](figures/grid_cols.svg)

Every cell is positive, so every row and every column is even. **The decoder stops.**

The rows fixed the error only they could see, (1,0). That made column 0 clean enough to fix (0,0), which only it could see. Neither group alone gets there; taking turns, they do it in one round each.

### What it can't fix: the rectangle

Flip the four corners of a rectangle instead. Every row and every column still holds an even number of 1s, so this is a **codeword**: the grid code has codewords of weight 4, rows × columns = 2 × 2.

![The grid with four flips at (0,0), (0,1), (1,0) and (1,1): every row and column is still even](figures/grid_trap.svg)

If the noise pushes the received word close to one of these, the cubes agree on it, and they are wrong. Keep this pattern in mind; the real code is wired to avoid it.

## The real code: Hypercube GLDPC

`ecc-hypercube`'s `HypercubeGldpc` is the grid idea at full size.

- **Group A** is a row of tesseracts. A 1,024-bit block has 64 of them, 16 bits each.
- **Group B** is a second set of cubes over the same bits: more tesseracts for rate 3/8, or 5-cubes for rate 1/2, 32 bits each with the same kind of checks (the whole cube and its five halves: (32, 26)). At 1,024 bits that is 32 5-cubes.
- **Every bit sits in exactly one cube of each group,** as every cell sat in one row and one column.

For (1024, 513): Group A has 64 × 5 = 320 checks and Group B 32 × 6 = 192, 512 in all. One of them is implied by the rest, so 511 bits are parity and 513 are data. Lentmaier and Zigangirov studied this family, Hamming codes as the small codes, in 1999 [[4]](#ref-4).

### Wiring: no rectangles

The wiring decides which corner of which B cube each bit becomes. Lined up like the grid, rows against columns, the code would inherit the rectangle: four A cubes and four B cubes sharing a 4 × 4 block would form low-weight codewords that the decoder walks into without noticing. An earlier version did exactly that: every one of its failures was a wrong codeword of weight 16, all undetected.

The wiring in `src/gldpc.rs` scrambles the corners with inversion in a finite field, *z* ↦ 1/*z* in GF(16) or GF(32). Two things follow:

- **Every B cube touches 16 or 32 different A cubes,** one bit each. No two cubes share more than one bit, so the shortest loop through the wiring, bit → cube → bit → cube → back, has 6 steps, not 4.
- **Inversion bends flat patterns.** The patterns that make rectangles are flat (affine) in the cube's coordinates, and 1/*z* is strongly non-flat, so a flat 4-corner pattern in one cube doesn't land as a flat pattern in the next.

<!-- TODO: figure of the wiring: 16 A tesseracts, one B cube, its 16 bits each going to a different A cube ((256, 97), drawn schematically). -->

### Decoding steps

1. **Fast exit.** If the rounded tallies already pass every check, return them.
2. **A speaks.** Every A cube hears each bit's channel tally plus B's last hint for it, and sends back exact hints (Hartmann–Rudolph, through the Walsh–Hadamard transform).
3. **Check.** Round each bit's total, channel + A hint + B hint. If every cube is a codeword, stop: **success**.
4. **B speaks,** the same way, hearing channel + A's hint. Check again.
5. **Repeat** steps 2–4 up to 50 rounds. If the checks never all pass, stop: **failure**.

Two details from the code:

- **Damping.** Each new hint is 3/4 of the fresh value plus 1/4 of the previous one, so the groups don't overreact to each other and swing back and forth.
- **Eight cubes at once.** The cubes of a group don't depend on each other, so the decoder runs eight of them side by side, one per SIMD lane (`[f32; 8]`). It stores every tally as *t* = tanh(*L*/2) and adds two of them with (*t*<sub>1</sub> + *t*<sub>2</sub>)/(1 + *t*<sub>1</sub>*t*<sub>2</sub>), so no `tanh` or `ln` runs inside the loop.

## It knows when it failed

Folding always ends on a codeword. Its mistakes are codewords too, so they pass every check, and a polar code needs extra CRC bits to catch its own.

This decoder ends on a codeword **only when it succeeds**. Its usual way to fail is not to agree: after 50 rounds some cube still has a broken check, and `converged` is `false`. To fail silently, the noise would have to carry the block all the way to another codeword, and the wiring keeps those far away.

| Test | Blocks | Undetected wrong answers |
| --- | --- | --- |
| Decoded at every size and noise level, all failures checked | about 30 million | 0 |
| Pure noise, (256, 97) | 2,000,000 | 0 accepted |
| Pure noise, (512, 193) and (512, 257) | 1,000,000 each | 0 accepted |
| Pure noise, (1024, 513) | 100,000 | 0 accepted |

<!-- TODO: the first three rows come from the crate's report_vs_aff3ct.md; the last from source (gldpc bench). Re-run the first rows from a script in source/ before publishing. -->

A list decoder with an 11-bit CRC accepts roughly 8 × 2<sup>−11</sup>, about 0.4%, of pure-noise blocks: each of its 8 candidates passes the CRC by chance once in 2,048. Pure noise is what a receiver sees when it listens for a message that wasn't sent, as in 5G's blind search for control messages.

## Results

Rate 1/2, Gaussian noise, one block at a time on one core of an Apple M3 Pro. Polar codes are 5G's construction in AFF3CT, with an 11-bit CRC on top of the same payload. "Limit" is the best any code of that size can roughly do [[6]](#ref-6).

**E<sub>b</sub>/N<sub>0</sub> needed for a word error rate of 10<sup>−4</sup>:**

| Code | Limit | GLDPC | Polar SCL8 | Polar ASCL128 |
| --- | --- | --- | --- | --- |
| (512, 257) | 1.74 dB | 2.95 dB | 2.80 dB | 2.65 dB |
| (1024, 513) | 1.32 dB | 2.46 dB | 2.43 dB | 2.30 dB |
| (2048, 1025) | 1.01 dB | 2.09 dB | — | 2.04 dB |

**Time per block:**

| Code | at | GLDPC | Polar SCL8 | Polar ASCL128 |
| --- | --- | --- | --- | --- |
| (512, 257) | 2.5 dB | 6.7 µs | 29.6 µs | 2.6 µs |
| (1024, 513) | 2.5 dB | 13.8 µs | 53.9 µs | 3.3 µs |
| (2048, 1025) | 2.0 dB | 42.9 µs | 103.4 µs | 7.7 µs |

<!-- TODO: from the crate's docs/wer/latency.csv and report_vs_aff3ct.md. Spot-checked in this draft's session: (1024, 513) at 2.5 dB, WER 6.0e-5 at 13.6 µs; (512, 257) 6.8 µs; (2048, 1025) at 2.0 dB, 42.3 µs. Move the runs into source/. -->

- **Against SCL8**, the list size 5G designs assume: about the same error rate (within 0.15 dB at 512, 0.03 dB at 1024), 2.4–4.4× faster, with no CRC bits.
- **Against ASCL128**, AFF3CT's best: 0.05–0.30 dB behind, and 2.6–5.6× slower on average. ASCL finishes most blocks in one cheap pass that its CRC confirms.
- **Worst case:** a block that never converges runs all 50 rounds, about 0.33 ms at *n* = 1024. ASCL128's worst case is a full 128-path list, roughly 1.1 ms (estimated from SCL32).
- **The gap closes with length,** from 0.30 dB behind ASCL128 at 512 to 0.05 dB at 2048, and GLDPC's error rate falls faster as the signal improves.

## Why it works

- **Hints are exact where it matters.** Inside each cube nothing is approximated: Hartmann–Rudolph gives the true probability of each bit, given what the cube hears. The only approximation is between cubes.
- **No echoes, for a while.** Belief propagation would be exact if no information ever came back to where it started. With no 4-step loops, a bit's own tally can't return to it within one round. Loops are unavoidable in a finite code; making them long delays the echo past the point where the decoder has usually finished. (Gallager's argument for LDPC codes [[1]](#ref-1); Tanner put general small codes in place of single checks [[2]](#ref-2).)
- **Stopping only on a codeword is detection.** "Every cube is a codeword" is the whole parity-check matrix, 511 bits of checks at (1024, 513), against a CRC's 11 or 24.
- **Few checks per bit is the price.** Each bit is in only two cubes. That keeps decoding fast and the wiring loop-free, but it is also why the code sits 1.1–1.2 dB from the limit, where Part 6's Reed–Muller lists got within 0.45–0.75 dB up to *n* = 512.

## What's next

- **A geometry with longer loops.** A Hermitian surface over GF(16) gives 1,024 points whose lines never form triangles, which would push the shortest loop from 6 steps to 8.
- **Other rates from the same cubes:** freeze or drop bits to hit any payload size.
- **The error floor.** The tests above stop at 10<sup>−5</sup>–10<sup>−6</sup>. At higher signal, rare low-weight codewords could start to show; that needs longer runs.

## References

1. <span id="ref-1"></span>R. G. Gallager, ["Low-density parity-check codes,"](https://doi.org/10.1109/TIT.1962.1057683) *IRE Transactions on Information Theory*, vol. 8, no. 1, pp. 21–28, 1962.
2. <span id="ref-2"></span>R. M. Tanner, ["A recursive approach to low complexity codes,"](https://doi.org/10.1109/TIT.1981.1056404) *IEEE Transactions on Information Theory*, vol. 27, no. 5, pp. 533–547, 1981.
3. <span id="ref-3"></span>C. R. P. Hartmann and L. D. Rudolph, ["An optimum symbol-by-symbol decoding rule for linear codes,"](https://doi.org/10.1109/TIT.1976.1055617) *IEEE Transactions on Information Theory*, vol. 22, no. 5, pp. 514–517, 1976.
4. <span id="ref-4"></span>M. Lentmaier and K. Sh. Zigangirov, ["On generalized low-density parity-check codes based on Hamming component codes,"](https://doi.org/10.1109/4234.781010) *IEEE Communications Letters*, vol. 3, no. 8, pp. 248–250, 1999.
5. <span id="ref-5"></span>F. R. Kschischang, B. J. Frey and H.-A. Loeliger, ["Factor graphs and the sum-product algorithm,"](https://doi.org/10.1109/18.910572) *IEEE Transactions on Information Theory*, vol. 47, no. 2, pp. 498–519, 2001.
6. <span id="ref-6"></span>Y. Polyanskiy, H. V. Poor and S. Verdú, ["Channel coding rate in the finite blocklength regime,"](https://doi.org/10.1109/TIT.2010.2043769) *IEEE Transactions on Information Theory*, vol. 56, no. 5, pp. 2307–2359, 2010.
