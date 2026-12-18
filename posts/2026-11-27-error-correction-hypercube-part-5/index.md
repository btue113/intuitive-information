---
title: "Error correction on the hypercube (part 5): Soft decoding by folding the cube"
date: 2026-12-09
draft: false
slug: error-correction-hypercube-part-5
part: 5
description: "Hard decoders count flips, and a shaky flip counts as much as a sure one. A receiver that knows how sure it is of each bit can weigh them instead. Folding the cube in half turns Part 2's code into two half-size codes, and decodes on those weights in n log n time. Folding decides the left side of the cube first, though, and the right side pays for its mistakes. Tilt the cube, fold again, and keep the closest answer."
series: "Error correction on the hypercube"
tags: [error-correcting-codes, reed-muller, hypercube, algorithms, soft-decoding]
---

## The problem: a shaky flip counts as much as a sure one

Every decoder so far, up to [Part 4](/intuitive-information/error-correction-hypercube-part-4/), takes in bits and counts. Those decoders are still everywhere:

- **Memory ECC** reads stored bits, not voltages.
- **Flash drives** read each cell against one threshold and get a bit. Finer readings take extra reads, so the drive decodes the bits first and reads again only when that fails.
- **Optical links** at 100–800 Gb/s run hard codes, alone or around a soft one: at those speeds, a few extra wires per bit cost real power.
- **2D codes.** A camera reads each cell of a printed code as black or white. [CubeTag](https://btue113.github.io/cubetag/), a QR-like code built on this series, protects its cells with a Euclidean-geometry code from the hypercube, close kin to Part 4's lines, and reads them by majority vote, in the browser.
- **Clean-up codes.** DVB-S2 wraps a hard BCH code around its soft LDPC code, to catch the rare errors the soft decoder leaves. The BCH decoder only sees bits.

Hard decoding is the fast first try and the clean-up afterwards. But a receiver that measures a voltage knows more than a bit. It knows how sure it is, and counting throws that away. With the right weights, a code needs about 2 dB less signal for the same error rate: about 37% less power. That is a textbook rule of thumb: on Gaussian noise at low signal levels, rounding every reading to a bit costs a factor of π/2 in power, 1.96 dB [[5]](#ref-5). [The results below](#results-folding-against-voting) measure it on this code.

This post decodes [Part 2's](/intuitive-information/error-correction-hypercube-part-2/) code on those weights. Part 2 polled parallel groups and counted; here the same groups fold the cube in half, and every count becomes a sum.

## Background

### Tallies

Send a 0 as +1 volt and a 1 as −1 volt. Noise adds a random amount, typically Gaussian with spread σ. From a reading *v*, the receiver can say how much likelier 0 is than 1:

$$\frac{P(0 \mid v)}{P(1 \mid v)} = \frac{e^{-(v-1)^2/2\sigma^2}}{e^{-(v+1)^2/2\sigma^2}} = e^{2v/\sigma^2}.$$

With σ = 0.8, a reading of +1.2 makes 0 about 40 times likelier; +0.1 only 1.4 times. Rounding both to 0 makes them equal votes, and that changes answers. Two readings of +0.1 and one of −1.2 vote 2 to 1 for 0, but the evidence says 1.

The fix is to add **tallies**, the log-odds 2*v*/σ<sup>2</sup>. The sign is the guess (+ for 0, − for 1) and the size is how sure. Log-odds of independent readings add: 0.31 + 0.31 − 3.75 < 0, so the three readings above say 1. The removed corner `0000` (removed since [Part 1](/intuitive-information/error-correction-hypercube-part-1/)) has no reading, so its tally is 0: no lean either way.

Tallies also score a whole codeword. Where a codeword's bit disagrees with a corner's sign, add up the size of that corner's tally; the sum is the codeword's **cost**. Each disagreement multiplies the odds against the codeword by e<sup>|tally|</sup>, so the cheapest codeword is the likeliest one. Counting flips is the special case where every tally is ±1.

### Two corners, two questions

Take two corners with tallies *a* and *b*. A decoder can ask two things about them.

**Same bit: which is it?** If the code says both corners hold the same bit, the two tallies are two readings of it, and they add:
$$a + b.$$
With *a* = +1.5 and *b* = −0.4, the sum is +1.1: the sure corner outvotes the shaky one, and the bit is 0.

**Two bits: same or opposite?** Now the question is the XOR of the two bits. Its sign is the product of the two signs. It is only as sure as the **less** sure corner, because flipping either one flips the XOR:
$$f(a, b) = \operatorname{sign}(a)\operatorname{sign}(b)\min(|a|, |b|).$$

This is the standard shortcut for the XOR of two tallies [[6]](#ref-6), [[7]](#ref-7); the exact rule is [below](#min-sum-and-why-the-tallies-scale-doesnt-matter).

| *a* | *b* | *f*(*a*, *b*) | Reading |
| --- | --- | --- | --- |
| +2.0 | +1.5 | +1.5 | both lean 0: same, as sure as the less sure corner |
| −2.0 | −1.5 | +1.5 | both lean 1: still same |
| +1.5 | −0.4 | −0.4 | opposite, but only as sure as the shaky corner |
| −0.4 | −0.4 | +0.4 | two shaky errors: same, which is the truth |
| +1.5 | 0 | 0 | one corner is unknown, so the XOR is unknown |

The last row is the removed corner `0000`: any question about it gets no answer. The fourth row matters later: two errors on one pair cancel.

### Part 2's groups fold the cube

Part 2's code: a corner with at most *p* 1s in its address is a **parity** corner, a corner with more is a **data** corner, and every parity corner's **group** (every corner with 1s wherever it has them) holds an even number of 1s.

Part 2 decoded it by polling **parallel copies**. On the tesseract with *p* = 2, data corner `0111` owns the edge `0111`–`1111`, and its parallel copies are the other edges along the first bit, `0xyz`–`1xyz`: 6 of them, plus `0000`–`1000` through the removed corner, which has nothing to say. In a codeword all of them have the same XOR, so `0111` counted their answers.

![The tesseract drawn as an inner cube 0xyz inside an outer cube 1xyz, parity corners yellow, data corners blue, 0000 dashed. The edge 0111–1111 is thick green; the six edges 0001–1001, 0010–1010, 0011–1011, 0100–1100, 0101–1101 and 0110–1110 are thick blue; the edge 0000–1000 through the removed corner is dashed grey](figures/parallel_copies.svg)

Now cut the tesseract along that same bit. The corners split into two 3-cubes: the **inner** cube `0xyz` (`0000`, `0001`, …, `0111`) and the **outer** cube `1xyz` (`1000`, `1001`, …, `1111`). The 8 edges between them, `0000`–`1000`, `0001`–`1001`, …, `0111`–`1111`, join each inner corner to its outer twin. They are exactly the edges `0111` polled. Call them **wires**.

![The tesseract drawn as an inner cube 0000 to 0111 inside an outer cube 1000 to 1111, both with grey edges; eight thick blue wires join each inner corner to the outer corner with the same last three bits](figures/cut.svg)

Now **fold**: slide the inner cube along the wires until every inner corner lies on its outer twin. The tesseract becomes one 3-cube, and every corner of it holds a pair, inner and outer.

![Animation: the inner cube 0xyz slides along the 8 wires onto the outer cube 1xyz until each inner corner lies on its twin. Then 0100's group, the square 01** inside and 11** outside in orange, slides the same way and its two halves land on one square. Last, the same square in green as 1100's group, which was in the outer cube all along](figures/fold.gif)

The fold moves no check, but it sorts them. Follow two parity corners whose groups end up on the same square:

- **`0100`'s group crosses the cut.** It is every corner with a 1 in the second bit: the square `01**` inside and the square `11**` outside. The fold lays one on the other, so the group is now one square of pairs, and it is even exactly when the pairs' XORs, inner ⊕ outer, add up to 0. It checks **inner ⊕ outer**.
- **`1100`'s group never crossed.** It is the same square `11**`, but only the outer corners. It checks the **outer values** alone.

Every check is one of these two, and the parity corner's first bit says which. A parity corner `1xyz` puts a 1 in the first bit of every corner of its group, so the group is all outer. A parity corner `0xyz` leaves that bit free, so its group has a copy on each side, and the fold stacks the copies.

So the code splits into two smaller codes, one per question from the section above:

- **Same or opposite?** Each wire asks it of its two ends. Call the answers *u* = inner ⊕ outer, one bit per wire. The crossing checks are checks on *u*.
- **Which bits?** Once *u* is known, each outer corner has two readings: its own, and its inner partner's, flipped where *u* is 1. Call the outer cube *c*. The checks that never crossed are checks on *c*.

Both are Part 2's code again, on the 3-cube: *u* (inner ⊕ outer on each wire) with the same *p* = 2, and *c* (the outer cube) with one layer fewer, *p* = 1. With *p* = 2 every corner of the 3-cube but `111` is parity, so *u* has one data bit: all 8 wires must agree, which is why Part 2 could vote. On a bigger cube *u* has more data corners, and the wires can differ. On the 5-cube with *p* = 2, for example, *u* is the 4-cube code with 5 data corners. But *u* and *c* are each a cube carrying Part 2's code, so each can be folded in turn. [The proof](#the-cube-splits-into-two-smaller-codes) is at the end.

### Recursive decoding

So decoding one cube is decoding two half-size cubes, one after the other:

1. **Fold.** Each wire reads *f*(inner, outer). Decode that half-size word as *u*.
2. **Combine.** Each outer corner reads outer + inner, or outer − inner where *u* is 1. Decode that half-size word as *c*.
3. **Rebuild.** The outer cube is *c*, the inner cube is *c* ⊕ *u*.

Each half folds again, until the pieces are small enough to decode on sight.

## Decoding on the tesseract

Take Part 2's tesseract with *p* = 2: 15 corners, 5 data bits, distance 7, so 3 flips are guaranteed fixed. (This code is small enough that the decoder below would score all its codewords at once, the *first order* step of [Any cube](#any-cube); folding it by hand shows every move.) Send all zeros, so every tally should be positive. Eleven corners arrive sure, at +1.5. Four arrive wrong but shaky, at −0.4:

```
           0000  0001  0010  0011  0100  0101  0110  0111
inner:       0   +1.5  +1.5  −0.4  −0.4  +1.5  +1.5  +1.5
           1000  1001  1010  1011  1100  1101  1110  1111
outer:     +1.5  +1.5  +1.5  −0.4  +1.5  +1.5  +1.5  −0.4
```

![The tesseract with each corner's tally: 0000 is 0, the shaky corners 0011, 0100, 1011 and 1111 read −0.4 and are ringed red, every other corner reads +1.5](figures/walk_received.svg)


**Counting fails here.** Round the tallies to bits, and there are four 1s: `0011`, `0100`, `1011`, `1111`. They all lie in one codeword of weight 7, with 1s on `0011`, `0100`, `0111`, `1000`, `1011`, `1100` and `1111`. The rounded word is 4 flips from all zeros but only 3 from that codeword, so any decoder that counts flips picks it.

**Weighing gets it right.** Compare the two candidates by [cost](#tallies): a disagreement with a shaky corner costs 0.4, one with a sure corner 1.5. Corner by corner:

| Corner | Tally | Reads | All zeros | Weight-7 codeword |
| --- | --- | --- | --- | --- |
| `0011`, `0100`, `1011`, `1111` | −0.4 each | 1 (shaky) | 0: disagrees, 4 × 0.4 | 1: agrees |
| `0111`, `1000`, `1100` | +1.5 each | 0 (sure) | 0: agrees | 1: disagrees, 3 × 1.5 |
| the other 9 | +1.5 (`0000`: 0) | 0 | 0: agrees | 0: agrees |
| **Flips counted** | | | **4** | **3** |
| **Cost** | | | **1.6** | **4.5** |

Counting picks the weight-7 codeword, because it needs fewer flips. Weighing picks all zeros, because its four flips are all on corners that were barely sure. Folding, below, finds the cheaper one without trying every codeword.

### Fold 1: same or opposite?

Each of the 8 wires reads *f*(inner, outer):

```
0000–1000:    0   with +1.5  →    0     no answer           (0000 is removed)
0001–1001:  +1.5  with +1.5  →  +1.5    same
0010–1010:  +1.5  with +1.5  →  +1.5    same
0011–1011:  −0.4  with −0.4  →  +0.4    same               (two errors cancel)
0100–1100:  −0.4  with +1.5  →  −0.4    opposite           (spoiled by 0100)
0101–1101:  +1.5  with +1.5  →  +1.5    same
0110–1110:  +1.5  with +1.5  →  +1.5    same
0111–1111:  +1.5  with −0.4  →  −0.4    opposite           (spoiled by 1111)
                                 ─────
                          total  +5.6  →  same, u = 0
```

![The eight wires of the tesseract, each labelled with f(inner, outer): 0 on 0000–1000, +1.5 on five wires, +0.4 on 0011–1011 where both ends are wrong, and −0.4 on 0100–1100 and 0111–1111. They add to +5.6: same, u = 0](figures/walk_fold1.svg)


This is Part 2's vote of `0111`, on the same 7 edges. The difference is that a spoiled wire's vote is only as loud as the shaky corner that spoiled it.

### Combine: the outer cube

With *u* = 0, the inner cube is a copy of the outer one, so each outer corner adds its inner partner's tally:

```
           1000  1001  1010  1011  1100  1101  1110  1111
c:         +1.5  +3.0  +3.0  −0.8  +1.1  +3.0  +3.0  +1.1
```

![The outer cube with the combined tallies: 1000 +1.5, 1001 +3.0, 1010 +3.0, 1011 −0.8 ringed red, 1100 +1.1, 1101 +3.0, 1110 +3.0, 1111 +1.1. The inner cube is faded](figures/walk_combine.svg)


Read the sums wire by wire. Two of the four shaky corners have a sure partner across their wire; the other two share a wire:

- **Wire `0100`–`1100`:** `0100` is wrong at −0.4, `1100` is right at +1.5. The sum at `1100` is +1.1: right. The error at `0100` is gone.
- **Wire `0111`–`1111`:** `0111` is right at +1.5, `1111` is wrong at −0.4. The sum at `1111` is +1.1: right. The error at `1111` is gone.
- **Wire `0011`–`1011`:** both ends are wrong at −0.4. The sum at `1011` is −0.8: still wrong, and now surer.

Part 2 did the same when it cancelled `0111`: flipping the inner cube made it a second copy of the outer one, and every later vote polled both copies. Folding adds the two copies corner by corner instead. Either way, *u* has to come first. Decoded alone, on its own 8 readings, the outer cube is a code of distance 4, and two flips there can already fool it.

The outer cube is a codeword with one parity layer fewer, *p* = 1: [Part 1's](/intuitive-information/error-correction-hypercube-part-1/) cube code, with its corner `1000` put back as the parity of the whole cube. Fold it again.

### Fold 2: the outer cube's wires

Cut the outer cube along the second bit, into `10yz` and `11yz`:

```
1000–1100:  +1.5  with +1.1  →  +1.1    same
1001–1101:  +3.0  with +3.0  →  +3.0    same
1010–1110:  +3.0  with +3.0  →  +3.0    same
1011–1111:  −0.8  with +1.1  →  −0.8    opposite           (spoiled by 1011)
                                 ─────
                          total  +6.3  →  same
```

![The outer cube alone with its combined tallies: 1000 +1.5, 1001 +3.0, 1010 +3.0, 1011 −0.8 ringed red, 1100 +1.1, 1101 +3.0, 1110 +3.0, 1111 +1.1. Four thick blue wires run front to back, from 10yz to 11yz, labelled f: +1.1 on 1000–1100, +3.0 on 1001–1101 and 1010–1110, −0.8 on 1011–1111. They add to +6.3: same](figures/walk_fold2.svg)

Again one bit repeated, again "same". Combine:

```
           1100  1101  1110  1111
c':        +2.6  +6.0  +6.0  +0.3
```

![The square 11yz with the new sums: 1100 +2.6, 1101 +6.0, 1110 +6.0, 1111 +0.3, all positive. The front square 10yz is faded](figures/walk_combine2.svg)

### The last square

`11yz` is down to *p* = 0, and only one check is left: the whole square is even. All four signs are positive, an even count of 1s, so the square is all 0s. (Had it been odd, the decoder would flip its least sure corner.)

### Rebuild

Every answer was "same" and every piece was all 0s, so the rebuilt word is all zeros: the codeword that was sent, at cost 1.6. The decoder never counted a flip. Every error was outvoted by a surer partner, either across a wire or in a sum.

## Any cube

### The same steps on the *m*-cube

Split the *m*-cube along its first bit, into inner tallies *a* (first bit 0) and outer tallies *b* (first bit 1):

- *u* = inner ⊕ outer is a codeword on the (*m* − 1)-cube with the **same** *p* parity layers;
- *c* = the outer half is a codeword on the (*m* − 1)-cube with **one layer fewer**, *p* − 1;
- and every codeword is (*c* ⊕ *u*, *c*).

On the tesseract above, *u* had so many layers that it was one repeated bit. On a bigger cube, *u* and *c* are codes of their own, so each folds again:

1. **Fold, to find *u*.** Each wire reads *f*(*a*, *b*). Decode the half-size word as a code with *p* layers.
2. **Combine, to find *c*.** Each outer corner reads
   $$g(a, b, u) = \begin{cases} b + a & \text{if } u = 0, \\ b - a & \text{if } u = 1. \end{cases}$$
   Decode the half-size word as a code with *p* − 1 layers, and return (*c* ⊕ *u*, *c*).
3. **Stop at simple pieces:**
   - **all parity:** every bit is 0;
   - **one data corner** (the repetition code): every bit is the sign of the sum, as in the two folds above;
   - **all data:** each bit is its own sign;
   - **first order**, two layers short of all parity (*m* + 1 data corners): score every codeword at once with a fast Walsh–Hadamard transform, Part 2's Mariner decoder, and keep the best. This step is exact. The last square above was this step on 4 corners.

This is Dumer's recursive decoder [[1]](#ref-1), [[2]](#ref-2), and the split (*c* ⊕ *u*, *c*) is the Plotkin construction.

{{< cube widget="fold" flips="0111,1001,0100" caption="Part 2's tesseract with `0111`, `1001` and `0100` flipped, as hard tallies ±1, decoded with one fold. A codeword's score adds the tallies it agrees with and subtracts the ones it disagrees with: the higher the score, the lower the cost. The inner cube is the half `0xyz`, the outer cube the half `1xyz`; blue edges are the wires. Both halves then decode as simple pieces: *u* is a repetition code, *c* is first order." >}}

### The same steps as a tree

Keep splitting every half until single corners are left, and the folds form a binary tree. Every node hands its children two half-size words:

- the **left** child gets the wire readings *f*: the fold, *u*;
- the **right** child gets the sums *g*: the combine, *c*.

The decoder walks the tree depth first, left before right, because a right child's *g* needs the *u* its left sibling decided. The leaves are the corners again, `0000` on the far left and `1111` on the far right. Going left keeps the number of parity layers and going right removes one, so a leaf with at most *p* 1s is a parity leaf, fixed at 0: exactly Part 2's parity corners. On the tesseract the data leaves come in the order `0111`, `1011`, `1101`, `1110`, `1111`. `0111` decides first, on wire readings; `1111` decides last, on a sum of every reading in the cube, and trusts every decision made before it.

![The walkthrough's tallies flowing down the folding tree. The root holds the 16 received tallies. Its left child, Fold 1's u, gets the 8 wire readings 0, +1.5, +1.5, +0.4, −0.4, +1.5, +1.5, −0.4 (blue branch, f); its right child, Combine's c, gets the 8 sums +1.5, +3.0, +3.0, −0.8, +1.1, +3.0, +3.0, +1.1 (green branch, g). Under c, Fold 2 gets +1.1, +3.0, +3.0, −0.8 and the last square +2.6, +6.0, +6.0, +0.3. Each node shows its parity layers, one fewer on every right step. The 16 leaves are the corners: the 11 parity leaves are fixed at 0, and the data leaves decide in order: 0111 on +5.6, 1011 on +6.3, 1101 on +2.9, 1110 on +6.3 and 1111 on +14.9, all 0](figures/walk_tree.svg)

### What it costs

Every level halves the block and touches each tally a fixed number of times, so one block costs *O*(*n* log *n*).

## Results: folding against voting

Going from Part 3's decoder to folding changed two things at once: the decoder (fold instead of vote) and its input (tallies instead of bits). This section measures what each change is worth, and what folding costs in time. To separate them, it runs three decoders, each one change apart:

1. **Voting on bits.** Part 3's decoder: Part 2's polls of parallel copies, made fast. Every reading is rounded to a bit, and every poll is rounded to a 0 or a 1 answer before the next one starts.
2. **Folding on bits.** This post's decoder, fed the same rounded bits as tallies of +1 or −1. The input is the same as voting's, so any gain over row 1 comes from folding itself.
3. **Folding on tallies.** The same decoder, fed the real tallies. The decoder is the same as row 2's, so any gain over row 2 comes from knowing how sure each reading is.

**The test:**

- **Codes.** Part 2's code with *m* = 7, *p* = 3: 127 corners, 64 data bits, distance 15. The second table is *m* = 8, *p* = 3: 255 corners, 163 data bits, the same distance 15.
- **Blocks.** Random data, sent through Gaussian noise.
- **Score.** The word error rate: the share of blocks decoded wrong, so lower is better.
- **Noise.** Given as E<sub>b</sub>/N<sub>0</sub>, the signal energy per data bit over the noise. Each column to the right is 1 dB more signal; 3 dB is twice the power.
- **Code used.** Folding is the crate's `decode_soft_ensemble` with one copy.

| (127, 64) | 2 dB | 3 dB | 4 dB | 5 dB | 6 dB | Time |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Voting on bits (Part 3) | 9.3e-1 | 7.0e-1 | 3.6e-1 | 8.0e-2 | 6.3e-3 | 3.7 µs |
| 2. Folding on bits | 6.7e-1 | 3.6e-1 | 9.8e-2 | 1.3e-2 | 5.4e-4 | 1.9 µs |
| 3. Folding on tallies | 2.9e-1 | 7.9e-2 | 9.3e-3 | 2.9e-4 | 1.8e-6 | **1.9 µs** |

| (255, 163) | 3 dB | 4 dB | 5 dB | 6 dB | Time |
| --- | --- | --- | --- | --- | --- |
| 1. Voting on bits (Part 3) | 9.8e-1 | 6.7e-1 | 1.9e-1 | 1.2e-2 | 9.5 µs |
| 2. Folding on bits | 6.9e-1 | 2.5e-1 | 3.0e-2 | 9.5e-4 | 2.9 µs |
| 3. Folding on tallies | 3.1e-1 | 4.2e-2 | 1.2e-3 | 3.0e-6 | **3.4 µs** |

Time is per block, one block at a time, on one core of an Apple M3 Pro, at 4 dB. Each point ran until 300 failed blocks or 4 million blocks (2 million at length 255).

**What it shows.** Read across the rows: folding on tallies at 4 dB loses about as many blocks as voting at 6 dB, so together the two changes save about 2 dB: about 37% less power. Row 2 splits that in two, measured where 1 block in 100 fails:

- **About 0.8 dB is folding itself** (row 1 to row 2). On the same bits, folding fixes every word that voting fixes ([proof below](#folding-bits-fixes-what-voting-fixes)), and many beyond. Voting rounds each poll to an answer and moves on; folding keeps the count. A wire spoiled by one flip, or a corner whose two copies disagree, goes on as a 0, not as a wrong vote.
- **About 1 dB is the tallies** (row 2 to row 3). A shaky flip now counts for less than a sure one, as in [the walkthrough](#decoding-on-the-tesseract).

And folding is 2–3 times as fast as voting: it walks the tree once instead of polling every copy, and bits cost it no more than tallies.

## Oops: the right side pays for the left

Folding on tallies is the best row so far. How far is it from the best possible? Measure it against two yardsticks, at a word error rate of 1 in 1,000:

- **The limit.** No code of this length and rate, decoded in any way, can do much better: the finite-length limit of Polyanskiy, Poor and Verdú [[8]](#ref-8).
- **This code's own best.** Maximum likelihood (ML): a decoder that always returns the cheapest codeword, however long it takes. Its error rate is measured from below: when a slow decoder's wrong answer costs no more than the codeword that was sent, ML would have failed on that block too. At (127, 64), 97% of the slow decoder's errors are of that kind, so ML is pinned to within a few hundredths of a dB; at (255, 163), about 60%, so to within 0.15 dB.

| E<sub>b</sub>/N<sub>0</sub> for 1 block in 1,000 wrong | (127, 64) | (255, 163) |
| --- | --- | --- |
| The limit, any code | 2.5 dB | 2.4 dB |
| This code, decoded ML | 2.9 dB | 2.8 dB |
| Folding on tallies | 4.6 dB | 5.0 dB |

Folding is 2.1 dB from the limit at (127, 64) and 2.6 dB at (255, 163). The gap has two parts:

- **The code's gap, about 0.4 dB:** from the limit to ML. No decoder can close it; only a different code can ([What's next](#whats-next)).
- **The decoder's gap, 1.7 dB at (127, 64) and about 2.2 dB at (255, 163):** from ML to folding. The code could fix those blocks, and folding misreads them.

So most of the gap is the decoder's, and the rest of this post goes after it. Where does folding go wrong?

Look at [the tree](#the-same-steps-as-a-tree) again. The decoder walks it left to right: the piece holding corners `0…01` decides first, the piece holding `1…11` decides last, and every piece trusts the answers decided before it. So the left side doesn't just vote first; its answer binds every piece after it. **The left side has more say than the right.**

That would be fine if the left side were also the surest. Is it? Split the (127, 64) tree into the simple pieces it stops at, in the order it decodes them, and ask two things of each piece: how often is it wrong **on its own evidence** (with every earlier answer handed to it correct), and how often is it wrong **in practice**? 200,000 blocks at 3 dB:

| Piece | Corners | Tallies made of | Wrong on its own | Wrong in practice |
| --- | --- | --- | --- | --- |
| first: `0000000`–`0011111` | 32 | two folds: the min of 4 readings | 6.9% | 6.9% |
| second: `0100000`–`0101111` | 16 | a fold, a combine, a fold: 8 readings | 1.1% | 6.1% |
| … | | | | |
| last: `1111000`–`1111111` | 8 | four combines: the sum of 16 readings | 0 in 200,000 | 5.7% |

The pieces on the left decide on wire readings, each as sure as the weakest corner behind it. The pieces on the right decide on sums of many readings, and almost never go wrong on their own. But they go wrong almost as often as the first piece, because they inherit its mistakes: in 87% of the failed blocks, the first wrong piece is the very first one.

The decoding order is biased against the right side of the tree. Its corners have the most evidence and the least say.

### The blind spot, on the tesseract

Here is the smallest block where it happens. On the tesseract (which the crate would decode in one exact step, as above), fold once by hand. That gives the smallest tree: a left side that answers one question, "same or opposite?", and a right side, the outer cube, that trusts the answer. Send all zeros, and let five corners read −2.0, wrong, a little less sure than the other ten at +2.5:

```
shaky corners:  0001  0010  0100  1000  1111    (−2.0, leaning the wrong way)
the other ten:                                  (+2.5)
corner 0000:                                    (0, removed)
```

The closest codeword is still the one that was sent: all zeros costs 5 × 2.0 = 10, every other codeword at least 12. But every shaky corner lands on its own wire:

```
0000–1000:   0   with −2.0  →   0    no answer        (0000 is removed)
0001–1001:  −2.0 with +2.5  →  −2.0  opposite         (spoiled by 0001)
0010–1010:  −2.0 with +2.5  →  −2.0  opposite         (spoiled by 0010)
0011–1011:  +2.5 with +2.5  →  +2.5  same
0100–1100:  −2.0 with +2.5  →  −2.0  opposite         (spoiled by 0100)
0101–1101:  +2.5 with +2.5  →  +2.5  same
0110–1110:  +2.5 with +2.5  →  +2.5  same
0111–1111:  +2.5 with −2.0  →  −2.0  opposite         (spoiled by 1111)
                                ─────
                         total  −0.5  →  opposite
```

Four shaky wires outvote three sure ones by 0.5. That is the left side of the tree: one question, decided first, on wires that are each only as sure as their weaker corner.

The right side is the outer cube, and it decides on sums: each wire's two readings added ("same") or subtracted ("opposite"). Here is what it would see under each answer:

```
outer corner:   1000  1001  1010  1011  1100  1101  1110  1111
if "same":      −2.0  +0.5  +0.5  +5.0  +0.5  +5.0  +5.0  +0.5   →  all zeros,   cost 10
if "opposite":  −2.0  +4.5  +4.5   0    +4.5   0     0    −4.5   →  eight 1s,    cost 12
```

Under "same", seven of the eight tallies point the right way, three of them at the strength of two sure readings. Under "opposite", three tallies cancel to nothing and the rest pull against each other. The right side's evidence says "same", and so does the whole block: the best answer under "same" costs 10, the best under "opposite" costs 12.

But the right side never gets asked. The left side has already answered "opposite", so the decoder decodes the outer cube exactly given that answer and returns the codeword with eight 1s, at cost 12. The outer cube's evidence was fine; it was asked the wrong question. **A margin of 0.5 on the weakest readings overruled a margin of 2 on all of them.**

Folding along another bit doesn't help: the five shaky corners are symmetric in the four bits, so every axis spreads them over the wires the same way.

## The fix: tilt the cube

The left side has too much say, and which corners sit on the left is only a matter of names: the tree folds along the first bit of each corner's address, then the next. So shuffle the names. The same decoder then walks a different tree, and a different set of corners decides first.

Not any shuffle will do: the shuffled codeword has to still be a codeword, or the decoder can't run on it. The shuffles that keep the cube's shape, sending every subcube to a subcube, are the **affine** ones: *x* → *Ax* + *b*, with *A* an invertible matrix of bits and *b* a fixed corner. The matrix *A* turns the cube; the corner *b* slides it. Start with the turn.

### A tilt is new names

Rename the corners. Keep three bits, but give each corner a new last bit: its old last bit XOR its first bit. Corner `1001` becomes `1000`, and `1000` becomes `1001`; corners with first bit 0 keep their names. Now fold along the first bit of the *new* names. In the old names, the fold pairs each corner with the one that differs in `1001`: diagonal wires instead of straight ones.

Any renaming *x* → *Ax*, with *A* an invertible matrix of bits, is a **tilt**. It sends `0000` to `0000`, so the removed corner stays put.

The number of tilts on the *m*-cube is (2<sup>*m*</sup> − 1)(2<sup>*m*</sup> − 2)(2<sup>*m*</sup> − 4)⋯(2<sup>*m*</sup> − 2<sup>*m*−1</sup>). On the tesseract that is 15 × 14 × 12 × 8 = **20,160** tilts ([why](#counting-the-tilts)).

To pick a tilt at random, draw a random new name for each of the four axis corners `0001`, `0010`, `0100` and `1000`, and check them in order: the first must not be `0000`, the second must not be `0000` or the first, the third must not be one of the 4 XORs of the first two, and so on (the [counting](#counting-the-tilts) says why). If any check fails, throw all four away and draw again:

| Axis | Draw | Check |
| --- | --- | --- |
| `0001` → | `0110` | ok |
| `0010` → | `1011` | ok |
| `0100` → | `0011` | ok: not `0000`, `0110`, `1011` or `1101` |
| `1000` → | `1000` | fails: `1000` = `1011` ⊕ `0011` |

Say the next draw passes: `0110`, `1011`, `0011`, `0001`. Every other corner's new name follows by XOR: `0101` = `0100` ⊕ `0001` goes to `0011` ⊕ `0110` = `0101`, and `1011` = `1000` ⊕ `0010` ⊕ `0001` goes to `0001` ⊕ `1011` ⊕ `0110` = `1100`. About 3 draws in 10 pass (20,160 of the 16<sup>4</sup> = 65,536), so it takes three or four tries, and every tilt is equally likely.

Random tilts are blind: every block gets the same draws, whatever its noise did. Cleverer orders that are just as blind don't help. I tried tilting by Part 4's rotations, and making every copy fold first along a different direction, and at these lengths neither did better than random tilts. Aiming each block's tilts at the corners its first answers got wrong does help, a lot; that gets [its own part](#whats-next).

### The code doesn't change

A tilt is only useful if the renamed codeword is still a codeword, so the same decoder can run on it. It is. Part 2's groups are straight subcubes; renamed, each one is a tilted subcube with the same number of steps, still missing `0000`. [Part 4 proved](/intuitive-information/error-correction-hypercube-part-4/#tilted-squares-are-even-in-part-2s-code) that every such tilted subcube is even in a codeword. So the renamed word passes every check. The details are [below](#a-tilt-keeps-the-code).

That is also why **encoding doesn't change**. The tilt lives only in the decoder: the sender encodes exactly as in Parts 2 and 3.

### The same block, tilted

On the diagonal wires, `0001` and `1000` differ in `1001`, so they **share** a wire. Two errors on one wire cancel:

```
0000–1001:   0   with +2.5  →   0    no answer
0001–1000:  −2.0 with −2.0  →  +2.0  same             (two errors cancel)
0010–1011:  −2.0 with +2.5  →  −2.0  opposite         (spoiled by 0010)
0011–1010:  +2.5 with +2.5  →  +2.5  same
0100–1101:  −2.0 with +2.5  →  −2.0  opposite         (spoiled by 0100)
0101–1100:  +2.5 with +2.5  →  +2.5  same
0110–1111:  +2.5 with −2.0  →  −2.0  opposite         (spoiled by 1111)
0111–1110:  +2.5 with +2.5  →  +2.5  same
                                ─────
                         total  +3.5  →  same
```

Three spoiled wires instead of four, and the vote flips. The rest of the decode lands on all zeros at cost 10. Same block, same code, same decoder, a different angle.

On bigger cubes, a tilt does more than move the first wires: it reshuffles which corners sit in the weak left pieces of the tree and which sit in the strong right ones. **A noise pattern can line up with the left side of some trees, but not with all of them.**

## The new decoding steps

Encoding is unchanged. Decoding runs several tilted copies of the folding decoder and keeps the closest answer:

1. **Tilt** the tallies with a different random tilt for each copy. The first copy is not tilted; the others are picked [at random, as above](#a-tilt-is-new-names). (The crate starts from a fixed seed, so the same block always gets the same tilts. From version 0.8 it aims its tilts instead, from 256 corners up; `.with_tilt_schedule(TiltSchedule::Random)` gives the random tilts measured here.)
2. **Fold** each copy down to its simple pieces, exactly as before.
3. **Untilt** each answer back to the original names.
4. **Keep the cheapest**: the codeword with the lowest cost.

Every copy decodes the same code, so the answers can be compared directly. The first copy is plain folding, so the result is never worse than folding alone. One good copy is enough: in the blind-spot block, the untilted copy returns cost 12, any good tilt returns cost 10, and the decoder keeps cost 10.

Most blocks don't need every copy. After each copy, a classic test by Taipale and Pursley [[4]](#ref-4) can often **prove** that no codeword is closer than the current answer, from the code's distance and the tallies' sizes. Then the decoder stops, so clean blocks pay for one copy and only hard ones pay for more. (The crate also stops when the answer is within the guaranteed number of flips of the rounded word, and it slides the cube as well as tilting it: corner `0000` only carries a tally of 0, so the decoder doesn't mind where it lands.)

This is **automorphism-ensemble decoding** [[3]](#ref-3). "Automorphism" is the textbook word for a renaming that keeps the code the same. Reed–Muller codes have an unusually large supply of them: 20,160 tilts on the tesseract, about 1.6 × 10<sup>14</sup> on the 7-cube.

## Results: with tilts

The same setup as before, now with 8 and 32 copies:

| (127, 64) | 2 dB | 3 dB | 4 dB | 5 dB | Time, 3 dB | Time, 4 dB |
| --- | --- | --- | --- | --- | --- | --- |
| Voting (Part 3), bits | 9.3e-1 | 7.0e-1 | 3.6e-1 | 8.0e-2 | 3.8 µs | 3.7 µs |
| Folding | 2.9e-1 | 7.9e-2 | 9.3e-3 | 2.9e-4 | 1.9 µs | 1.9 µs |
| Tilted, 8 copies | 4.9e-2 | 2.3e-3 | 3.4e-5 | 1 in 4 million | 4.3 µs | 2.1 µs |
| Tilted, 32 copies | 2.0e-2 | 7.2e-4 | 1.4e-5 | 1 in 4 million | 10.0 µs | 2.5 µs |

| (255, 163) | 3 dB | 4 dB | 5 dB | Time, 4 dB |
| --- | --- | --- | --- | --- |
| Voting (Part 3), bits | 9.8e-1 | 6.7e-1 | 1.9e-1 | 9.5 µs |
| Folding | 3.1e-1 | 4.2e-2 | 1.2e-3 | 3.4 µs |
| Tilted, 8 copies | 2.9e-2 | 2.3e-4 | 0 in 2 million | 7.0 µs |
| Tilted, 32 copies | 4.2e-3 | 4.5e-6 | 0 in 2 million | 14.7 µs |

At 3 dB on (127, 64), 8 copies lose 35 times fewer blocks than folding alone, and 32 copies another 3 times fewer. Measured against [the yardsticks above](#oops-the-right-side-pays-for-the-left), at 1 block in 1,000: 32 copies reach 2.9 dB at (127, 64), this code's ML, so the decoder's gap there is closed; at (255, 163) they reach 3.2 dB, with about 0.4 dB of it left. The time barely grows where the noise is low: at 4 dB most blocks stop after the first copy, and 8 copies cost 2.1 µs instead of 1.9. Where the noise is heavy, every hard block runs all its copies, and the time grows with them.

## The code

Folding on tallies, with every tally an `f32`:

```rust
/// Folding on soft tallies: + leans 0, - leans 1, the size is how sure.
/// tallies[0] is 0 (the removed corner). Returns the decoded codeword.
/// `subtrees` marks each node of the recursion; it is built once per (m, p).
fn decode_soft(tallies: &[f32], subtrees: &[Subtree]) -> Vec<bool> {
    let n = tallies.len();
    // each level's tallies sit in llrs[2^dim - 1 ..]; the top level last
    let mut llrs = vec![0f32; 2 * n - 1];
    llrs[n - 1..].copy_from_slice(tallies);
    let mut bits = vec![false; n];
    fold_step(n.trailing_zeros(), 0, 1, subtrees, &mut llrs, &mut bits);
    bits[0] = false; // corner 0 is unused
    bits
}

#[inline(always)]
fn min_sum(a: f32, b: f32) -> f32 {
    let m = a.abs().min(b.abs());
    if (a < 0.0) != (b < 0.0) { -m } else { m }
}

/// One step of the folding decoder on a block of 2^dim tallies.
/// Decoded bits go to bits[offset ..].
fn fold_step(
    dim: u32, offset: usize, node: usize, subtrees: &[Subtree],
    llrs: &mut [f32], bits: &mut [bool],
) {
    let len = 1usize << dim;
    let level = len - 1;
    match subtrees[node] {
        // all parity
        Subtree::Frozen => {
            bits[offset..offset + len].fill(false);
            return;
        }
        // one data corner: the sign of the sum
        Subtree::Repetition => {
            let sum: f32 = llrs[level..level + len].iter().sum();
            bits[offset..offset + len].fill(sum < 0.0);
            return;
        }
        // all data: each bit its own sign
        Subtree::Free => {
            let out = &mut bits[offset..offset + len];
            for (s, &l) in out.iter_mut().zip(&llrs[level..level + len]) {
                *s = l < 0.0;
            }
            return;
        }
        // first order: folded further here; the crate scores it at once
        Subtree::FirstOrder | Subtree::Mixed => {}
    }

    let (half, child) = (len / 2, len / 2 - 1);
    // fold: u from the wires, each as sure as its weaker end
    let (lower, upper) = llrs.split_at_mut(level);
    let (inner, outer) = upper[..len].split_at(half);
    for ((dst, &a), &b) in lower[child..].iter_mut().zip(inner).zip(outer) {
        *dst = min_sum(a, b);
    }
    fold_step(dim - 1, offset, 2 * node, subtrees, llrs, bits);

    // combine: c from both halves, the inner one flipped where u is 1
    let (lower, upper) = llrs.split_at_mut(level);
    let (inner, outer) = upper[..len].split_at(half);
    let u = &bits[offset..offset + half];
    for (((dst, &a), &b), &u) in
        lower[child..].iter_mut().zip(inner).zip(outer).zip(u)
    {
        *dst = if u { b - a } else { b + a };
    }
    fold_step(dim - 1, offset + half, 2 * node + 1, subtrees, llrs, bits);

    // rebuild: the inner half is c XOR u
    let (u_inner, c_outer) = bits[offset..offset + len].split_at_mut(half);
    for (a, &b) in u_inner.iter_mut().zip(c_outer.iter()) {
        *a ^= b;
    }
}
```

The tilted copies wrap it. A tilt is a table of new names, `tilt[x]` = *Ax*:

```rust
/// Decode one copy per tilt and keep the closest answer. tilts[0] is no tilt.
fn decode_tilted(tallies: &[f32], tilts: &[Vec<usize>], subtrees: &[Subtree]) -> Vec<bool> {
    let n = tallies.len();
    let mut tilted = vec![0f32; n];
    let mut best = (f32::INFINITY, Vec::new());
    for tilt in tilts {
        for x in 0..n {
            tilted[tilt[x]] = tallies[x];
        }
        let word = decode_soft(&tilted, subtrees);
        let back: Vec<bool> = (0..n).map(|x| word[tilt[x]]).collect();
        let cost: f32 = (1..n)
            .filter(|&x| back[x] != (tallies[x] < 0.0))
            .map(|x| tallies[x].abs())
            .sum();
        if cost < best.0 {
            best = (cost, back);
        }
    }
    best.1
}

/// A random tilt x -> Ax of the m-cube, as a table of new names.
fn random_tilt(m: u32, rng: &mut impl rand::Rng) -> Vec<usize> {
    let n = 1usize << m;
    loop {
        let cols: Vec<usize> = (0..m).map(|_| rng.gen_range(0..n)).collect(); // rand 0.8
        let tilt: Vec<usize> = (0..n)
            .map(|x| (0..m as usize).filter(|&i| x >> i & 1 == 1).fold(0, |y, i| y ^ cols[i]))
            .collect();
        let mut seen = vec![false; n];
        // invertible: every corner gets a different name
        if tilt.iter().all(|&y| !std::mem::replace(&mut seen[y], true)) {
            return tilt;
        }
    }
}
```

The code is shortened. It folds first-order pieces further instead of [scoring them at once with the Walsh–Hadamard transform](/intuitive-information/error-correction-hypercube-part-5-1/), which is correct but slower and a little less accurate. The crate's version, `decode_soft_ensemble`, also slides the cube as well as tilting it, stops early, takes a list size ([What's next](#whats-next)) and reuses its buffers between copies.

## Why it works

### The cube splits into two smaller codes

Without corner 0…0 the halves are unequal: the inner half has one corner fewer than the outer, so "inner = outer ⊕ *u*" can't hold corner by corner. So put 0…0 back, as the parity bit whose group is the whole cube, as in the full code of Part 2. It is a parity bit, so the data bits don't change, and the halves become equal. Decoding the code without 0…0 is decoding this full code with no reading at 0…0, which is why the decoder gives that corner the tally 0.

Write a corner of the *m*-cube as 0*w* or 1*w*, with *w* a corner of the (*m* − 1)-cube.

- **The outer half.** The group of a parity corner 1*w* lies wholly in the outer half and is the group of *w* there. 1*w* has one more 1 than *w*, so the outer half has every group of *w* with up to *p* − 1 ones even: it is a codeword with *p* − 1 parity layers.
- **Inner XOR outer.** The group of a parity corner 0*w* is the group of *w* in the inner half together with the group of *w* in the outer half. Its XOR is 0, so inner ⊕ outer has the group of every *w* with up to *p* ones even: a codeword with *p* parity layers.

Going the other way, any *c* with *p* − 1 layers and any *u* with *p* layers give a codeword (*c* ⊕ *u*, *c*), by the same two lines read backwards. So the code is exactly the set of these pairs, and decoding it splits into decoding *u* and then *c*.

### Folding bits fixes what voting fixes

Give every tally a **doubt**: how far it falls short of a sure, right vote. A tally built from *k* readings is at most *k* in size; if its right sign is *s*, its doubt is (*k* − *s* · tally)/2. That is 0 when all *k* readings are right, *k*/2 at a tally of 0, and *k* when all are wrong. Fed bits as ±1, every corner starts with *k* = 1: a flipped corner has doubt 1, the removed corner ½, every other corner 0. Call the total doubt of a word *D*.

- **A fold never adds doubt.** A wire's reading *f*(*a*, *b*) is right when both ends are right or both are wrong, and its size is the smaller of the two; when one end is wrong, *f* is wrong but no surer than that end. In each case its doubt is at most the doubts of *a* and *b* added, so *u*'s word has total doubt at most *D*, still with *k* readings.
- **A combine adds doubt exactly.** With *u* right, *g* adds two readings of the same bit with the right signs lined up: *k* + *k* readings, doubts added. So *c*'s word has total doubt *D* too, with 2*k* readings.

Now claim: a piece of distance *d* decodes right whenever *D* < *dk*/2.

- **Pieces decoded on sight** keep the cheapest codeword. Any other codeword differs from the right one on at least *d* corners, and moving a corner with doubt β to the wrong side adds *k* − 2β to the cost. So the wrong codeword costs at least *dk* − 2*D* more: strictly more, with no ties.
- **A folded piece** splits into *u*, with the same distance *d*, the same *k* and doubt at most *D*, and *c*, with distance *d*/2, 2*k* readings and doubt *D* < (*d*/2)(2*k*)/2. Both decode right, by the same claim one level down.

At the top, *k* = 1, *D* is the number of flips plus ½, and the code with 0…0 put back has distance *d* = 2<sup>*p*+1</sup>. So folding fixes every word with up to 2<sup>*p*</sup> − 1 flips: exactly Part 2's guarantee. Within it only one codeword is close enough, so folding and voting give the same answer; beyond it, folding still has the doubts that voting rounded away.

### A tilt keeps the code

Let *A* be a tilt and *w* a codeword, and name the renamed word *w*′, so *w*′(*Ax*) = *w*(*x*). Take any group *G* of Part 2's checks: a straight subcube with at least *m* − *p* steps that misses 0…0. In the old names, *G* is the set of corners *A*<sup>−1</sup>*y* for *y* in *G*. Each step of *G* becomes a step *A*<sup>−1</sup>*s*, so this is a subcube with the same number of steps, tilted. It misses 0…0, because *A* sends 0…0 to itself. Part 4 proved that every such tilted subcube is even in *w*. So *w*′ is even on *G*, for every check *G*: *w*′ is a codeword. The same argument with *A*<sup>−1</sup> goes back.

### Counting the tilts

A tilt is set by four choices: where the four axis corners `0001`, `0010`, `0100` and `1000` go. Every other corner is an XOR of axis corners (`1011` = `1000` ⊕ `0010` ⊕ `0001`), and a tilt keeps XORs, so its new name is the XOR of their new names. The four new names are the columns of *A*. In the first tilt of [A tilt is new names](#a-tilt-is-new-names), `1000` goes to `1001` and the other three axes stay put.

The four choices can't be just anything: if one new name were the XOR of others, two corners would land on the same name. So count the choices one axis at a time:

| Axis | Can go to | Choices |
| --- | --- | --- |
| first | any corner but `0000` | 16 − 1 = 15 |
| second | not `0000`, not the first | 16 − 2 = 14 |
| third | not one of the 4 XORs of the first two | 16 − 4 = 12 |
| fourth | not one of the 8 XORs of the first three | 16 − 8 = 8 |

That gives 15 × 14 × 12 × 8 = **20,160** tilts, and each one is a different renaming. The same count on the *m*-cube is (2<sup>*m*</sup> − 1)(2<sup>*m*</sup> − 2)(2<sup>*m*</sup> − 4)⋯(2<sup>*m*</sup> − 2<sup>*m*−1</sup>).

### Why the left side is weak

A tally that has been folded *j* times is the min-sum of 2<sup>*j*</sup> corners: one shaky corner among them is enough to make it shaky. A tally that has been combined *j* times is the sum of 2<sup>*j*</sup> readings, and one shaky reading among them barely moves it. The leftmost pieces of the tree have only been folded, and the rightmost only combined, so the left decides on the least evidence and the right on the most. And the left decides first.

### Min-sum, and why the tallies' scale doesn't matter

The exact rule for the XOR of two bits is 2 artanh(tanh(*a*/2) tanh(*b*/2)); *f* keeps its sign and approximates its size by the smaller of the two, which is why it is called **min-sum**. Hagenauer, Offer and Papke wrote down both the exact rule and this approximation [[6]](#ref-6); Fossorier, Mihaljević and Imai showed how little it loses in LDPC decoders [[7]](#ref-7).

Every step of the decoder, min-sum, adding, signs and the Walsh–Hadamard scores, gives the same answer if every tally is multiplied by the same positive number. So the decoder doesn't need to know σ: the raw readings work as tallies.

## What's next

Tilting gives every corner a turn on the strong side of the tree, but each copy still commits to one answer at every fold, and the tilts are drawn blind. Three things are left:

- **Aim the tilts** (more of the decoder's gap). After each copy, the corners where its answer disagrees with the readings, or with other copies, are suspects. Aim the next copy's first folds so the suspects share wires, where their errors can cancel. On the full 256-corner cube, (256, 163) with corner `0…0` kept, 8 aimed copies lose about 6 times fewer blocks than 8 random ones, for about 1.5 times the time.
- **Keep more than one answer** (the rest of the decoder's gap). At every fold, keep the few best guesses instead of one, and let the right side of the tree choose among them. That is list decoding, and it attacks the same bias from the other end. With 8 guesses in each of 32 tilted copies, (255, 163) loses 1 block in 1,000 at about 2.85 dB, within 0.15 dB of this code's ML.
- **Build long codes from small cubes** (past the code's gap). No decoder closes the code's own 0.4 dB, and one big cube stops paying as it grows: on the full 1024-corner cube, (1024, 386), even 32 randomly tilted copies with 8 guesses each sit about 1.7 dB from the limit at 1 block in 10,000 (1.4 dB with aimed tilts). A long code built from many small cubes keeps going to 2,048 bits. Each small cube is decoded exactly with a Walsh–Hadamard transform, and it has to return tallies, not bits, so its neighbours know how sure it is. At 512 bits and below it is further from the limit than this post's decoder; it pays off in length, in speed, and in knowing when it has failed.

## References

1. <span id="ref-1"></span>I. Dumer, ["Recursive decoding of Reed–Muller codes,"](https://doi.org/10.1109/TIT.2004.831838) *IEEE Transactions on Information Theory*, vol. 50, no. 8, pp. 1720–1732, 2004.
2. <span id="ref-2"></span>I. Dumer and K. Shabunov, ["Soft-decision decoding of Reed–Muller codes: recursive lists,"](https://doi.org/10.1109/TIT.2005.864443) *IEEE Transactions on Information Theory*, vol. 52, no. 3, pp. 1260–1266, 2006.
3. <span id="ref-3"></span>M. Geiselhart, A. Elkelesh, M. Ebada, S. Cammerer and S. ten Brink, "Automorphism ensemble decoding of Reed–Muller codes," *IEEE Transactions on Communications*, vol. 69, no. 10, pp. 6424–6438, 2021.
4. <span id="ref-4"></span>D. J. Taipale and M. B. Pursley, "An improvement to generalized-minimum-distance decoding," *IEEE Transactions on Information Theory*, vol. 37, no. 1, pp. 167–172, 1991.
5. <span id="ref-5"></span>J. G. Proakis and M. Salehi, *Digital Communications*, 5th ed., McGraw-Hill, 2008.
6. <span id="ref-6"></span>J. Hagenauer, E. Offer and L. Papke, ["Iterative decoding of binary block and convolutional codes,"](https://doi.org/10.1109/18.485714) *IEEE Transactions on Information Theory*, vol. 42, no. 2, pp. 429–445, 1996.
7. <span id="ref-7"></span>M. P. C. Fossorier, M. Mihaljević and H. Imai, ["Reduced complexity iterative decoding of low-density parity check codes based on belief propagation,"](https://doi.org/10.1109/26.768759) *IEEE Transactions on Communications*, vol. 47, no. 5, pp. 673–680, 1999.
8. <span id="ref-8"></span>Y. Polyanskiy, H. V. Poor and S. Verdú, ["Channel coding rate in the finite blocklength regime,"](https://doi.org/10.1109/TIT.2010.2043769) *IEEE Transactions on Information Theory*, vol. 56, no. 5, pp. 2307–2359, 2010.
