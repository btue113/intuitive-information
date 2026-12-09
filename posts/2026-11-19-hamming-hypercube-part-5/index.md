---
title: "Seeing the cube from every angle: ensemble decoding on the hypercube (part 5)"
date: 2026-11-19
draft: true
slug: hamming-hypercube-part-5
part: 5
description: "Part 4's tree always folds the cube along the same axes, so a few whispers that line up with those folds can fool it. Tilt the cube, decode it again, and keep the closest answer: the same parity, read from a different angle."
tags: [error-correcting-codes, reed-muller, hypercube, algorithms]
# Not part of the original series (which is parts 1-2 only). Kept as source notes for the
# rewrite in "Error correction on the hypercube"; never built or listed.
build:
  render: never
  list: never
  publishResources: false
---

*Part 4 turned the edge sweep into a tree that listens to whispers and keeps a short list of suspects. This post finds the tree's blind spot: it always folds the cube the same way. Then it fixes the blind spot without adding a single parity bit, by tilting the cube and asking again.*

## The problem: one sweep, one set of blind spots

Recall how Part 4's tree starts. Its first step folds the cube in half: every corner in the front half is paired with its twin in the back half, and each pair (call it a **wire**) is scored with the weakest-link rule:

```
box_plus(a, b) = −sign(a)·sign(b)·min(|a|, |b|)
```

A wire is only as sure as its least sure end. One unsure corner drags a confident partner down with it. And everything the tree decides after that first step is built on it, so an early mistake is final unless the list happens to keep the alternative.

Let's watch that go wrong on the tesseract.

### The tesseract code, one seat bigger

Take Part 2's tesseract, `CubeCode(4, 2)`: five secret corners (`1111` and the four corners with three `1`s), and every corner with one or two `1`s computing a parity bit. Corner `0000` has been left empty since Part 1. Now let it join in with the same rule as everyone else: it owns the biggest group of all, the whole tesseract, and makes that group even. That's the 16-seat Reed–Muller code `RM(1, 4)`, the `(16, 5)` row in Part 4's table.

That code has a neat property. In every one of its 32 codewords, the outer cube (`1...`) is either an **exact copy** of the inner cube (`0...`) or its **exact opposite**. So the first fold in Part 4's tree is asking a single yes-or-no question: *are the two cubes identical, or opposite?* Each of the 8 wires votes:

* both ends agree → the wire votes "identical" (a negative score),
* the ends disagree → the wire votes "opposite" (a positive score),
* and `box_plus` gives the vote the strength of the weaker end.

### Five whispers

As in Part 4, `+` means "leans `1`" and `−` means "leans `0`". The group sends all zeros, so every seat should read about `−2.0`. But noise nudges five seats over the line, to a hesitant `+1.5`:

```
whispering seats:  0001  0010  0100  1000  1111    (+1.5, leaning the wrong way)
everyone else:     the other 11 seats              (−2.0)
```

Five weak errors against eleven confident readings. The nearest codeword is still the one that was sent: all zeros disagrees with the seats on a total of `5 × 1.5 = 7.5`, and the next-closest codeword costs `9.5`. A perfect decoder gets this right.

Part 4's tree doesn't. Look at where the five whispers land in the first fold (left panel):

![The first fold of the tesseract: as received, five spoiled wires outvote three clean ones; tilted, two whispers share a wire and cancel](figures/first_fold.png)

Every whisper lands on its **own** wire:

```
0000–1000:  −2.0 with +1.5  →  +1.5  "opposite"   (spoiled by 1000)
0001–1001:  +1.5 with −2.0  →  +1.5  "opposite"   (spoiled by 0001)
0010–1010:  +1.5 with −2.0  →  +1.5  "opposite"   (spoiled by 0010)
0011–1011:  −2.0 with −2.0  →  −2.0  "identical"
0100–1100:  +1.5 with −2.0  →  +1.5  "opposite"   (spoiled by 0100)
0101–1101:  −2.0 with −2.0  →  −2.0  "identical"
0110–1110:  −2.0 with −2.0  →  −2.0  "identical"
0111–1111:  −2.0 with +1.5  →  +1.5  "opposite"   (spoiled by 1111)
                                ─────
                         total  +1.5  → "opposite"
```

Five weak wrong votes (`+7.5`) outweigh three strong right ones (`−6.0`). The tree decides the cubes are opposite, builds the rest of the answer on that, and lands on a wrong codeword that costs `9.5`. Five whispers, none of them loud, fooled it because the fold spread them across five different wires.

### Rotating the cube doesn't help

