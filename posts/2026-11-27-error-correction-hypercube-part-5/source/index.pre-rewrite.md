---
title: "Error correction on the hypercube (part 5): Folding the cube, from every angle"
date: 2026-12-03
draft: true
slug: error-correction-hypercube-part-5
part: 5
description: "A receiver knows how sure it is of each bit, and counting flips throws that away. Folding the cube in half keeps it: decoding becomes two half-size decodes, in n log n time. Folding has a blind spot, though: a few shaky bits that line up with the fold fool it. Tilt the cube, fold again, and keep the closest answer."
series: "Error correction on the hypercube"
tags: [error-correcting-codes, reed-muller, hypercube, algorithms, soft-decoding]
---

## The problem: bits arrive as voltages

Every decoder so far, up to [Part 4](/intuitive-information/error-correction-hypercube-part-4/), takes in bits. Real receivers measure numbers: a Wi-Fi or 5G radio measures the amplitude of a wave, a flash drive the charge in a cell. Send a 0 as +1 volt and a 1 as −1 volt; noise adds a random amount, typically Gaussian with spread σ. From a reading *v*, the receiver can say how much likelier 0 is than 1:

$$\frac{P(0 \mid v)}{P(1 \mid v)} = \frac{e^{-(v-1)^2/2\sigma^2}}{e^{-(v+1)^2/2\sigma^2}} = e^{2v/\sigma^2}.$$

With σ = 0.8, a reading of +1.2 makes 0 about 40 times likelier; +0.1 only 1.4 times. Rounding both to 0 makes them equal votes, and that changes answers. Two readings of +0.1 and one of −1.2 vote 2 to 1 for 0, but the evidence says 1: log-odds of independent readings add, and 0.31 + 0.31 − 3.75 < 0.

So the vote should add **tallies**, the log-odds 2*v*/σ<sup>2</sup>: the sign is the guess (+ for 0, − for 1), the size is how sure. The removed corner `0000` gets 0. 5G and Wi-Fi decoders take tallies; on Gaussian noise that is worth about 2 dB, the same error rate with about a third less power.

So why did Parts 1–4 decode bits? Because tallies aren't always there, and aren't always worth their cost:

- **Some decoders only ever see bits.** Memory ECC reads stored bits, not voltages. A code wrapped around a soft decoder sees that decoder's output, which is bits: DVB-S2 puts a hard BCH code around its soft LDPC code to clean up the rare errors the soft decoder leaves.
- **A tally costs a slow read.** A flash drive reads each cell against one threshold and gets a bit. A tally takes extra reads at other thresholds, so drives decode the bits first and re-read for tallies only when that fails.
- **A tally costs wires and power.** It takes 3–6 bits instead of 1. At 100–800 Gb/s on optical links, that cost per bit matters, and hard codes still run there, alone or around a soft one.

Hard decoding is the fast first try and the clean-up after a soft decoder. Soft decoding is where the signal is analog and a few more bits per reading are affordable.

### The code: back to Part 2's layers

