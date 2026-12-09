---
title: "Parity corners that echo: PAC codes on the hypercube (part 3.5)"
date: 2026-11-11
draft: true
slug: hamming-hypercube-part-3-5
part: 3.5
description: "Every parity corner of a Reed–Muller code makes the same promise: my switch is 0. Arıkan's PAC codes run a tiny shift register over the corners, so most parity corners promise something else: my switch equals a secret decided a few steps ago. Same seats, same secrets, far fewer look-alike codewords."
series: "Hamming codes on the hypercube"
tags: [error-correcting-codes, reed-muller, polar-codes, pac-codes, hypercube]
---

<!--
REVIEW NOTES (delete before publishing)
* Numbers come from examples/improve_rm.rs, modes `zoo` and `coupling`, on the
  uncommitted branch experiment/improve-rm (worktree ../ecc-hypercube-improve).
  n = 128, k = 64; hard input 1000 blocks per cell; soft input up to 20,000 blocks
  or 100 block errors per cell.
* "3,120 lightest codewords" for PAC is what a list search found (list 4096), so
  it is a lower bound; RM(3,7)'s 94,488 is exact (standard formula).
* The post assumes Part 3's "switches" (View B) and mentions a decoder that walks
  the corners in order and keeps a short list. That decoder is Part 4's tree. If
  this lands before Part 4, the paragraph "How the decoder hears an echo" needs to
  stand alone; if after Part 5, it can shrink and point at Part 5's CRC.
* References: check the exact titles/years before publishing.
-->

*Part 3 kept the trick and sped up the magician. This post keeps the magician and changes one promise. In every code so far, a parity corner promised "my switch is 0". Here most parity corners promise "my switch equals a secret decided a few steps ago" instead. The seats, the secrets and the decoder all stay the same, but the cube now has far fewer codewords that look alike.*

## Every parity corner makes the same promise

Recall Part 3's two views of the same cube. In View A each corner holds a seat's bit. One sweep turns that into View B, where every secret corner holds its **switch** and every parity corner holds its group check. For a codeword, every parity corner in View B holds `0`. That's the promise:

> **parity corner:** "my switch is 0."

Running the sweep the other way builds the codeword from the switches. A switch at corner `v` pushes a `1` into every corner whose `1`s sit inside `v`'s. A switch with three `1`s lights a 3-cube of 8 corners, one with four `1`s lights 16, and so on.

So the lightest codeword a code can make is the smallest subcube one secret switch can light on its own. Take the 7-cube code `RM(3, 7)` (128 seats, 64 secrets): the secret corners have four or more `1`s. One secret switch alone lights a 4-cube: **16 corners**. Any two codewords differ in at least 16 seats, which is why the magician can always catch 7 cheaters.

This is also why the parity corners can't be chosen more cleverly. With promises of the form "my switch is 0", the only way to keep every lit subcube at 16 corners or more is to put the 0s on *every* corner with three or fewer `1`s. That is exactly Reed–Muller. To do better, a parity corner has to promise something else.

## A shift register on the corners

In 2019 Erdal Arıkan, who invented polar codes, proposed a different promise. Write the secrets on the secret corners and `0` on the parity corners, just as before. Then, before the sweep, walk the corners in decoding order (`0000`, `0001`, … `1111`) with a tiny shift register. Each corner's switch becomes its own value plus a few of the values just behind it:

```
switch i = value i ⊕ value i−2 ⊕ value i−3 ⊕ value i−5 ⊕ value i−6
```

The taps `1 0 1 1 0 1 1` (written `133` in octal) are the same ones that space probes used for convolutional codes. The rest is unchanged: one sweep turns the switches into the codeword. Arıkan called the result a **PAC code** (polarization-adjusted convolutional).

Here it is on Part 2's tesseract, plus the empty corner `0000`: 16 seats, with secrets on the 5 corners that have three or four `1`s.