The obvious fix is to fold along a different axis. It fails. Fold along `0100`, `0010` or `0001` instead of `1000`, and each whisper still sits on its own wire, five spoiled wires out of eight, every time. All 24 rotations of the tesseract just pick a different axis to fold first, and all 24 decode a wrong word.

### A bigger list helps here, but it doesn't scale

On the tesseract, Part 4's list rescues this one: the first fold is a single yes-or-no, so a list of 2 keeps both answers and the cheaper one wins. On bigger cubes, a wrong early decision forks into many and has to survive in the list until a parity checkpoint exposes it, so the list has to grow. Here's what that costs on the 7-cube, `RM(3, 7)`, at 3.5 dB:

| Decoder | Word error rate | Time per block |
| :--- | :---: | :---: |
| Part 4's tree, L = 8 | `8.1e-4` | `29 µs` |
| Part 4's tree, L = 32 | `1.2e-4` | `84 µs` |

Four times the list, three times the time. Is there a cheaper way to get a second opinion?

## The solution: tilt the cube and decode again

### A tilt is just new names

Rename the corners. Keep the axes `0001`, `0010` and `0100` as they are, but let the fourth axis run diagonally: one step along it goes from `0000` to `1001` instead of to `1000`. A corner's new name records which steps reach it. Corner `1001` is now one step along the fourth axis, so it's renamed `1000`; corner `1000` is that step plus a step along `0001`, so it's renamed `1001`. Mathematically it's a linear map `x → Ax`. On the picture it **tilts** the cube.

Now run Part 4's tree on the renamed seats, exactly as before. The first fold still pairs "inner" with "outer", but under the new names, so in the original cube it pairs corners that differ in `1001`: diagonal wires instead of straight ones (right panel above).

### The code doesn't change

Here's why this is allowed. Besides all-zeros and all-ones, every codeword of `RM(1, 4)` is a **flat slice** of the tesseract: 8 corners lying in one flat 3-dimensional cut (all `x` with `a · x = c`, 30 of them in all). A linear map sends flat slices to flat slices, the way a tilt of a cube sends straight lines to straight lines. So the tilt shuffles codewords among themselves. The renamed seats carry the same code, with the same parity, read along different wires.

### The new vote

On the tilted wires, two whispers now **share** a wire: `0001` and `1000` are partners. And on a shared wire, two errors cancel: both ends lean the same way, so the wire votes "identical", which is the truth (`1 ⊕ 1 = 0`).

```
0000–1001:  −2.0 with −2.0  →  −2.0  "identical"
0001–1000:  +1.5 with +1.5  →  −1.5  "identical"   (two whispers cancel)
0010–1011:  +1.5 with −2.0  →  +1.5  "opposite"    (spoiled by 0010)
0011–1010:  −2.0 with −2.0  →  −2.0  "identical"
0100–1101:  +1.5 with −2.0  →  +1.5  "opposite"    (spoiled by 0100)
0101–1100:  −2.0 with −2.0  →  −2.0  "identical"
0110–1111:  −2.0 with +1.5  →  +1.5  "opposite"    (spoiled by 1111)
0111–1110:  −2.0 with −2.0  →  −2.0  "identical"
                                ─────
                         total  −5.0  → "identical"
```

Three spoiled wires instead of five, and the vote flips to the right answer. The rest of the walk then lands on all zeros, at cost `7.5`: the nearest codeword. Same five whispers, same code, same decoder, different angle.

### Every angle at once

The tesseract has 20,160 ways to tilt it (every invertible 4 × 4 matrix of bits). I ran the one-path decoder on all of them and grouped them by the direction their first fold runs in the original cube:

![Success rate of the one-path decoder over all 20,160 relabellings, grouped by first-fold direction: the four axes and 1111 never work, the other ten directions work 86% of the time](figures/every_angle.png)

* **5 directions never work:** the four axes and the long diagonal `1111`. Each one puts every whisper on its own wire.
* **10 directions work 86% of the time** (1,152 of 1,344 each). Each one pairs two whispers on a wire, where they cancel. The rest stumble at a later fold.

Overall, 11,520 of the 20,160 tilts decode the block correctly. That's the whole idea in one chart: **a noise pattern can line up with some fold directions, but not with all of them.**

## Keeping the closest answer

So decode several tilted copies and pick one. But which one? Every copy decodes **the same code**, so their answers can be compared directly:

