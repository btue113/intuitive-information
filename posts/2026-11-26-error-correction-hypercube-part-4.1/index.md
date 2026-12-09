---
title: "Error correction on the hypercube (part 4.1): The geometry behind the lines, without finite fields"
date: 2026-11-26
draft: true
slug: error-correction-hypercube-part-4-1
part: 4.1
description: "Unfold the tesseract into a 4 × 4 square grid and its 15 lines become columns, rows, and three tilted slopes built by turning a triangle. No finite fields are needed to build the lines, prove the ring rule, get Part 1's Hamming cubes back, or see why the seed is a 6-point oval."
series: "Error correction on the hypercube"
tags: [error-correcting-codes, euclidean-geometry, majority-logic, cyclic-codes, hypercube]
---

[Part 4](/intuitive-information/error-correction-hypercube-part-4/) built a (15, 7) code from 15 tilted squares on the tesseract, generalised it to the 2*s*-cube, and leaned on finite fields or outside proofs in five places:

1. Why 4-corner squares are called **Euclidean lines**, and why the cube needs an **even** number of dimensions.
2. Why every fifth bead along the 15-bead ring XORs to `0000` (proved in Part 4 with GF(16) algebra).
3. Why Part 1's four 3D Hamming cubes stay even in every codeword.
4. What the 5-corner **seed** is geometrically, and why the minimum distance is *d* = *q* + 1 at every size *s*.
5. How the 15 line checks overlap, and where the count *k* = 4<sup>*s*</sup> − 3<sup>*s*</sup> comes from.

Every one of the first four has a short picture proof on the cube, with no finite fields at all, and the fifth has a clear geometric reason. This companion note puts them in one place.

## The plane folded into the cube

### Two axes make a 4 × 4 square grid

Why is a 4-corner tilted square called a **line**, and why "Euclidean geometry"? Because the 4-dimensional tesseract is also a **2-dimensional 4 × 4 square grid**, folded up.

Pick two directions from Part 4 whose non-zero steps do not overlap:

