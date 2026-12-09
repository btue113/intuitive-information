---
title: "When cheaters whisper: soft list decoding on the hypercube (part 4)"
date: 2026-11-02
draft: true
slug: hamming-hypercube-part-4
part: 4
description: "What if the seats don't shout 0 or 1, but tell you how sure they are? Turning Part 3's edge sweep into a tree lets the hypercube listen to whispers, keep a short list of suspects, and beat the 2013 voter by a hundredfold."
tags: [error-correcting-codes, reed-muller, polar-codes, hypercube, algorithms]
# Not part of the original series (which is parts 1-2 only). Kept as source notes for the
# rewrite in "Error correction on the hypercube"; never built or listed.
build:
  render: never
  list: never
  publishResources: false
---

*Part 3 made the 2013 decoder faster without changing a single answer. This post changes the question: what if the seats don't shout a hard 0 or 1, but tell you how sure they are? Using the same edge sweep from Part 3 in a new way turns the hypercube into a soft list decoder—the algorithm behind modern Reed–Muller and polar codes.*

## Two hesitant liars beat one confident truth-teller

In Parts 1, 2 and 3, every seat had to answer with a hard `0` or `1`. On a real radio or wire, though, bits arrive as continuous voltages. Suppose `+1.0` means a clean `1` and `−1.0` means a clean `0`. Before the 2013 magician even looks at the cube, a hard-decision receiver rounds every positive number to `1` and every negative number to `0`.

That throws away half the clues. A seat that whispers `−0.05` ("I'm barely more than 50% sure it's 0") gets the exact same vote as a seat that shouts `+0.95` ("I'm 99% sure it's 1").

Take the smallest code in my program: `CubeCode(2, 1)`, a 2-cube (a square) with corner `00` left empty. Corner `11` holds a single secret bit, and corners `10` and `01` hold parity copies of it, so it's just Part 1's 3-person repetition game. Suppose the group sends `1, 1, 1`, and noise on the wire delivers:

```
corner:    11 (secret)   10 (parity)   01 (parity)
sent:           1             1             1
received:    +0.95         −0.05         −0.08
```

![Hard voting vs. soft confidence on the 3-bit square](figures/soft_3bit.png)

Watch what happens under the two rules:

* **Hard voting (`decode`)**: Rounds the three numbers to `1, 0, 0`. Two seats say `0` and one says `1`, so the majority votes **`0`**—wrong, because two hesitant errors outvoted one rock-solid truth-teller.
* **Soft voting (`decode_soft`)**: Adds the signed confidences directly:

  ```
  +0.95 + (−0.05) + (−0.08) = +0.82 > 0   →   1
  ```

One confident seat outweighs two unsure ones. That's the whole reason soft decoding exists.

## Why soft parallel edges still hit a wall

So why not just replace the hard votes in Part 2's parallel edges with soft confidence scores?

I tried that first. Take Part 1's 7-seat cube (`CubeCode(3, 1)`, Hamming `(7, 4)`), where the 4 secret corners (`111, 110, 101, 011`) have two or three `1`s and the 3 parity corners (`100, 010, 001`) have a single `1`. Suppose everyone sends `0` (`−0.90`), but three seats get hit by noise:

* Parity corner **`001`** crosses zero to **`+0.30`** (a liar).
* Parity corner **`010`** barely crosses zero to **`+0.10`** (a whispering liar).
* Secret corner **`111`** stays on the right side but only just, at **`−0.30`** (a hesitant truth-teller).

![Two errors on the 7-bit cube: 001 (+0.30) and 010 (+0.10) lie, 111 (−0.30) is unsure](figures/cube_7bit_errors.png)

Hard voting fails right away: two seats flipped, and Hamming `(7, 4)` only guarantees correcting one.

What if each weight-2 secret corner (`110`, `101`, `011`) asks its 3 parallel edges using soft confidence? Look at how the two endpoints of an edge combine when you ask *"is this edge even (`0`) or odd (`1`)?"* An edge is only as trustworthy as its **shakiest endpoint**: if one end is `−0.90` and the other is `+0.10`, the `+0.10` end could flip with a breath of wind and flip the whole edge's parity with it. So the strength of an edge parity check is the **smaller** of its two magnitudes. Its sign says whether the two ends agree: ends that agree make an even edge (`−`), ends that disagree make an odd edge (`+`):