This post uses [Part 2's](/intuitive-information/error-correction-hypercube-part-2/) Reed–Muller code, not Part 4's lines. Data and parity sit where Part 2 put them:

- a corner with at most *p* 1s is a **parity** corner, and a corner with more is a **data** corner;
- each parity corner *v* owns a **group**, every corner whose address has 1s wherever *v* has them: a straight subcube;
- the rule: every parity corner's group holds an even number of 1s.

Part 4's code has a different structure. Its checks are the lines of the unfolded grid, tilted squares that run around a ring of 15 beads, and its data sits on seven beads in a row. Those lines don't split cleanly into two halves of the cube, so the folding below doesn't apply to them.

Part 2's groups do split. A straight subcube lies wholly in one half of the cube, or crosses both halves in matching pieces. That is what lets the decoder fold the cube in half.

This post decodes that code on tallies by folding the cube in half, then fixes folding's blind spot by tilting the cube.

## Folding: two halves that check each other

### Two corners, two questions

Start with one edge: two corners with tallies *a* and *b*. There are two things a decoder can ask about them.

**Do they hold the same bit, and which?** If the code says both ends hold the same bit, the two tallies are two readings of it, and log-odds add:
$$a + b.$$
With *a* = +1.5 and *b* = −0.3, the sum is +1.2: the sure end outvotes the shaky one, and the bit is 0.

**Are they the same, or opposite?** Now the question is the XOR of the two ends. Its sign is the product of the two signs. It is only as sure as the **less** sure end, because flipping either end flips the XOR:
$$f(a, b) = \operatorname{sign}(a)\operatorname{sign}(b)\min(|a|, |b|).$$

| *a* | *b* | *f*(*a*, *b*) | Reading |
| --- | --- | --- | --- |
| +2.0 | +1.5 | +1.5 | both lean 0: same, as sure as the less sure end |
| −2.0 | −1.5 | +1.5 | both lean 1: still same |
| +2.0 | −1.5 | −1.5 | they lean opposite ways: opposite |
| +1.5 | −0.3 | −0.3 | opposite, but only as sure as the shaky end |
| +2.0 | 0 | 0 | one end is unknown, so the XOR is unknown |

The last row is the removed corner `0000`: any wire through it votes 0.

Adding is for two readings of one bit; *f* is for one reading of the XOR of two bits. Folding is these two moves, used on half a cube at a time.

### A cube: what the two halves have to agree on

Take Part 1's code on the 3-cube: parity corners `001`, `010` and `100`, data corners `011`, `101`, `110` and `111`, and `000` removed. Split it along the first bit into the front half `0xy` and the back half `1xy`, two squares. The edges between them, `000`–`100`, `001`–`101`, `010`–`110` and `011`–`111`, are the **wires**.

![The 3-cube with parity corners 001, 010 and 100 in yellow, data corners 011, 101, 110 and 111 in blue, and 000 dashed. The front square 000, 001, 010, 011 is shaded orange, the back square 100, 101, 110, 111 green, and the four edges between them are drawn thick blue as wires](figures/split_cube.svg)

With *p* = 1 the three groups are faces: `1**` for `100`, `*1*` for `010` and `**1` for `001`. Read them with the split in mind:

- **`1**` is the back half.** So the back half has an even number of 1s. Call it *c*.
- **`**1` holds two wires**, `001`–`101` and `011`–`111`. If the face is even, the two wires agree: either both have equal ends, or both have opposite ends. (Split four bits with an even number of 1s into two pairs, and the two pairs' XORs are equal.) In the same way, `*1*` makes `010`–`110` agree with `011`–`111`.

So the three wires that miss `000` all agree. Either every one has equal ends, and the front half is a copy of the back, or every one has opposite ends, and the front is the back flipped. Call that one bit *u*: 0 for copy, 1 for flipped. The fourth wire runs to the removed corner, so it tells nothing.

A codeword is then: pick a back half *c* with an even number of 1s, pick *u*, and the front half is *c* ⊕ *u*. That is 3 free bits in *c* and 1 in *u*, the code's 4 data bits. Decoding splits the same way, into two steps, each a group of corners checking one question.

**Step 1: same or opposite?** Every wire holds one reading of *u*: the XOR of its two ends, *f*(front, back). Four readings of one bit add up: that is the vote on *u*. The wire through the removed corner `000` reads 0 and doesn't vote.

**Step 2: what is the back half?** With *u* known, each back corner has two readings of its bit: its own tally, and its front partner's, flipped if *u* is 1. Add them. Then the square checks itself: if its signs give an odd number of 1s, flip its least sure corner. The front half is the back half XOR *u*.

Send all zeros, and let two corners come in wrong but shaky:

| Corner | `000` | `001` | `010` | `011` | `100` | `101` | `110` | `111` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tally | 0 | **−0.3** | +1.5 | +1.2 | +1.4 | +1.1 | **−0.2** | +1.6 |

![Three 3-cubes. Left: the received tallies, with 001 at −0.3 and 110 at −0.2 ringed in red and 000 dashed. Middle: the four wires between the front and back squares, labelled 0, −0.3, −0.2 and +1.2, which add to +0.7: same, u = 0. Right: the back square shaded, its corners reading +1.4, +0.8, +1.3 and +2.8: all 0s, so the front is all 0s too](figures/fold_cube.svg)

- **Step 1.** The wires read *f*(0, +1.4) = 0, *f*(−0.3, +1.1) = −0.3, *f*(+1.5, −0.2) = −0.2 and *f*(+1.2, +1.6) = +1.2. The vote is +0.7: the halves are the same, *u* = 0.
- **Step 2.** The back corners read 1.4 + 0 = +1.4, 1.1 − 0.3 = +0.8, −0.2 + 1.5 = +1.3 and 1.6 + 1.2 = +2.8. All positive: the back half is all 0s, an even count, so nothing to flip. The front half is the same.

Both errors are fixed. Part 1's decoder sees the same block as two flipped bits, one more than it can fix, and lands on a wrong codeword one flip away. Folding gets it right because each error was shaky, and each sat on a wire with a sure partner.

### Any cube

The same split works on every cube and every number of parity layers. Split the *m*-cube along its first bit, into front tallies *a* and back tallies *b*:

- *u* = front ⊕ back is a codeword on the (*m* − 1)-cube with the **same** *p* parity layers;
- *c* = the back half is a codeword on the (*m* − 1)-cube with **one layer fewer**, *p* − 1;
- and every codeword is (*c* ⊕ *u*, *c*). The proof is [below](#the-cube-splits-into-two-smaller-codes).

On the 3-cube above, *u* had so many parity layers that it was one repeated bit, and *c* so few that it was one check. On a bigger cube, *u* and *c* are codes of their own, so each folds again, down to cubes small enough to decode directly:

1. **Fold, to find *u*.** Each wire reads *f*(*a*, *b*). Decode the half-size word *f* as a code with *p* layers.
2. **Combine, to find *c*.** Each back corner has two readings:
   $$g(a, b, u) = \begin{cases} b + a & \text{if } u = 0, \\ b - a & \text{if } u = 1. \end{cases}$$
   Decode the half-size word *g* as a code with *p* − 1 layers, and return (*c* ⊕ *u*, *c*).
3. **Stop at simple pieces.** The recursion ends early on four kinds of subcube:
   - all parity: every bit is 0;
   - one data corner (the repetition code): every bit is the sign of the sum, the same majority vote as `1111` polling its 15 single corners in Part 2;
   - all data: each bit is its own sign;
   - first order, one parity layer short of all parity: score every codeword at once with a fast Walsh–Hadamard transform, Part 2's Mariner decoder [[3]](#ref-3), and keep the best. This step is exact: it finds the closest codeword of the piece. (The square's "flip the least sure corner" above is this step on 4 corners.)

With hard bits, a received 0 is +1 and a 1 is −1, and the same steps count votes instead of weighing them.

{{< cube widget="fold" flips="0111,1001,0100" caption="Part 2's tesseract with `0111`, `1001` and `0100` flipped, as hard tallies ±1, decoded with one fold. The inner cube is the front half `0xyz`, the outer cube the back half `1xyz`; blue edges are the wires. Both halves then decode as simple pieces: *u* is a repetition code, *c* is first order." >}}

This is Dumer's recursive decoder [[1]](#ref-1), [[2]](#ref-2), and the split (*c* ⊕ *u*, *c*) is the Plotkin construction.

### The same steps as a tree

Lay the 8 corners in a row, `000` to `111`, and keep splitting every row in half until single corners are left. That is a binary tree. Every node holds a row of tallies and hands its children two half rows:

- the **left** child gets the wire readings *f*: the fold, *u*;
- the **right** child gets the sums *g*: the combine, *c*.

![A binary tree. The root holds the 8 tallies 0, −0.3, +1.5, +1.2, +1.4, +1.1, −0.2, +1.6. Blue f branches go left, green g branches go right: 0, −0.3, −0.2, +1.2 and +1.4, +0.8, +1.3, +2.8; then 0, −0.3 / −0.2, +0.9 / +1.3, +0.8 / +2.7, +3.6. The 8 leaves are the corners 000 to 111: parity leaves 000, 001, 010, 100 are 0; data leaves 011, 101, 110, 111 read +0.7, +2.1, +2.7, +6.3 and decide 0](figures/fold_tree.svg)

The decoder walks the tree depth first, left before right, because a right child's *g* needs the bits its left sibling decided. Each level folds along the next bit: the root along the first, its children along the second, and so on.

The leaves are the corners again, in order. Going left keeps the number of parity layers and going right removes one, so a leaf whose name has at most *p* 1s is a **parity** leaf: its bit is known to be 0, whatever its tally says. These are exactly Part 2's parity corners, here `000`, `001`, `010` and `100`. A **data** leaf takes the sign of its tally. Leaf `011` reads +0.7, step 1's vote on *u* again, and every later leaf hears the corners decided before it. On the way back up, every node sets front = back ⊕ *u*: that is Part 3's sweep, rebuilding the codeword from the leaves.

The simple pieces of step 3 are subtrees the decoder doesn't need to walk. Here the left subtree has a single data leaf, `011`, so it is a repetition code; the right one is first order.

### What it costs

Every level halves the block and touches each tally a fixed number of times, so one block costs *O*(*n* log *n*). Part 3's voting costs about *k* · *n*: every voter polls copies that cover most of the cube. On hard flips, one block at a time on one CPU core, with \(2^p - 1\) random flips:

| (*m*, *p*) | (*n*, *k*) | Voting (Part 3), µs | Folding, µs | Speedup |
| --- | --- | --- | --- | --- |
| (7, 3) | (127, 64) | 3.46 | **0.82** | 4× |
| (10, 4) | (1023, 638) | 57.40 | **6.13** | 9× |
| (15, 7) | (32767, 16384) | 23,389.83 | **194.86** | 120× |

Folding is faster, and it corrects more: every pattern of up to \(2^p - 1\) flips, and many patterns with more, where voting fails, because the sums in *g* carry how sure each reading is instead of rounding every vote to a bit.

## The blind spot: five shaky corners

Folding makes its biggest decision first. On the tesseract, fold once: *u* is a repetition code, so every codeword's back half is an exact copy of its front half, or its exact opposite. The first fold asks one question, **same or opposite?**, and each of the 8 wires votes on it with *f*:

- both ends lean the same way: the wire votes "same" (a positive *f*);
- the ends disagree: the wire votes "opposite" (a negative *f*);
- and the vote is as strong as the weaker end.

Everything after that is built on the answer. Here is a block where it goes wrong.

Send all zeros, so every tally should be positive. Noise pushes five corners over the line: they read −2.0, wrong, but a little less sure than the other ten, which read +2.5.

```
shaky corners:  0001  0010  0100  1000  1111    (−2.0, leaning the wrong way)
the other ten:                                  (+2.5)
corner 0000:                                    (0, removed)
```

The closest codeword is still the one that was sent. All zeros disagrees with the five shaky corners, a penalty of 5 × 2.0 = 10. Every other codeword costs at least 12. A perfect decoder gets this block right.

Folding doesn't. Every shaky corner lands on its own wire:

```
0000–1000:   0   with −2.0  →   0    no vote          (0000 is removed)
0001–1001:  −2.0 with +2.5  →  −2.0  "opposite"       (spoiled by 0001)
0010–1010:  −2.0 with +2.5  →  −2.0  "opposite"       (spoiled by 0010)
0011–1011:  +2.5 with +2.5  →  +2.5  "same"
0100–1100:  −2.0 with +2.5  →  −2.0  "opposite"       (spoiled by 0100)
0101–1101:  +2.5 with +2.5  →  +2.5  "same"
0110–1110:  +2.5 with +2.5  →  +2.5  "same"
0111–1111:  +2.5 with −2.0  →  −2.0  "opposite"       (spoiled by 1111)
                                ─────
                         total  −0.5  →  "opposite"
```

Four shaky wires outvote three sure ones by 0.5. The decoder answers "opposite", decodes *c* exactly given that answer, and returns the codeword with 1s on `0001`, `0010`, `0101`, `0110`, `1000`, `1011`, `1100` and `1111`. It costs 12. The exact step at the bottom can't help: it is exact only for the question it was handed.

**Folding along another axis doesn't help either.** The five shaky corners are symmetric in the four bits, so folding along `0100`, `0010` or `0001` spreads them over the wires the same way, and fails the same way.

## Tilt the cube

### A tilt is new names

Rename the corners. Keep three axes, but give each corner a new last bit: its old last bit XOR its first bit. Corner `1001` becomes `1000`, and corner `1000` becomes `1001`; corners with first bit 0 keep their names. Now fold along the first bit of the *new* names. In the old names, the fold pairs each corner with the one that differs in `1001`: diagonal wires instead of straight ones.

Any renaming of the form *x* → *Ax*, with *A* an invertible matrix of bits, is a **tilt**. It sends `0000` to `0000`, which matters here: the removed corner must stay the removed corner. (Shifts, *x* → *x* ⊕ *b*, would move it, so this post doesn't use them.)

### The code doesn't change

A tilt is only useful if the renamed word is still a codeword, so the decoder can run on it unchanged. It is. Part 2's checks are straight subcubes: every group of a parity corner must be even. Rename the corners, and each of those groups, read in the old names, is a tilted subcube with the same number of steps that still misses `0000`. [Part 4 proved](/intuitive-information/error-correction-hypercube-part-4/#tilted-squares-are-even-in-part-2s-code) that every such tilted subcube is even in a codeword. So the renamed word passes every check. The details are [below](#a-tilt-keeps-the-code).

### The same block, tilted

On the diagonal wires, two shaky corners **share** a wire: `0001` and `1000` differ in `1001`. On a shared wire, two errors cancel: both ends lean the wrong way, so the wire votes "same", which is the truth (1 ⊕ 1 = 0).

```
0000–1001:   0   with +2.5  →   0    no vote
0001–1000:  −2.0 with −2.0  →  +2.0  "same"           (two errors cancel)
0010–1011:  −2.0 with +2.5  →  −2.0  "opposite"       (spoiled by 0010)
0011–1010:  +2.5 with +2.5  →  +2.5  "same"
0100–1101:  −2.0 with +2.5  →  −2.0  "opposite"       (spoiled by 0100)
0101–1100:  +2.5 with +2.5  →  +2.5  "same"
0110–1111:  +2.5 with −2.0  →  −2.0  "opposite"       (spoiled by 1111)
0111–1110:  +2.5 with +2.5  →  +2.5  "same"
                                ─────
                         total  +3.5  →  "same"
```

Three spoiled wires instead of four, and one of the old spoiled wires now votes for the truth. The vote flips, and the rest of the decode lands on all zeros at cost 10: the closest codeword. Same block, same code, same decoder, a different angle.

### Every angle at once

The tesseract has 20,160 tilts: every invertible 4 × 4 matrix of bits. I ran the one-fold decoder on all of them and grouped them by the direction their first fold runs in the old names:

![Bar chart over the 15 fold directions. The four axes 0001, 0010, 0100, 1000 and the long diagonal 1111 decode the block correctly for 0 of 1,344 tilts each; the other ten directions decode it for 1,344 of 1,344](figures/every_angle.svg)

The pattern has a one-line reason. A fold along direction *d* puts two shaky corners on one wire exactly when they differ by *d*. The shaky corners differ pairwise by the six directions with two 1s and the four with three 1s, so those ten directions each pair up two of them, and the vote comes out right. The four axes and `1111` pair none, and fail. In all, 13,440 of the 20,160 tilts decode the block.

On the tesseract, once the first vote is right everything below it is exact, so a direction either always works or never does. On bigger cubes later folds can still go wrong, and the split is less clean. The idea is the same: **a noise pattern can line up with some fold directions, but not with all of them.**

## Keep the closest

So decode several tilted copies and pick one. Every copy decodes the same code, so the answers can be compared directly:

1. **Tilt** the tallies with a different random tilt for each copy. The first copy is not tilted.
2. **Fold** each copy down to its simple pieces.
3. **Untilt** each answer back to the original names.
4. **Keep the cheapest**: the codeword with the lowest penalty, the sum of |tally| over the corners it disagrees with.

The first copy is the plain folding decoder, so the ensemble is never worse than folding alone. In the example, the untilted copy returns a codeword with penalty 12 and any of the ten good directions returns all zeros with penalty 10, so the ensemble keeps all zeros. One good copy is enough.

Most blocks don't need every copy. After each copy, a classic test by Taipale and Pursley [[5]](#ref-5) can often **prove** that no codeword is closer than the current answer, from the code's minimum distance and the tallies' sizes. When it does, the decoder stops, so clean blocks pay for one copy and only the hard ones pay for more.

This is **automorphism-ensemble decoding** [[4]](#ref-4). "Automorphism" is the textbook word for a renaming that keeps the code the same. Reed–Muller codes have an unusually large supply of them: every tilt of the cube, 20,160 on the tesseract and about 1.6 × 10<sup>14</sup> on the 7-cube. That makes it easy to find copies whose folds differ.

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
    let (mut sums, mut fwht) = (vec![false; n], vec![0f32; n]);
    fold_step(n.trailing_zeros(), 0, 1, subtrees, &mut llrs, &mut sums, &mut fwht);
    sums[0] = false; // corner 0 is unused
    sums
}

#[inline(always)]
fn min_sum(a: f32, b: f32) -> f32 {
    let m = a.abs().min(b.abs());
    if (a < 0.0) != (b < 0.0) { -m } else { m }
}

/// One step of the folding decoder on a block of 2^dim tallies.
/// Decoded bits go to sums[offset ..].
fn fold_step(
    dim: u32, offset: usize, node: usize, subtrees: &[Subtree],
    llrs: &mut [f32], sums: &mut [bool], fwht: &mut [f32],
) {
    let len = 1usize << dim;
    let level = len - 1;
    match subtrees[node] {
        // all parity
        Subtree::Frozen => {
            sums[offset..offset + len].fill(false);
            return;
        }
        Subtree::Repetition => {
            let sum: f32 = llrs[level..level + len].iter().sum();
            sums[offset..offset + len].fill(sum < 0.0);
            return;
        }
        // all data
        Subtree::Free => {
            let bits = &mut sums[offset..offset + len];
            for (s, &l) in bits.iter_mut().zip(&llrs[level..level + len]) {
                *s = l < 0.0;
            }
            return;
        }
        Subtree::FirstOrder => { /* fast Walsh–Hadamard transform */ return; }
        Subtree::Mixed => {}
    }

    let (half, child) = (len / 2, len / 2 - 1);
    // fold: u from the wires, each as sure as its weaker end
    let (lower, upper) = llrs.split_at_mut(level);
    let (front, back) = upper[..len].split_at(half);
    for ((dst, &a), &b) in lower[child..].iter_mut().zip(front).zip(back) {
        *dst = min_sum(a, b);
    }
    fold_step(dim - 1, offset, 2 * node, subtrees, llrs, sums, fwht);

    // combine: c from both halves, the front one flipped where u is 1
    let (lower, upper) = llrs.split_at_mut(level);
    let (front, back) = upper[..len].split_at(half);
    let u = &sums[offset..offset + half];
    for (((dst, &a), &b), &u) in
        lower[child..].iter_mut().zip(front).zip(back).zip(u)
    {
        *dst = if u { b - a } else { b + a };
    }
    fold_step(dim - 1, offset + half, 2 * node + 1, subtrees, llrs, sums, fwht);

    // the front half is c XOR u
    let (u_front, c_back) = sums[offset..offset + len].split_at_mut(half);
    for (a, &b) in u_front.iter_mut().zip(c_back.iter()) {
        *a ^= b;
    }
}
```

The ensemble wraps it. A tilt is a table of new names, `tilt[x]` = *Ax*:

```rust
/// Decode one copy per tilt and keep the closest answer. tilts[0] is no tilt.
fn decode_ensemble(tallies: &[f32], tilts: &[Vec<usize>], subtrees: &[Subtree]) -> Vec<bool> {
    let n = tallies.len();
    let mut tilted = vec![0f32; n];
    let mut best = (f32::INFINITY, Vec::new());
    for tilt in tilts {
        for x in 0..n {
            tilted[tilt[x]] = tallies[x];
        }
        let word = decode_soft(&tilted, subtrees);
        let back: Vec<bool> = (0..n).map(|x| word[tilt[x]]).collect();
        let penalty: f32 = (1..n)
            .filter(|&x| back[x] != (tallies[x] < 0.0))
            .map(|x| tallies[x].abs())
            .sum();
        if penalty < best.0 {
            best = (penalty, back);
        }
    }
    best.1
}

/// A random tilt x -> Ax of the m-cube, as a table of new names.
fn random_tilt(m: u32, rng: &mut impl rand::Rng) -> Vec<usize> {
    let n = 1usize << m;
    loop {
        let cols: Vec<usize> = (0..m).map(|_| rng.gen_range(1..n)).collect();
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

The code is shortened: the first-order case is left out, and the crate's version, `decode_soft_ensemble`, adds the early stop and reuses its buffers between copies.

## Measured speeds and error rates

<!-- TODO: re-measure with the crate (decode_soft_ensemble, corner 0000 at tally 0) at
     (127, 64) and (255, 163); add Part 4's lines at lengths 63 and 255, and 5G polar.
     The numbers below are from LIMITS-NOTES (2026-11-11), full length 128, unoptimized example code. -->

**Soft tallies.** The 7-cube code with 64 data bits, readings with Gaussian noise, word error rate (the share of blocks decoded wrong) at three noise levels, and time per block on one core. The bound is the best any code of this length and rate can do.

| Decoder | 2.5 dB | 3.0 dB | 3.5 dB | Time |
| --- | --- | --- | --- | --- |
| Folding | 2.4e-1 | 1.2e-1 | 5.8e-2 | 4 µs |
| Ensemble, 8 copies | 1.9e-2 | 4.1e-3 | 5.4e-4 | 35 µs |
| Ensemble, 32 copies | 4.8e-3 | 1.1e-3 | 9e-5 | 134 µs |
| Bound | 8.9e-4 | 6.2e-5 | 1.9e-6 | — |

Eight copies lose more than ten times fewer blocks than folding alone; 32 copies, another four times fewer.

**Hard flips.** The same code fed hard bits, share of blocks decoded correctly for a given number of flips (the guarantee is 7):

| Flips | Voting (Part 3) | Folding | Ensemble, 8 | Ensemble, 32 |
| --- | --- | --- | --- | --- |
| 10 | 4% | 61% | 98% | 98% |
| 12 | 0% | 26% | 83% | 88% |
| 14 | 0% | 7% | 35% | 53% |

## What tilting can't fix

Thirty-two copies still lose 5 blocks in 1,000 at 2.5 dB, where the bound allows fewer than 1. More copies barely help. A decoder that keeps the 256 best candidates at every fold, close to the best any decoder can do on this code, loses 4.1 in 1,000.

<!-- TODO: measure the share of ensemble failures where the wrong codeword is strictly closer
     than the one sent (old notes: 98% with 32 copies x list 8). -->

What's left is the code, not the decoder. In most failed blocks the wrong answer is **closer** to what arrived than the codeword that was sent. No decoder can fix those: it finds the closest codeword, and it can't make the sent one closer.

And the code has a reason to lose them. Every tilted 4-dimensional subcube of the 7-cube is a codeword, by the same argument that makes tilts keep the code. There are 94,488 of them, and only 280 are straight. Each sits 15 or 16 corners from all zeros, the code's minimum distance. That is a lot of close neighbours for noise to push toward.

## Why it works

### The cube splits into two smaller codes

Without corner 0…0 the halves are unequal: the front has one corner fewer than the back, so "front = back ⊕ *u*" can't hold corner by corner. So put 0…0 back, as the parity bit whose group is the whole cube, as in the full code of Part 2. It is a parity bit, so the data bits don't change, and the halves become equal. Decoding the code without 0…0 is decoding this full code with no reading at 0…0, which is why the decoder gives that corner the tally 0.

Write a corner of the *m*-cube as 0*w* or 1*w*, with *w* a corner of the (*m* − 1)-cube.

- **The back half.** The group of a parity corner 1*w* lies wholly in the back half and is the group of *w* there. 1*w* has one more 1 than *w*, so the back half has every group of *w* with up to *p* − 1 ones even: it is a codeword with *p* − 1 parity layers.
- **Front XOR back.** The group of a parity corner 0*w* is the group of *w* in the front half together with the group of *w* in the back half. Its XOR is 0, so front ⊕ back has the group of every *w* with up to *p* ones even: a codeword with *p* parity layers.

Going the other way, any *c* with *p* − 1 layers and any *u* with *p* layers give a codeword (*c* ⊕ *u*, *c*), by the same two lines read backwards. So the code is exactly the set of these pairs, and decoding it splits into decoding *u* and then *c*.

### A tilt keeps the code

Let *A* be a tilt and *w* a codeword, and name the renamed word *w*′, so *w*′(*Ax*) = *w*(*x*). Take any group *G* of Part 2's checks: a straight subcube with at least *m* − *p* steps that misses 0…0. In the old names, *G* is the set of corners *A*<sup>−1</sup>*y* for *y* in *G*. Each step of *G* becomes a step *A*<sup>−1</sup>*s*, so this is a subcube with the same number of steps, tilted. It misses 0…0, because *A* sends 0…0 to itself. Part 4 proved that every such tilted subcube is even in *w*. So *w*′ is even on *G*, for every check *G*: *w*′ is a codeword. The same argument with *A*<sup>−1</sup> goes back.

### Min-sum, and why the tallies' scale doesn't matter

The exact rule for the XOR of two bits is 2 artanh(tanh(*a*/2) tanh(*b*/2)); *f* keeps its sign and approximates its size by the smaller of the two, which is why it is called **min-sum**.

Every step of the decoder, min-sum, adding, majority signs and the Walsh–Hadamard scores, gives the same answer if every tally is multiplied by the same positive number. So the decoder doesn't need to know σ: the raw readings work as tallies.

## What's next: many small cubes

The ensemble reaches the code's ceiling, so the next step is a different code. Part 6 builds a long code out of many small ones: every bit sits in two small cubes, tesseracts like Part 1's, each decoded exactly with the same Walsh–Hadamard transform as the first-order pieces here. The small cubes pass what they learn back and forth until they agree. That is a **generalized LDPC** code.

It needs one thing folding doesn't give: folding takes tallies in and returns bits. In Part 6 every small cube has to return tallies too, so its neighbours know how sure it is.

## References

1. <span id="ref-1"></span>I. Dumer, ["Recursive decoding of Reed–Muller codes,"](https://doi.org/10.1109/TIT.2004.831838) *IEEE Transactions on Information Theory*, vol. 50, no. 8, pp. 1720–1732, 2004.
2. <span id="ref-2"></span>I. Dumer and K. Shabunov, ["Soft-decision decoding of Reed–Muller codes: recursive lists,"](https://doi.org/10.1109/TIT.2005.864443) *IEEE Transactions on Information Theory*, vol. 52, no. 3, pp. 1260–1266, 2006.
3. <span id="ref-3"></span>R. R. Green, ["A serial orthogonal decoder,"](https://descanso.jpl.nasa.gov/history/pdf/sps37-39v4_p247-252.pdf) *JPL Space Programs Summary* 37-39-IV, pp. 247–253, 1966.
4. <span id="ref-4"></span>M. Geiselhart, A. Elkelesh, M. Ebada, S. Cammerer and S. ten Brink, "Automorphism ensemble decoding of Reed–Muller codes," *IEEE Transactions on Communications*, vol. 69, no. 10, pp. 6424–6438, 2021.
5. <span id="ref-5"></span>D. J. Taipale and M. B. Pursley, "An improvement to generalized-minimum-distance decoding," *IEEE Transactions on Information Theory*, vol. 37, no. 1, pp. 167–172, 1991.