![PAC's shift register on the tesseract](figures/pac_cube.png)

Follow the register as it slides along the strip:

* **Step 8 (`1000`)** looks back at steps 7, 6, 5, 3 and 2. On the taps it finds only parity corners, which hold `0`, so its switch stays `0`. It keeps the old promise.
* **Steps 9, 10 and 12 (`1001`, `1010`, `1100`)** each find the secret at step 7 (`0111`) on one of their taps. Their switches stop being `0`. Each now promises: **"my switch equals the secret at `0111`."**
* **Step 13 (`1101`)** is a secret corner, and it also gets `0111` added. It carries its own secret mixed with an echo.

That's the whole idea. Three parity corners turned into **echoes** of a secret that was decided a few steps earlier. On the 7-cube, 41 of the 64 parity corners become echoes. Each one watches only secrets from the last 6 steps.

## What one secret does to the codeword

The bottom half of the figure flips the single secret at `0111` and shows which seats change.

* **Reed–Muller:** switch `0111` alone lights the flat 3-cube inside it, which is the whole inner cube: 8 seats.
* **PAC:** the register also flips switches `1001`, `1010`, `1100` and `1101`. Their subcubes overlap and cancel, and what's left is a twisted set: `0000, 0001, 0011, 0100, 0110, 0111` on the inner cube and `1010, 1101` on the outer one.

That's still 8 seats. On the tesseract the twist can't make anything heavier, because every codeword of this little code already has 8 ones, the most any 16-seat code with 5 secrets can guarantee.

The 7-cube has room. Both codes still have codewords of weight 16, so the guarantee stays at 7 cheaters. But the flat 4-cubes that each secret switch used to light on its own now get twisted into heavier shapes. Reed–Muller has **94,488** codewords of weight 16. With the register, a list search finds only about **3,120**. Fewer codewords look like the right one, so there are fewer ways for a burst of cheaters to make the magician pick the wrong answer.

## How the decoder hears an echo

The tree decoder settles the switches one at a time, in the same order `0000 → 1111`, and can keep a short list of guesses (Part 4 builds it). In Reed–Muller, a parity corner only tells the decoder "this should be 0", and it hears that through the noisy seats.

An echo says more: "this should equal the secret you guessed at `0111`". If that guess was wrong, the next echo flags it within a few steps, and the decoder drops that guess from its list.

Two consequences, both measured on the 7-cube (128 seats, 64 secrets):

* **With a list of 1, nothing changes.** Reed–Muller and PAC fix exactly the same blocks (89%, 59% and 25% of blocks with 8, 10 and 12 cheaters). An echo can't help a decoder that has nowhere else to go.
* **With a list, the echoes pay off:**

| cheaters (hard input) | RM, list 8 | PAC, list 8 | RM, list 256 | PAC, list 256 |
|---|---|---|---|---|
| 12 | 81% | 91% | 88% | 99% |
| 14 | 39% | 50% | 55% | **88%** |

  With whispers instead of shouts (soft input, 2.5 dB), the failure rate drops from 5.2e-3 to **1.4e-3** at list 256. That is within a factor of two of the usual finite-length estimate for the best any 128-seat code with 64 secrets could do (about 8.9e-4).

Reed–Muller stops improving after list 32, because its 94,488 look-alikes are already the problem. PAC keeps improving, because most of those look-alikes are gone.

## Does the shape of the register matter?

Not much, as long as the secrets stay where Reed–Muller put them. I tried replacing the register with random echoes: each parity corner copies a random half of the secrets just before it, looking back at most 2, 8 or 64 secrets.

| echoes on the 7-cube | parity corners that echo | 14 cheaters, list 256 |
|---|---|---|
| none (Reed–Muller) | 0 of 64 | 55% |
| register 7 (looks back 2) | 28 | 72% |
| register 23 (looks back 4) | 26 | 74% |
| register 133 (looks back 6) | 41 | 88% |
| random, looks back 2 secrets | 36 | 86% |
| random, looks back 64 secrets | 42 | 88% |

What matters is **how many** parity corners become echoes, not how far back they look. Arıkan's `133` is a good choice because it turns most of the 64 parity corners into echoes, not because its window is short.

Looking far back only hurts when an echo is the *only* thing guarding a weak secret. Part 5's CRC frees a few parity corners with three `1`s to carry extra secrets, so each of those lights only an 8-corner 3-cube. Nothing checks them until the CRC at the very end of the block. A short list loses the right answer before then: with an 11-bit CRC and list 8, it fixes 44% of blocks with 12 cheaters, against Reed–Muller's 81%.

BCH codes go further. They free 7 such corners and guard them with echoes that typically look back about 30 secrets. They have the best guarantee of all (any 10 cheaters, against Reed–Muller's 7), but the tree decoder can't use it: even with list 256 it fixes fewer blocks than on plain Reed–Muller (34% against 55% at 14 cheaters).

## One cube, many codes

Put the same 128 seats under different promises and every famous code family appears. Same sweep, same decoder, same 64 parity corners; only the promises change:

![Nine codes on the 7-cube: data, parity corners that stay 0, and parity corners that echo](figures/zoo.png)

| code | the promises | strength | weakness |
|---|---|---|---|
| Reed–Muller | every corner with ≤ 3 ones stays 0 | checks arrive immediately | 94,488 look-alikes cap it |
| polar | the 64 least reliable corners stay 0 | best when you can't keep a list | some secrets light only 8 seats |
| **PAC** | Reed–Muller's corners, most turned into short echoes | keeps the guarantee, few look-alikes | needs a list (or a sequential search) |
| CRC-aided (Part 5) | a few freed corners, guarded by echoes at the very end | strong with a big list | weak with a small one |
| BCH | most promises are long echoes | largest guarantee | the tree can't decode it; needs Berlekamp–Massey |
| polar subcodes | a mix: mostly 0s, a few medium echoes | best with a list of 8 | design is fiddly |

In textbooks these codes live in four different languages: Galois fields, Boolean polynomials, channel polarization and shift registers. On the cube they are one picture, and the picture predicts how they behave. **Where** a parity corner sits sets how light a codeword can be. **Whether** it echoes decides how many look-alikes survive. **How far back** it looks decides how big a list the decoder needs.

## References

1. E. Arıkan, "From sequential decoding to channel polarization and back again," arXiv:1908.09594, 2019.
2. P. Trifonov and V. Miloslavskaya, "Polar subcodes," *IEEE Journal on Selected Areas in Communications*, 34(2), 2016.
3. I. Tal and A. Vardy, "List decoding of polar codes," *IEEE Transactions on Information Theory*, 61(5), 2015.
4. I. S. Reed, "A class of multiple-error-correcting codes and the decoding scheme," *Transactions of the IRE Professional Group on Information Theory*, 4(4), 1954.