```
box_plus(a, b) = −sign(a) · sign(b) · min(|a|, |b|)
```

(The minus sign is only there because `+` means `1` in this post. The code flips every sign on the way in so that `+` means `0`, the usual polar convention, and then the minus sign disappears.)

Now let Part 2's voter run on these soft scores. In level 1, the three weight-2 secret corners `011`, `101` and `110` vote at the same time. Each one asks its 3 parallel edges, the edges that point along the one direction where its label has a `0`. For `011` that is the first bit, the `1..` direction: the edges `011–111`, `010–110` and `001–101`. (The fourth edge in that direction, `000–100`, touches the empty corner and says nothing.) Then level 2 strips their answers out of the cube and lets `111` vote on whatever is left.

![Part 2's voter with soft scores: 011 votes +0.10 and goes wrong, then 111 sums the rest and never re-checks](figures/soft_voter_trap.png)

**Level 1, at `011`.** Each edge gives its `box_plus` score:

```
011–111:  box_plus(−0.90, −0.30) = −0.30    (ends agree: even)
010–110:  box_plus(+0.10, −0.90) = +0.10    (ends disagree: odd)
001–101:  box_plus(+0.30, −0.90) = +0.30    (ends disagree: odd)
vote(011) = −0.30 + 0.10 + 0.30 = +0.10   →   011 = 1   (wrong)
```

Two of the three edges run through a liar, so two of the three say "odd". The honest edge `011–111` can't outvote them, because its weakest end is the hesitant `111` (`−0.30`). `011` loses by a whisker, `+0.10`. The other two votes are fine: `101` gets `−0.90` and `110` gets `−1.10`, both correctly `0`.

**Level 2, at `111`.** The voter strips `011 = 1` out of the cube: it flips every corner whose `1`s all sit inside `011`'s, which is `001`, `010` and `011` itself (and the empty `000`). After that, all 7 corners should hold the same bit, `u[111]`, so `111` just adds them up:

```
−0.30 − 0.10 + 0.90 − 0.90 − 0.90 − 0.90 − 0.30 = −2.50   →   111 = 0
```

That is a confident answer, and the voter stops there. The decoded word has `1`s at `001`, `010` and `011`, which is wrong.

Look at what it ignored on the way:

1. **A close call is final.** `011` wins by `+0.10`, a coin flip, but the voter commits to it as firmly as to `110`'s `−1.10`. Nothing keeps `011 = 0` around as a backup.
2. **Nobody looks back.** After the strip, corner `011` reads `+0.90` while every other corner leans toward `0`. That is a loud contradiction, but the final vote simply outvotes it. Count how far each candidate is from the wire. The decoded word disagrees with it at one corner, `011` (`0.90`). All zeros disagrees at two corners, `001` and `010`, but only by `0.30 + 0.10 = 0.40`. The voter never compares the two, so it keeps the worse answer.

Hold on to those two numbers, `0.40` and `0.90`. They come back below as the two path penalties.

To fix both flaws at once, we don't need a new graph. We just need Part 3's edge sweep.

## Part 3's sweep, run as a tree

Remember Shortcut 1 from Part 3 (`superset_xor`)? We walked the directions of the cube one by one, and in each direction every `0`-side corner added in its `1`-side neighbor across the edge:

* Run the sweep once on a valid codeword, and **every parity corner becomes `0`**, while the secret corners hold the **switches** (the answers to Part 2's edge questions).
* Run the exact same sweep a second time, and the switches turn back into the codeword.

In Part 3 we ran that sweep on hard bits, one direction at a time across the whole cube. Now look at what the same sweep does if we fold the 3-cube in half one direction at a time—first splitting the 8 corners into the front face (`0..`) and back face (`1..`), then splitting each face into top and bottom edges, down to single corners:

![Folding the 3-cube from 8 corners down to 4, 2, and 1](figures/cube_fold_tree.png)

At every split between a `0`-half (`front`) and a `1`-half (`back`), a corner in the `front` half holds `u_front ^ u_back` and its twin in the `back` half holds `u_back`. Call their scores `L0` (front) and `L1` (back):

1. **Step Left (into the `front` half, `0..`)**: We don't know `u_back` yet, so each edge combines `front` and `back` using the weakest-link rule:

   ```
   L_front = box_plus(L0, L1)
   ```
2. **Decide the `front` half**: Walk down to the leaves of the `front` half and decide their bits `u_front`.
3. **Step Right (into the `back` half, `1..`)**: Now we *know* `u_front`! We strip `u_front` out of the `front` half immediately, so `front` and `back` are now two independent measurements of the same bit `u_back`. We simply **add their strengths together**:

   ```
   L_back = L1 + L0   if u_front = 0
   L_back = L1 − L0   if u_front = 1
   ```

Notice the magic in Step 3: as soon as `011` (the last corner of the front face) is decided, its decision is cancelled out of the back face *before* `100, 101, 110, 111` are ever visited. Every corner benefits from every corner decided before it.

**Why the `front` half goes first.** The two halves aren't equal. Part 3's sweep adds each `1`-side corner into its `0`-side twin, so the `back` face is pure (`u_back`), while the `front` face is mixed (`u_front ^ u_back`). The order follows from that:

* **`front` first:** each twin pair XORs to `u_front`, because `u_back` cancels. So `u_front` can be judged from all 8 corners before `u_back` is known.
* **`back` first:** the `front` face says nothing about `u_back` until `u_front` is known, so `u_back` hears only its own 4 corners. Then `u_front` hears only the 4 `front` corners, because the `back` face doesn't contain it. Half the evidence is thrown away at every split.

Decide the mixed half first, and both halves hear all 8 corners. With a list of 1, that's the difference between failing on 2.5% of noisy blocks and failing on 50.5% (tesseract RM(1, 4), 3 dB).

## Worked example: calculating `box_plus` and walking the tree by hand

Let's trace the exact numbers on our 7-bit cube so you can follow every calculation by hand. On the wire, the 8 corners of the 3-cube start with:

```
Front face  L0 (000, 001, 010, 011) = [ 0.00, +0.30, +0.10, −0.90 ]
Back face L1 (100, 101, 110, 111) = [ −0.90, −0.90, −0.90, −0.30 ]
```

(`000` is the empty corner, so its score is `0.00`; `001 = +0.30` and `010 = +0.10` are the two parity liars; `111 = −0.30` is the hesitant secret corner; all other corners arrived at `−0.90`.)

Whenever the walk reaches a single leaf corner (`000` through `111` in numeric order), only two rules apply:

* **At a parity corner (`001, 010, 100`, plus the empty corner `000`, which is forced to `0` the same way)**: In every honest codeword, Part 3's sweep leaves **`0`** at every parity corner. So the magician never guesses here: he forces the switch to `0`. If the arriving score wanted `1` (`> 0`), the path pays that score as a **penalty**.
* **At a secret corner (`011, 101, 110, 111`)**: The switch could be `0` or `1`, so the magician **forks the path in two**—one assuming `0`, one assuming `1`—and keeps the `L` paths with the lowest total penalty so far.

### Round 1: Fold into the Front face (`000..011`)

![Round 1: only the front face is lit; each front corner pairs with its back twin across a pink depth edge](figures/round1_front_face.png)

We step **Left** from the 8-corner cube into the 4-corner front face (`0..`) by pairing each front corner with its back partner using `box_plus(a, b) = −sign(a)·sign(b)·min(|a|, |b|)`:

```
.00:  box_plus( 0.00, −0.90) =  0.00     (000 with 100; empty corner 000 carries no signal)
.01:  box_plus(+0.30, −0.90) = +0.30     (001 with 101; opposite signs → +, smaller magnitude is 0.30)
.10:  box_plus(+0.10, −0.90) = +0.10     (010 with 110; opposite signs → +, smaller magnitude is 0.10)
.11:  box_plus(−0.90, −0.30) = −0.30     (011 with 111; same sign      → −, smaller magnitude is 0.30)
```

So the Front face (`000, 001, 010, 011`) starts with **`[0.00, +0.30, +0.10, −0.30]`**. Now we split the front face into its top edge (`000, 001`) and bottom edge (`010, 011`):

1. **Top edge (`000, 001`) — Step Left via `box_plus`:**
   Pair `[0.00, +0.30]` with `[+0.10, −0.30]`:
   ```
   L[000, 001] = [ box_plus(0.00, +0.10),  box_plus(+0.30, −0.30) ]
               = [ 0.00,  +0.30 ]
   ```
   * **Leaf `000` (Step Left):** `box_plus(0.00, +0.30) = 0.00`. Empty corner → forced to `u[000] = 0` (penalty **`0.00`**).
   * **Leaf `001` (Step Right, `L1 + L0` since `u[000] = 0`):** `+0.30 + 0.00 = +0.30`. Parity corner! Even though the score wants `1` (`+0.30`), every codeword has `u[001] = 0`, so we force `u[001] = 0` and pay a penalty of **`0.30`**.

2. **Bottom edge (`010, 011`) — Step Right via `L1 + L0`:**
   Because both bits on the top edge were `0`, we **add** the top edge `[0.00, +0.30]` to the bottom edge `[+0.10, −0.30]`:
   ```
   L[010, 011] = [ +0.10 + 0.00,  −0.30 + (+0.30) ]
               = [ +0.10,  0.00 ]
   ```
   Look at the second slot: the lie at `001` (`+0.30`) and the hesitant truth at `111` (`−0.30`) just cancelled each other out to `0.00`!
   * **Leaf `010` (Step Left):** `box_plus(+0.10, 0.00) = 0.00`. Parity corner → forced to `u[010] = 0` (penalty stays **`0.30`**).
   * **Leaf `011` (Step Right, `L1 + L0` since `u[010] = 0`):** `0.00 + (+0.10) = +0.10`.

   That is how **`011` arrives with `+0.10`**: the lie at `001` neutralized `111`, leaving the whisper at `010` (`+0.10`) to tip `011` onto the wrong side! Because `011` is our first **secret corner**, the decoder forks into two paths:
   * **True path (`u[011] = 0`)**: Disagrees with `+0.10`, so it pays `0.10` → total penalty **`0.40`**. Unwinding leaves the front face's bits at `u_front = [0, 0, 0, 0]`.
   * **Bait path (`u[011] = 1`)**: Agrees with `+0.10`, so it pays nothing → total penalty **`0.30`** (in the lead!). Unwinding Part 3's XOR sweep on the front face (`u_front ^= u_back` at both splits) spreads that `1` across all four corners of the front face: `u_front = [1, 1, 1, 1]`.

### Round 2: Step Right into the Back face (`100..111`) — where the trap springs

![Round 2: only the back face is lit, on the true path (L1 + L0) and on the bait path (L1 − L0), where 111 flips to +0.60](figures/round2_back_face.png)

Now we step **Right** from the root into the back face (`100, 101, 110, 111`). Remember the rule: we add `L1 + L0` where `u_front = 0`, and subtract `L1 − L0` where `u_front = 1`:

* **On the True path (`u_front = [0, 0, 0, 0]`), we add `L1 + L0`:**
  ```
  L_back = [ −0.90 + 0.00,  −0.90 + (+0.30),  −0.90 + (+0.10),  −0.30 + (−0.90) ]
          = [ −0.90,         −0.60,            −0.80,            −1.20 ]
  ```
  Every entry is negative (leans `0`)! Stepping Left down to **parity checkpoint `100`** gives:
  ```
  L[100, 101] = [ box_plus(−0.90, −0.80),  box_plus(−0.60, −1.20) ] = [ −0.80, −0.60 ]
  Leaf 100    = box_plus(−0.80, −0.60) = −0.60   (wants 0 → pays 0.00, total stays 0.40!)
  ```
  From there, the remaining secret corners simply add up in phase:
  * **Leaf `101`:** `−0.60 + (−0.80) = −1.40` → `u[101] = 0`
  * **Edge `11.`:** `[−0.80 + (−0.90), −1.20 + (−0.60)] = [−1.70, −1.80]`
  * **Leaf `110`:** `box_plus(−1.70, −1.80) = −1.70` → `u[110] = 0`
  * **Leaf `111`:** `−1.80 + (−1.70) = −3.50` → `u[111] = 0` (final penalty **`0.40`**).

* **On the Bait path (`u_front = [1, 1, 1, 1]`), we subtract `L1 − L0`:**
  ```
  L_back = [ −0.90 − 0.00,  −0.90 − (+0.30),  −0.90 − (+0.10),  −0.30 − (−0.90) ]
          = [ −0.90,         −1.20,            −1.00,            +0.60 ]
  ```
  Look at the fourth number (`+0.60`): subtracting the honest `011` (`−0.90`) from `111` (`−0.30`) flipped `111`'s slot to **`+0.60`**! When we step Left down to **parity checkpoint `100`**, that `+0.60` flows straight through `box_plus`:
  ```
  L[100, 101] = [ box_plus(−0.90, −1.00),  box_plus(−1.20, +0.60) ] = [ −0.90, +0.60 ]
  Leaf 100    = box_plus(−0.90, +0.60) = +0.60   (wants 1, forced to 0 → taxed +0.60!)
  ```
  Parity checkpoint `100` immediately bills the bait path `0.60`, pushing its penalty from `0.30` up to **`0.90`**.

## Checkpoints and forks: the full 8-leaf scoreboard

Here is the whole walk side by side (`L = 2`):

![The 8-leaf walk on the 3-cube: parity checkpoints and secret forks](figures/scl_tree_walk.png)

| Leaf visited | Role on cube | Soft score arriving | What happens on the true path (`all 0s`) | What happens on the bait path (`011 = 1`) |
| :---: | :--- | :---: | :--- | :--- |
| **`000`** | Empty | `0.00` | Forced to `0` (penalty `0.00`). | — |
| **`001`** | Parity (`wt 1`) | `+0.30` (wants `1`) | Forced to `0`, so the path pays `0.30`. Every path pays this: the lie at `001` costs everyone the same. | — |
| **`010`** | Parity (`wt 1`) | `0.00` | Its check pairs `+0.10` with the `0.00` left where the lie at `001` cancelled `111`, so it says nothing. Penalty stays `0.30`. | — |
| **`011`** | **Secret (`wt 2`)** | `+0.10` (wants `1`!) | The two lies on the front face make `011` lean the wrong way. Choosing `0` costs `0.10` (total **`0.40`**). | Choosing `1` is free (total **`0.30`**), so the bait path is now **ahead**. A greedy decoder (L = 1) takes it and never looks back. |
| **`100`** | Parity (`wt 1`) | `−0.60` / `+0.60` | **Checkpoint!** The true path sees `−0.60`, agrees with `0`, and pays nothing (`0.40`). | Cancelling the wrong `011` into the back face makes parity corner `100` look like a `1` (`+0.60`). It is forced to `0` and pays **`0.60`** (total **`0.90`**). |
| **`101`** | **Secret (`wt 2`)** | `−1.40` / `−0.30` | Picks `0` for free (`0.40`). | Picks `0` for free (`0.90`). |
| **`110`** | **Secret (`wt 2`)** | `−1.70` / `−0.60` | Picks `0` for free (`0.40`). | Picks `0` for free (`0.90`). |
| **`111`** | **Secret (`wt 3`)** | `−3.50` / `−2.50` | All seven seats now add up in phase, turning the unsure `−0.30` on the wire into a confident `−3.50`: `111 = 0`, **total `0.40`, the winner**. | `111 = 0`, total `0.90`. |

Look at rows `011` and `100`. At corner `011`, the two lies briefly made the wrong path (`011 = 1`, penalty `0.30`) look better than the true path (`011 = 0`, penalty `0.40`). A single-path decoder takes the bait, and that is exactly what `decode_soft_list(.., 1)` returns: the wrong message. Because the list kept both paths alive for one more step, parity checkpoint `100` exposed the lie and put the true path back on top for good (`0.40` vs. `0.90`).

And when the recursion unwinds from the leaves back to the root, each step XORs the front half with the back half (`u_front ^= u_back`). That is literally Part 3's `superset_xor` sweep running in reverse—so the winning path's array **already holds the decoded codeword corners in-place**, with no extra transform at the end.

## Does the tree beat soft parallel cubes?

**Naysayers:** Wait. What if we kept Part 2's parallel-cube voter, fed it soft confidences, and let *it* keep a list of the closest answers whenever a vote was close?

**Me:** I built that decoder too, in a separate branch (`soft-cube-list`), and raced them head-to-head on 2,000 noisy blocks per code at the same signal-to-noise ratio (Eb/N0 = 3 dB). Here are the word error rates (the fraction of blocks decoded wrong; lower is better):

| Code (n, k) | 2013 Hard Voter | Soft 1-Pass (L = 1) | Soft Parallel-Cube List (L = 8 / 32) | **Recursive Hypercube SCL (L = 8 / 32)** |
| :--- | :---: | :---: | :---: | :---: |
| **`(8, 4)`** *(3-cube)* | `11.3%` | `3.3%` | **`2.6% / 2.6%`** | **`2.6% / 2.6%`** |
| **`(16, 5)`** *(tesseract)* | `11.4%` | `4.8%` | **`1.5% / 1.5%`** | **`1.5% / 1.5%`** |
| **`(32, 16)`** *(5-cube)* | `20.3%` | `11.2%` | `4.4% / 2.9%` | **`1.1% / 1.1%`** |
| **`(64, 42)`** *(6-cube)* | `41.4%` | `30.5%` | `21.0% / 16.5%` | **`2.1% / 1.8%`** |
| **`(128, 64)`** *(7-cube)* | `73.9%` | `56.1%` | `40.4% / 34.4%` | **`0.6% / 0.1%`** |

On the 3-cube and the tesseract, the two list decoders tie down to the last decimal place (`2.6%` and `1.5%`). As the cube grows to 5, 6 and 7 dimensions, the recursive tree pulls away by more than **`300×`** at `(128, 64)` (`0.1%` vs. `34.4%`, and `73.9%` for the 2013 hard voter). That `0.1%` is only about 2 failures in 2,000 blocks, so treat the exact ratio as rough.

Why? On the 7-cube (`RM(3, 7)`), the first data layer has **35 secret corners** of weight 4. Level-by-level voting forces all 35 of them to guess before a single parity checkpoint is checked. In the recursive tree, those 35 secret corners are interleaved with **64 frozen parity checkpoints** (the last of them `1110000`), so bad branches get pruned immediately instead of compounding across 35 guesses.

And because the first child of every fork stays in-place in its parent's memory slot—copying only when a path genuinely splits in two—decoding a 128-bit block takes **`13.4 microseconds` at L = 8** and **`47.5 microseconds` at L = 32** on a single CPU core.

## A familiar tree in disguise

If you know modern coding theory, you have seen this recursion before under two names:

1. **Dumer–Shabunov recursive list decoding of Reed–Muller codes (2001–2006)**, which folds the Plotkin (u, u ⊕ v) construction down to single bits and keeps L paths at the leaves.
2. **Arıkan's polar codes (2009) and Tal–Vardy Successive Cancellation List (SCL) decoding (2011–2015)**, combined with **Balatsoukas-Stimming et al.'s min-sum LLR path metrics (2015)**.

What the hypercube adds is a single picture that ties them back to Reed's 1954 voter: Part 3's `superset_xor` sweep **is** the Plotkin/Arıkan butterfly, and a Reed–Muller code is simply the polar butterfly where every corner with at least m − r ones carries a secret and every corner with fewer ones is a frozen parity checkpoint.

That raises an obvious question: the tree always folds the cube along the same axes, in the same order. What if a few whispering corners happen to line up badly with those folds? A Reed–Muller code looks the same from every angle, so we can tilt the cube, decode it again, and keep the closest answer. That's Part 5.

## The code

`decode_soft` (L = 8) and `decode_soft_list` (any L) live in the [Rust port of ECC-HyperCube](https://github.com/btue113/ECC-HyperCube), sharing the same `superset_xor` butterfly as `encode` and the 2013 hard voter.

## References

1. Bui, T. (2026). Catching cheaters faster: three shortcuts on the hypercube (part 3). *Intuitive Information*.
2. Plotkin, M. (1960). Binary codes with specified minimum distances. *IRE Transactions on Information Theory*, 6(4), 445–450.
3. Dumer, I., & Shabunov, K. (2006). Soft-decision decoding of Reed–Muller codes: Recursive lists. *IEEE Transactions on Information Theory*, 52(3), 1260–1266.
4. Arıkan, E. (2009). Channel polarization: A method for constructing capacity-achieving codes for symmetric binary-input memoryless channels. *IEEE Transactions on Information Theory*, 55(7), 3051–3073.
5. Tal, I., & Vardy, A. (2015). List decoding of polar codes. *IEEE Transactions on Information Theory*, 61(5), 2213–2226.
6. Balatsoukas-Stimming, A., Parizi, M. B., & Burg, A. (2015). LLR-based successive cancellation list decoding of polar codes. *IEEE Transactions on Signal Processing*, 63(19), 5165–5179.