- **Across (*X*):** `0000`, `0001`, `0110`, `0111` (Part 4's direction at ring beads 0, 5, 10).
- **Down (*Y*):** `0000`, `0010`, `1100`, `1110` (Part 4's direction at ring beads 1, 6, 11).

Put corner *X* ⊕ *Y* in column *X* and row *Y*. Because the two directions share no step, every one of the 16 corners of the tesseract lands in **exact one cell** of the 4 × 4 square:

| *Y* ＼ *X* | `0000` | `0001` | `0110` | `0111` |
| --- | :---: | :---: | :---: | :---: |
| **`0000`** | `0000` | `0001` | `0110` | `0111` |
| **`0010`** | `0010` | `0011` | `0100` | `0101` |
| **`1100`** | `1100` | `1101` | `1010` | `1011` |
| **`1110`** | `1110` | `1111` | `1000` | `1001` |

Each axis is a 2-cube of its own: `0000` plus three non-zero steps whose XOR is `0000`. Number the four slots of each axis 0, 1, 2, 3, so XORing slot numbers matches XORing corners (`1 ⊕ 2 = 3`).

### Five slopes from turning a triangle

On ordinary graph paper, lines come in families of parallel lines: vertical columns *X* = *c*, horizontal rows *Y* = *c*, and sloped lines *Y* = *m* · *X* + *c*. We can do the exact same thing on the 4 × 4 grid, without field multiplication.

The three non-zero slots 1, 2, 3 of an axis form a symmetrical triangle (`1 ⊕ 2 = 3`, `2 ⊕ 3 = 1`, `3 ⊕ 1 = 2`). **Turn that triangle one notch:**

$$
R:\quad 0 \to 0,\qquad 1 \to 2 \to 3 \to 1.
$$

Turning a symmetrical triangle keeps XOR: *R*(*a* ⊕ *b*) = *R*(*a*) ⊕ *R*(*b*). Turning it twice gives *R*<sup>2</sup> (`1 → 3 → 2 → 1`), which keeps XOR too.

That gives **five families of four parallel lines** across the 4 × 4 grid:

1. **Columns:** *X* = *c*
2. **Rows:** *Y* = *c*
3. **Slope 1:** *Y* = *X* ⊕ *c*
4. **Slope *R*:** *Y* = *R*(*X*) ⊕ *c*
5. **Slope *R*<sup>2</sup>:** *Y* = *R*<sup>2</sup>(*X*) ⊕ *c*

![Five 4 × 4 grids showing the five parallel families of lines. Dashed grey marks the line through 0000 in each family; coloured lines mark the three parallel check lines, labelled with their exact line numbers from Part 4.](figures/grid_slopes.svg)

Look at the corner addresses in the figure: **those 15 coloured lines are Part 4's exact 15 lines.** Line 0 (`0001`, `0011`, `1101`, `1111`) is simply column 1 of the grid; line 4 (`0010`, `0011`, `0100`, `0101`) is row 1; lines 1, 2 and 3 are one line from each of the three tilted slopes.

Check the two rules a line code needs, using no field facts at all:

- **Every line is a tilted square.** Take any three cells (*X*<sub>1</sub>, *Y*<sub>1</sub>), (*X*<sub>2</sub>, *Y*<sub>2</sub>), (*X*<sub>3</sub>, *Y*<sub>3</sub>) on *Y* = *R*(*X*) ⊕ *c*. Because *R* keeps XOR and *c* ⊕ *c* ⊕ *c* = *c*, their XOR has row *R*(*X*<sub>1</sub> ⊕ *X*<sub>2</sub> ⊕ *X*<sub>3</sub>) ⊕ *c*, so the fourth corner lies on the same line.
- **Two lines of different slopes share exact one cell.** Moving between two cells on a non-vertical line changes *X* by some non-zero step Δ*X* in {1, 2, 3}. Across the four non-vertical slopes, the matching vertical steps Δ*Y* are `0`, Δ*X*, *R*(Δ*X*), and *R*<sup>2</sup>(Δ*X*) — zero plus 0, 1, and 2 notches around the `1 → 2 → 3` triangle. **All four values are different.** So two lines of different slopes can never share the step between two corners; they cross once, and never again.

Remove `0000` at the top-left corner. One line of each slope passes through `0000` (the *c* = 0 line, dashed in the figure). Dropping those 5 leaves **15 check lines**, and **4 through every remaining corner**.

*(Had we split each 4-bit address straight down the middle — first two bits for *X*, last two for *Y* — the same five formulas would give another 15-line (15, 7) code on the tesseract whose columns `01**`, `10**`, `11**` and rows `**01`, `**10`, `**11` are six straight squares plus nine tilted ones. Part 4's axes tilt the whole 4 × 4 grid inside the tesseract so that all 15 lines sit on one cyclic ring.)*

### Why the cube needs an even number of dimensions

Unfolding the cube into a grid also explains the dimension table in Part 4 without dividing \(2^m - 1\) by \(2^s - 1\):

- **Even cubes, *m* = 2*s*:** Split the 2*s* address bits into *s* bits across and *s* bits down. That is a ***q* × *q* square grid** (*q* = 2<sup>*s*</sup>): 4 × 4 on the 4-cube, 8 × 8 on the 6-cube, 16 × 16 on the 8-cube, 32 × 32 on the 10-cube. As soon as the *s*-cube has a single shift-and-XOR loop *R* through its *q* − 1 non-zero corners (for instance, 7 steps on the 3-cube), the slopes *X* = *c*, *Y* = *c*, and *Y* = *R*<sup>*k*</sup>(*X*) ⊕ *c* (*k* = 0 … *q* − 2) give all *q* + 1 families. Two powers *k*<sub>1</sub> ≠ *k*<sub>2</sub> land *k*<sub>1</sub> and *k*<sub>2</sub> beads ahead of Δ*X* on the (*q* − 1)-loop, so they never agree.
- **Odd cubes like the 5-cube and 7-cube:** 5 bits split into 2 + 3, a **4 × 8 rectangle**, not a square. Columns have 8 corners while rows have 4; no 1-to-1 diagonal slope can cross unequal sides.
- **Composite cubes like the 9-cube:** 9 = 3 + 3 + 3 folds into an **8 × 8 × 8 cube in 3D space**, where lines have 8 corners and fan out in 73 spatial directions instead of 9 planar slopes.

## Every fifth bead, without a field

Part 4 puts the 15 non-zero corners on a ring with one rule: shift the 4-bit address left, and if a `1` falls off, XOR in `0011`.

`0001` → `0010` → `0100` → `1000` → `0011` → `0110` → `1100` → `1011` → `0101` → `1010` → `0111` → `1110` → `1111` → `1101` → `1001` → `0001`.

In Part 4, proving that beads five apart XOR to the bead ten apart (`bead 0 ⊕ bead 5 = bead 10`) fell back on `(β + 1)(β² + β + 1) = 0` in GF(16). Here is why it holds straight from the cube and the ring.

### One step on the ring is a cube symmetry

Write a corner's 4 bits as (*b*<sub>3</sub>, *b*<sub>2</sub>, *b*<sub>1</sub>, *b*<sub>0</sub>). Shifting left and XORing `0011` when *b*<sub>3</sub> = 1 sends

$$
(b_3, b_2, b_1, b_0) \;\longmapsto\; (b_2,\; b_1,\; b_0 \oplus b_3,\; b_3).
$$

Geometrically, that is two moves on the tesseract: **cycle the four coordinate axes** (`0 → 1 → 2 → 3 → 0`), then **shear one axis into another** (`b₁ ^= b₃`). Both moves keep `0000` at `0000` and preserve XOR (*T*(*a* ⊕ *b*) = *T*(*a*) ⊕ *T*(*b*)), so stepping along the walk always maps tilted squares to tilted squares. Checking by hand takes 15 steps: the walk visits all 15 non-zero corners in one loop.

### Only `0000` stays put when the ring turns

Take the three corners at beads **0, 5 and 10** (`0001`, `0110`, `0111`), and call their XOR *s*:

$$
s = \text{bead } 0 \;\oplus\; \text{bead } 5 \;\oplus\; \text{bead } 10.
$$

![Left: the 15-bead ring with beads 0, 5, 10 joined as a blue triangle; dashed +5 arrows carry 0 to 5, 5 to 10, and 10 back to 0. Right: on the tesseract every ring corner moves 5 places ahead, leaving 0000 as the only fixed corner.](figures/ring_fixed_point.svg)

Now move every corner **5 steps forward** along the walk:

- Moving along the walk keeps XOR, so *s* moves to the XOR of the three moved corners.
- Bead 0 moves to bead 5, bead 5 moves to bead 10, and bead 10 wraps around the 15-bead ring to bead 0 — **the exact same three corners**, just in a new order.
- So **moving 5 steps forward leaves *s* in the exact same place.**

Which corners of the tesseract stay in the same place when you step 5 beads around the ring? None of the 15 corners on the ring: bead *i* moves to bead *i* + 5 (mod 15). **The only corner of the tesseract not on the ring is `0000`.**

So *s* must be `0000`:

$$
\text{bead } 0 \;\oplus\; \text{bead } 5 \;=\; \text{bead } 10.
$$

Shift that triple forward one bead at a time (`{1, 6, 11}`, `{2, 7, 12}`, `{3, 8, 13}`, `{4, 9, 14}`). Because one step keeps XOR, all five triples have the form *a*, *b*, *a* ⊕ *b*.

On the 4 × 4 grid above, stepping 1 bead along the ring turns the five slopes in a 5-cycle (`column → slope R² → slope R → slope 1 → row → column`): line 0 is a column, line 1 has slope *R*<sup>2</sup>, line 2 has slope *R*, line 3 has slope 1, line 4 is a row, and line 5 is the next column over. Five steps bring every slope back to itself while turning its three non-zero steps by *R*.

## Why Part 1's cubes come along for free

Part 4 states that Part 1's four 3D Hamming cubes (`1***`, `*1**`, `**1*`, `***1`) are still even in every codeword of the 15-line code, so the three codes on the tesseract nest cleanly:

$$
\text{2 parity layers }(15, 5) \;\subset\; \text{15 lines }(15, 7) \;\subset\; \text{Hamming }(15, 11).
$$

Look at the 4 × 4 grid to see why:

![Left: on the 4 × 4 grid, the top two rows are 0*** and the bottom two rows are 1***, tiled by row 2 (line 9) and row 3 (line 14). Right: the same two disjoint check lines tiling the outer 3D cube 1*** on the tesseract.](figures/cubes_from_lines.svg)

In our 4 × 4 grid, every corner in the top two rows starts with `0`, and every corner in the bottom two rows starts with `1`. So Part 1's 8-corner cube `1***` is simply **row 2 and row 3 laid side by side**:

- **line 9** (row 2): `1010`, `1011`, `1100`, `1101`
- **line 14** (row 3): `1000`, `1001`, `1110`, `1111`

They share no corner, and neither holds `0000`, so both are among the 15 even check lines. Even ⊕ even = even, so `1***` is even.

Rotating around the ring gives the other three Hamming cubes the same way — each is two parallel check lines side by side:

| Part 1 Hamming cube | Tiled by two parallel check lines | Slope on the 4 × 4 grid |
| --- | --- | --- |
| `1***` | line 9 ⊕ line 14 | two rows |
| `*1**` | line 8 ⊕ line 13 | two slope-1 lines |
| `**1*` | line 7 ⊕ line 12 | two slope-*R* lines |
| `***1` | line 0 ⊕ line 10 | two columns |

*(Why stepping the line numbers down by 1 walks `1***` → `*1**` → `**1*`, and stepping up from `1***` gives `***1`: one move on the ring shifts the 4-bit address left and puts the old top bit into the bottom bit.)*

**Why this works on every 2*s*-cube, without checking by hand:** Take any half-cube through `0…0`, such as `0***` on the tesseract. It holds 7 non-zero steps (`q²/2 − 1` in general) and is closed under XOR. A direction on the tesseract has 3 steps (*a*, *b*, *a* ⊕ *b*): if two of them lie inside `0***`, their XOR does too, so a direction holds either **all 3** of its steps in `0***` or **at most 1**. Five directions holding at most 1 each could cover at most 5 steps, short of 7 (`3 + 1 + 1 + 1 + 1 = 7`). So one direction *must* keep all its steps inside `0***`, and its parallel check lines slice the opposite half-cube `1***` into *q* / 2 disjoint even lines.

## The seed is an oval, and why *d* = *q* + 1

In Part 4, putting a single `1` on data corner `0101` (position 8) forced four parity `1`s (`0001`, `0011`, `1100`, `1011`), and every check line magically ended up holding **two** of those five `1`s or **none**. Part 4 also left unproved why longer codes in the family still have minimum distance exact *d* = *q* + 1.

Put the removed corner `0000` back beside those five corners and plot all **six** dots on the 4 × 4 grid:

![Left: on the 4 × 4 grid, 0000 and the five seed corners 0001, 0011, 0101, 1100, 1011 form a 6-dot oval; the five dashed lines through 0000 each hit exact one seed corner, and no line anywhere on the grid holds three dots. Right: erasing 0000 leaves the 5-corner seed on the tesseract.](figures/oval_seed.svg)

Look at those six dots (`0000` plus positions `0, 4, 6, 7, 8`):

- Their ring positions leave remainders `0, 4, 1, 2, 3` when divided by 5 — **exact one seed corner on each of the 5 lines through `0000`**.
- **No three of the six dots lie on any line** of the 4 × 4 grid, just like points on a circle in ordinary Euclidean geometry. Geometrically, a set of *q* + 2 dots on a *q* × *q* plane with no three on a line is called a **hyperoval** (an oval plus one extra "centre" dot that even-order planes allow).

### Why *q* + 2 dots with no three on a line always give a codeword of weight *q* + 1

Suppose you place ***q* + 2 dots** on the *q* × *q* grid — one of them on `(0, 0)` — so that **no three lie on a line**:

1. Pick *any* dot *P* of the *q* + 2. There are *q* + 1 other dots in the set, and *q* + 1 lines fanning out from *P* (one per slope), which together cover every other cell of the *q* × *q* grid once.
2. No line through *P* is allowed to hold two other dots (that would put three on a line).
3. Fitting *q* + 1 dots into *q* + 1 lines, at most one per line, leaves no slack: **every line through *P* holds exact one other dot.**
4. Therefore **every line of the entire *q* × *q* grid meets the *q* + 2 dots in either 0 dots or 2 dots** — never 1, never 3.

Now erase `(0, 0)`. None of the *q*<sup>2</sup> − 1 check lines passed through `(0, 0)` anyway, so every check line still meets the remaining ***q* + 1 corners** in **0 or 2 corners** — always even!

Because every *q* × *q* plane of even side *q* = 2<sup>*s*</sup> contains such ovals (a parabola *Y* = *sq*(*X*), which doubles bead steps around the (*q* − 1)-loop, together with its two tangent points, tilted off the boundary into the *q* × *q* grid), every code in the family has a codeword of weight *q* + 1. Combined with Part 4's lower bound (*q* fan lines around any `1` each need another `1`), the distance is **exact *d* = *q* + 1** for every *s*.

*(One detail when moving past the tesseract: on *s* = 2, the encoder's seed — the unique codeword with a single `1` at the lowest data slot `n − k` and `0`s above it — happens to be a 5-corner oval itself. From *s* = 3 (`n = 63`) up, the ovals still have weight *q* + 1 = 9, while the encoder's seed at slot 26 has weight 11. Neither needs field roots to find: setting slot `n − k` to `1` and slots above it to `0` forces the parity slots below, or equivalently top-down cancellation — Euclid's GCD — between the rotated line mask and the ring wrap-around finds the seed straight from `LINE`, which is what `EgCyclic::new` does.)*

## Why the line checks overlap, and where 4<sup>*s*</sup> − 3<sup>*s*</sup> comes from

### Five check lines cancel to nothing

Fifteen checks on 15 bits can leave 7 data bits only because **7 of the 15 checks follow from the other 8**.

Why must checks overlap on the grid? First, in every slope, the 4 parallel lines tile all 16 cells of the 4 × 4 square once, so XORing all 4 columns equals XORing all 4 rows (both XOR all 16 corners). Even among the 15 check lines that miss `0000`, pick **five check lines, one of each slope**, arranged around a closed pentagon:

- **line 0** (column): `0001`, `0011`, `1101`, `1111`
- **line 4** (row): `0010`, `0011`, `0100`, `0101`
- **line 13** (slope 1): `0100`, `0111`, `1101`, `1110`
- **line 12** (slope *R*): `0010`, `0111`, `1010`, `1111`
- **line 11** (slope *R*<sup>2</sup>): `0001`, `0101`, `1010`, `1110`

Count how many times each corner appears across those five lines: `0001`, `0010`, `0011`, `0100`, `0101`, `0111`, `1010`, `1101`, `1110`, and `1111` **each appear exact twice**, and the other five corners not at all! So XORing any four of those check lines forces the fifth to be even for free.

*(Five is also the fewest check lines that can cancel to nothing: if a group of check lines cancels every corner on some line *L*, each other line in the group crosses *L* in at most one corner, so cancelling all *q* corners of *L* takes at least *q* other lines — *q* + 1 lines in all.)*

### Where the 3<sup>*s*</sup> parity count comes from across scales

On the full *q* × *q* grid (with `0…0` kept in, so every one of the *q*(*q* + 1) lines is even), there are 4<sup>*s*</sup> cells, **3<sup>*s*</sup> independent parity checks**, and **4<sup>*s*</sup> − 3<sup>*s*</sup> data bits** (removing `0…0` drops the 1 overall-parity check, leaving 3<sup>*s*</sup> − 1 checks on 4<sup>*s*</sup> − 1 corners and the same *k* = 4<sup>*s*</sup> − 3<sup>*s*</sup> data bits).

Why does **3<sup>*s*</sup>** appear beside **4<sup>*s*</sup>**?

Start at ***s* = 1**: a single **2 × 2 square** (`4¹ = 4` corners, and 6 lines of 2 corners each — the 2 columns, 2 rows, and 2 diagonals). Requiring every pair of corners to be even forces all 4 corners to hold the same bit (`0000` or `1111`). Out of the **4** basic switch patterns on a 2 × 2 square — flat `(0, 0)`, column step `(1, 0)`, row step `(0, 1)`, and corner twist `(1, 1)` — **1 survives as data** and **the 3 non-zero patterns are locked by parity** (`4¹ − 3¹ = 1`).

Now grow the grid *s* times (`2 × 2` → `4 × 4` → `8 × 8` → …), pairing one bit scale of *X* with one bit scale of *Y* at each of the *s* levels:

- Each of the *s* scales has **4** (*X*, *Y*) bit pairings: `(0, 0)`, `(0, 1)`, `(1, 0)`, `(1, 1)` — giving **4<sup>*s*</sup>** patterns in all.
- When a pattern on the *q* × *q* grid is decomposed into the plane's wave basis (Kasami, Lin and Peterson [[3]](/intuitive-information/error-correction-hypercube-part-4/#ref-3)), a wave sums to `1` on the lines **if and only if every single one of the *s* scales picks one of the 3 non-zero pairings** (`(0, 1)`, `(1, 0)`, or `(1, 1)`).
- That locks **3 × 3 × … × 3 = 3<sup>*s*</sup>** parity patterns on the *q* × *q* grid (`9` on `4 × 4`, `27` on `8 × 8`, `81` on `16 × 16`), and leaves every pattern that has `(0, 0)` at **one or more** scales free to carry data: **4<sup>*s*</sup> − 3<sup>*s*</sup> data bits**.

*(One trap to avoid: the code itself is **not** a plain product of *s* copies of the 2 × 2 code. An untwisted product allows a 4-corner `2 × 2` box of `1`s, capping distance at 4. The tilted slopes *R*<sup>*k*</sup> couple the *s* bit scales together so that any non-zero codeword bends into at least *q* + 1 corners, while keeping the exact 3<sup>*s*</sup> parity count.)*

## Summary: where finite fields were hiding, and what replaces them

| Question in Part 4 | Field view (Appendix A) | Pure cube / grid view (this note) |
| --- | --- | --- |
| What are the lines, and why even *m* = 2*s*? | Lines *aX* + *bY* = 1 over GF(2<sup>*s*</sup>) | A *q* × *q* square grid; slopes *Y* = *R*<sup>*k*</sup>(*X*) ⊕ *c* from turning the *s*-cube's (*q* − 1)-loop |
| Why do beads *q* + 1 apart on the ring XOR to `0`? | β<sup>2</sup> + β + 1 = 0 in GF(16) | Moving 5 beads sends `{0, 5, 10}` to itself, so their XOR stays put; only `0000` stays put |
| Why are Part 1's Hamming cubes still even? | *g*(*x*) is a multiple of *x*<sup>4</sup> + *x* + 1 | One direction stays inside `0***`, so *q* / 2 parallel check lines tile `1***` cleanly |
| What is the 5-one seed, and why is *d* = *q* + 1? | Roots α and α<sup>3</sup> (BCH bound) | `0000` + the *q* + 1 ones form an oval (*q* + 2 dots, no 3 on a line), so every check line hits 0 or 2 |
| Why only 3<sup>*s*</sup> − 1 independent checks? | Polynomial degree / Lucas's theorem | Closed *(q + 1)*-gons of lines cancel; across *s* scales, parity locks the 3 non-zero (*X*, *Y*) pairs per scale |