1. **Tilt** the seats with a different relabelling for each copy.
2. **Decode** each copy with Part 4's tree and a small list.
3. **Untilt** each answer back to the original seat names.
4. **Keep the cheapest:** the codeword whose penalty (Part 4's sum of `|score|` over the seats it disagrees with) is lowest.

In our example, copy 1 returns a codeword with penalty `9.5`, copy 2 returns all zeros with penalty `7.5`, and the ensemble keeps copy 2. One good copy is enough.

Most blocks don't need every copy. After each copy, a classic test (Taipale and Pursley, 1991) can often **prove** that no codeword is closer than the current answer, using the code's minimum distance. When it does, the decoder stops. On the 7-cube at 3.5 dB, 96% of blocks get such a proof, so most stop early and only the hard ones pay for more copies. That's why the ensemble can be faster than one big list.

This is **automorphism-ensemble decoding** (Geiselhart et al., 2021). "Automorphism" is the textbook word for a relabelling that keeps the code the same.

### Why this works for Reed–Muller codes and not 5G polar codes

Reed–Muller codes are unchanged by **every** tilt `x → Ax ⊕ b`, all 20,160 × 16 of them on the tesseract. That's a huge pool of different fold directions to draw copies from.

Polar codes like 5G's run on the same tree (Part 4), but only a small family of relabellings keeps them the same, and the tree gives the same answer under most of those. Their copies are mostly clones, so the ensemble gains little.

## How much does it buy?

The same 7-cube code, `RM(3, 7)`, carrying 64 bits in a 128-bit block, at 3.5 dB, with 5G's own polar code as the yardstick:

| Decoder | Word error rate | Time per block |
| :--- | :---: | :---: |
| Part 4's tree, L = 8 | `8.1e-4` | `29 µs` |
| Part 4's tree, L = 32 | `1.2e-4` | `84 µs` |
| **8 tilted copies × L = 4** | **`1.0e-4`** | **`18 µs`** |
| 5G NR polar + CRC-11, L = 32 | `1.5e-4` | `90 µs` |

Eight small decodes beat one big one, at a fifth of the time, and edge out the 5G code at the same block length. On the 8-cube, `RM(3, 8)` carrying 93 bits in 256, the difference is bigger: at 3 dB, Part 4's tree with L = 32 fails on `2.0e-3` of blocks, and 32 tilted copies × L = 8 fail on `2.2e-5`, about 100× fewer.

(Times were measured with 8 blocks decoding in parallel, so compare them with each other, not as single-core latency. The 5G code is my own implementation of the 3GPP standard, not a reference library.)

## What tilting can't fix

There's one kind of error no tilt can touch. Flip four seats hard (`0010`, `0011`, `0100`, `0111`, each reading a full `+1.0` against everyone else's `−1.0`). All four lie in the inner cube, and "all `1`s on the inner cube" is a codeword. So the received word sits **exactly halfway** between it and all zeros: 4 seats off from each. No tilt changes that, because the tie is in the code, not in the angle. Any decoder is down to a coin flip. The ensemble finds the nearest codeword; it can't make the sent one nearer.

On the 7-cube, that is now almost the whole story. With 32 tilted copies × L = 8 at 3.5 dB, I counted 937 failed blocks out of 9.6 million. In 915 of them (98%), the wrong answer was **strictly closer** to what arrived than the sent codeword. No decoder could have fixed those. The decoder has done its job; what's left is the code.

And the code has a reason to lose those blocks. `RM(3, 7)` has **94,488 codewords** at its minimum distance of 16: one for every 4-dimensional flat slice of the 7-cube, of which only 280 are the axis-aligned subcubes from Parts 2 and 3. That's a lot of close neighbours for noise to push toward. Making the code itself better, without losing the tilts that make the ensemble work, is a different kind of problem. That's Part 6.

## The code

`decode_soft_ensemble(&llrs, list_size, copies)` and its certified version `decode_soft_ensemble_checked` live in the [Rust port of ECC-HyperCube](https://github.com/btue113/ECC-HyperCube), on the same `superset_xor` butterfly as everything since Part 3. The first copy is always the untilted cube, so the ensemble is never worse than Part 4's tree on its own.

## References

1. Bui, T. (2026). When cheaters whisper: soft list decoding on the hypercube (part 4). *Intuitive Information*.
2. Reed, I. S. (1954). A class of multiple-error-correcting codes and the decoding scheme. *Transactions of the IRE Professional Group on Information Theory*, 4(4), 38–49.
3. Geiselhart, M., Elkelesh, A., Ebada, M., Cammerer, S., & ten Brink, S. (2021). Automorphism ensemble decoding of Reed–Muller codes. *IEEE Transactions on Communications*, 69(10), 6424–6438.
4. Taipale, D. J., & Pursley, M. B. (1991). An improvement to generalized-minimum-distance decoding. *IEEE Transactions on Information Theory*, 37(1), 167–172.
5. Tal, I., & Vardy, A. (2015). List decoding of polar codes. *IEEE Transactions on Information Theory*, 61(5), 2213–2226.
