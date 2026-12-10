---
title: "Error correction on the hypercube (part 4): Euclidean geometry codes on the unfolded tesseract"
date: 2026-12-02
draft: false
slug: error-correction-hypercube-part-4
part: 4
description: "Parity layers come in big steps and give some voters more copies than they need. Unfold the tesseract into a 4×4 grid: its rows, its columns and three families of diagonals are 15 squares that meet at most once, so every corner gets 4 votes on its own bit. The grid shows where the data goes; a ring of 15 beads turns it into a program."
series: "Error correction on the hypercube"
tags: [error-correcting-codes, euclidean-geometry, majority-logic, cyclic-codes, hypercube]
---

## The problem: layers come in big steps

[Part 2](/intuitive-information/error-correction-hypercube-part-2/) fixes more flips by adding parity layers. On the tesseract the choice is:

| Parity layers | Code | Data bits | Flips fixed |
| --- | --- | --- | --- |
| 1 (Hamming) | (15, 11) | 11 | 1 |
| 2 | (15, 5) | 5 | 3 |

Layers have two problems:

- **The steps are too big.** Each layer roughly doubles the flips the code fixes, and nothing sits in between. The table has no code that fixes 2 flips.
- **The votes are uneven.** With 2 parity layers, the corners with three 1s poll 7 copies each, and 7 is exactly what 3 flips need. Then `1111` polls 15 single corners, though 7 would do. The heavier the layer, the more copies go unused, and the parity that pays for them could have been data.

Against hard flips this adds up. At length 255, three parity layers give (255, 163) and fix 7 flips. A BCH code of that length fixes 10 flips with 179 data bits.

The goal of this post is a code on the same cube that fixes both:

- **Smaller steps:** a code between the layers, starting with one that fixes 2 flips on the tesseract.
- **Equal votes:** every corner gets the same number of votes, and the votes are about that corner's own bit.

## Votes on a corner's own bit

### How Part 2 votes

Part 2's code with 2 parity layers has a rule and a decoder, and they use different groups:

![Three tesseracts. Left: the square 11**, the group of parity corner 1100. Middle: voter 1110 with its 7 parallel edges drawn thick; corner 0001 is on none of them. Right: voter 1111 with all 15 corners marked as its copies](figures/rm_voting.svg)

- **The rule** (left): the group of every parity corner is even. For the six parity corners with two 1s, the groups are the squares `11**`, `1*1*`, `1**1`, `*11*`, `*1*1` and `**11`.
- **The decoder** never polls those squares, and never votes on a bit. Each data corner is a voter with a **switch**, the XOR of the bits on its group, and it polls **parallel copies** of that group:
  - **Voter `1110`** (middle) polls the 7 edges that run along the last bit. The eighth edge, `0000`–`0001`, passes through the removed corner, so `0001` is not polled.
  - **Voter `1111`** (right) polls 15 single corners, after the first layer has voted and its answers are cancelled.

Two things about these pictures matter for this post:

- **What works: the copies share no corner.** A flip lands in at most one copy and spoils at most one vote. That is why the majority is right.
- **What is uneven: the number of copies depends on the voter.** `1110` gets 7 copies and `1111` gets 15. The votes are about switches, so the layers must vote in order, cancel, and rebuild before any bit is corrected.

This post turns the vote around. Part 2 uses groups that lie **side by side** and vote on a switch. The new code uses groups that all **pass through one corner** and vote on that corner's bit.

### What a vote on a bit needs

- **A check through a corner is a vote on its bit.** If a square holds an even number of 1s, the XOR of three of its corners says what the fourth holds.
- **Two votes must not share a second corner.** Then one flip somewhere else spoils at most one vote.
- **Every corner needs the same number of votes.** On the tesseract that number is at most 4: each vote uses up 3 other corners, and there are only 14.

So the task is about shapes, not about numbers:

> Find squares in the tesseract such that two of them share at most one corner, and every corner sits on 4 of them.

Squares that meet at most once behave like the lines of ordinary geometry. Call them **lines**.


## Unfold the tesseract into a grid

An address has four bits. Cut it in two halves:

- the **first two bits** pick a column,
- the **last two bits** pick a row.

That puts the 16 corners on a 4×4 grid. The removed corner `0000` sits at the bottom left.

![Left: the tesseract with the square 11** in blue and the square **11 in orange, meeting at 1111. Right: a 4×4 grid of the 16 addresses, where 11** is the right column and **11 is the top row](figures/unfold.svg)

Nothing was lost. The grid holds the same corners, and its rows and columns are squares of the tesseract:

- **A column is a straight square.** The right column is `11**`: the first two bits stay, the last two take every value.
- **A row is a straight square.** The top row is `**11`.

Rows and columns already behave like lines:

- two columns never meet, and two rows never meet;
- a row and a column meet in exactly one corner.

So `1111` has two votes: its column `11**` and its row `**11`. These are two of the six squares through `1111` that Part 2's rule names.

Two votes are not enough. One flip leaves one vote against one. The other straight squares can't help: `1*1*` also passes through `1111`, but it shares the corner `1110` with `11**`, so a flip at `1110` spoils both.

A grid has more than rows and columns. It has **diagonals**.

## The diagonals of the grid

### A square is a direction, shifted

Walk along a square from one of its corners. A **step** flips a fixed set of address bits; the step between two corners is their XOR. A square has three steps: *a*, *b* and both together, *a* ⊕ *b*. Call the three steps its **direction**.

- Every column has the direction `0001`, `0010`, `0011`: only the last half changes.
- Every row has the direction `0100`, `1000`, `1100`: only the first half changes.

Directions say how two squares meet:

- **Same direction:** the squares are parallel. They are the same square, or they share no corner.
- **No step in common:** the squares share at most one corner. If they shared two corners *x* and *y*, the step *x* ⊕ *y* would belong to both directions.

So the lines need **directions that have no step in common**. There are 15 steps, the 15 non-zero addresses, and a direction uses 3. At most 5 directions fit. Columns and rows are two of them. Three more are needed, made from the 9 steps that are left.

### Three rooks on a board

The 9 steps that are left change **both** halves. On the grid they are the 3×3 block away from the edges. Call it the **board**.

Which three steps of the board make a direction? The halves decide:

- **Three different halves always fit.** The non-zero halves are `01`, `10` and `11`, and the XOR of any two is the third.
- **A repeated half never fits.** If two steps have the same first half, their XOR has the first half `00`. That is a column step, and it is not on the board.

So three steps make a direction exactly when no two of them are in the same row or the same column of the board: **three rooks that can't attack each other.**

Three such sets must fill the board. Take the main diagonal of the board and its two shifted copies:

![The 4×4 grid read as steps. The left edge is blue (column steps), the bottom edge is orange (row steps), and the 3×3 board is filled with three colours, each colour once in every row and column](figures/steps.svg)

Every step now belongs to exactly one direction:

| Direction | Steps |
| --- | --- |
| Columns | `0001`, `0010`, `0011` |
| Rows | `0100`, `1000`, `1100` |
| Diagonals A | `0101`, `1010`, `1111` |
| Diagonals B | `0110`, `1011`, `1101` |
| Diagonals C | `0111`, `1001`, `1110` |

There is one other way to fill the board: the other diagonal and its shifted copies. It is the mirror image, and it works as well. There is no third way.

### Twenty squares, fifteen lines

Shift a direction to every corner and it gives 4 parallel squares, which hold all 16 corners between them.

![Five small 4×4 grids, one for each direction. In each grid the cells are coloured by the square they belong to: columns, rows, and three diagonal patterns in which each colour appears once in every row and every column](figures/families.svg)

The three diagonal grids are the pictures to look at. In each one, a colour appears once in every row and once in every column: **a diagonal square takes one corner from each row and one from each column.** Lay any two of the five grids over each other, and each colour of one meets each colour of the other in exactly one cell. That is "two lines share at most one corner", seen with the eye.

A diagonal square is a **tilted square** of the tesseract. In `0001`, `0110`, `1000`, `1111` no address bit stays fixed, but the fourth address is still the XOR of the other three, as in a straight square. The tesseract has 105 squares of this kind that miss `0000`, counting the 18 straight ones. The 15 lines are 6 straight squares and 9 tilted ones.

Now count:

- **15 lines.** Five directions give 20 squares. One square of each direction holds the removed corner `0000`, so it can't be a check. That leaves 15.
- **4 votes.** Every corner sits on one square of each direction: 5 squares. Exactly one of them holds `0000`. That leaves 4.

### The lines through any corner

The table of directions is the whole code. To find the lines through a corner, **add each direction to the corner**:

1. Take the corner.
2. For each of the 5 directions, XOR the corner with its three steps. The corner and the three results are the square of that direction through the corner.
3. Drop one square: the one whose direction has the corner itself as a step. A corner XOR itself is `0000`, so that square holds the removed corner.

The 4 squares that stay are the lines through the corner.

Take `0110`. It is a step of diagonals B, so that direction is the one to drop.

| Direction | Steps | `0110` ⊕ each step | Line through `0110` |
| --- | --- | --- | --- |
| Columns | `0001`, `0010`, `0011` | `0111`, `0100`, `0101` | column `01**` |
| Rows | `0100`, `1000`, `1100` | `0010`, `1110`, `1010` | row `**10` |
| Diagonals A | `0101`, `1010`, `1111` | `0011`, `1100`, `1001` | `0011`, `0110`, `1001`, `1100` |
| Diagonals C | `0111`, `1001`, `1110` | `0001`, `1111`, `1000` | `0001`, `0110`, `1000`, `1111` |
| Diagonals B | `0110`, `1011`, `1101` | `0000`, `1101`, `1011` | holds `0000`: not a check |

![Left: the tesseract with the four lines through 0110 in four colours. Right: the same four lines on the grid: its column, its row and two diagonals](figures/lines_through_0110.svg)

The rule gives two kinds of corner:

- **A block corner**, such as `0110` or `1111`, is a diagonal step. It keeps its column, its row and 2 diagonals.
- **An edge corner**, such as `0001`, is a column step or a row step. Its own column or row holds `0000` and drops out. It keeps 1 straight line and all 3 diagonals.

![Left: the tesseract with the four lines through the edge corner 0001. Right: the same four lines on the grid: its row and three diagonals](figures/lines_through_0001.svg)

Without XOR: find the corner in each of the five small grids above. The cells with its colour are its line in that direction. In one grid the corner is grey, and that square is the one to drop.

### The four lines through 1111

`1111` is a step of diagonals A, so that direction drops out:

- column `11**`: `1100`, `1101`, `1110`, `1111`
- row `**11`: `0011`, `0111`, `1011`, `1111`
- diagonal B: `0010`, `0100`, `1001`, `1111`
- diagonal C: `0001`, `0110`, `1000`, `1111`

![Left: the tesseract with four coloured squares that meet only at 1111. Right: the same four lines on the grid: the right column, the top row and two diagonal patterns](figures/lines_through_1111.svg)

They meet at `1111` and nowhere else, so they hold 12 other corners, each once. The two corners left over, `0101` and `1010`, are on the diagonal A through `1111`. That square holds `0000`, so it is not a check.

The straight squares gave `1111` two votes. The diagonals add the two that were missing.

## Where the data and the parity go

**The rule:** each of the 15 lines holds an even number of 1s.

Part 2's rule has the same form: a group must hold an even number of 1s. The new code does not change the kind of rule. It changes **which groups** the rule names:

| Code | Groups the rule names | Squares that end up even | Data bits |
| --- | --- | --- | --- |
| Part 2, 2 parity layers | 4 cubes and 6 straight squares | all 105 | 5 |
| This post | the 15 lines | those 15 only | 7 |

- **Part 2's rule asks for more than it names.** Making its 4 cubes and 6 straight squares even makes every one of the 105 squares even too ([proved below](#tilted-squares-are-even-in-part-2s-code)). The 15 lines are among them, so Part 2's codewords already pass the new rule.
- **The new rule asks for the 15 lines and stops.** The other 90 squares are free. `1*1*` is a straight square that is not a row or a column, and it is odd in half of the new codewords.
- **Fewer demands, more codewords.** The new code keeps all 32 of Part 2's codewords and adds 96 more: 128 in all, or 7 data bits.
- **The cubes come along.** Part 1's four cubes are still even in every new codeword, because each cube is two lines of the grid: `1***` is the columns `10**` and `11**`, `*1**` the columns `01**` and `11**`, `**1*` the rows `**10` and `**11`, and `***1` the rows `**01` and `**11`. Two even lines make an even cube.

The grid shows where those 7 data bits are: which corners are free and which are forced.

### The edges are row and column parity

Split the grid into the two **edges** that pass through `0000` and the 3×3 **block**.

- Each of the three upper rows is a line. It holds one edge corner and three block corners. So the edge corner is the XOR of the block corners in its row.
- Each of the three right columns is a line too. Its edge corner is the XOR of the block corners in its column.

**The 6 edge corners are parity.** This is the oldest picture in error correction: a block of bits with a parity bit at the end of every row and every column.

![The grid with the six edge corners marked P and arrows from each row and column of the block to its edge corner. The block is coloured in three triples, each colour once in every row and column](figures/block.svg)

### The diagonals cost two more

The block has 9 corners, and the diagonals do not leave all 9 free.

Look at one direction, diagonals A, and all 4 of its squares:

![Left: the tesseract with the three lines of diagonals A in three colours and the square through 0000 in grey. Right: the grid with the same colours; the grey cells are 0101, 1010 and 1111](figures/triple_a.svg)

1. **The 4 squares hold all 16 corners**, each corner once.
2. **One square holds `0000`** (grey). It is not a check. Its other three corners are `0101`, `1010`, `1111`: call them **triple A**.
3. **The other 3 squares are lines:**
   - `0001`, `0100`, `1011`, `1110`
   - `0010`, `0111`, `1000`, `1101`
   - `0011`, `0110`, `1001`, `1100`
4. **Each line holds an even number of 1s.** So the 12 coloured corners hold an even number of 1s between them.
5. **The word is those 12 corners and triple A.** So triple A is even when the whole word is even, and odd when the whole word is odd.

Diagonals B and C give the same for their triples. All three triples follow the whole word, so:

**the three triples are all even, or all odd.**

![Left: the tesseract with the three triples, each drawn as a square through the removed corner 0000. Right: the three triples on the grid, each colour once in every row and column of the block](figures/triples.svg)

That costs 2 block corners:

- **Triple A is free.** Whatever its three corners hold, that sets the parity.
- **One corner of triple B is forced:** it must make triple B agree with triple A.
- **One corner of triple C is forced:** it must make triple C agree with triple A.

This is all the diagonals ask ([checked below](#what-was-checked-by-computer)).

| Corners | Count | Role |
| --- | --- | --- |
| Edges | 6 | parity: one per row and one per column |
| Block | 2 | parity: make the three triples agree |
| Block | 7 | **data** |

The code sends 7 data bits in 15.

### The same layers as Parts 1 and 2

Which 2 block corners are parity? Take `0110` and `1001`: one from triple B and one from triple C. Then the corners sort by the number of 1s in their address, as in the earlier parts:

- **parity:** the four corners with one 1, and `0011`, `1100`, `0110`, `1001`;
- **data:** `1111`, the four corners with three 1s, and `0101`, `1010`.

![Three 4×4 grids with data corners in blue and parity corners in yellow: Part 1 with 4 parity corners, this post with 8, and Part 2 with 10](figures/data_parity.svg)

The new code sits between the two old ones:

- Part 1's parity corners are still parity. Part 2's data corners are still data.
- Of the six corners with two 1s, four become parity and two stay data.
- The codes are nested the same way: every codeword of Part 2 passes all 15 lines, and every word that passes all 15 lines is a Hamming codeword.

### Encoding: complete one line at a time

Put the data on its 7 corners. Then find a line with three known corners and fill in the fourth, so that the line is even. Repeat.

### Why the steps come in this order

A line can be completed only when **three of its four corners are known**. At the start only the 7 data corners are known, so the order is decided by which lines are ready.

Look at what each kind of line holds:

- **A row or a column** holds 1 edge corner and 3 block corners.
- **A diagonal** holds 2 edge corners and 2 block corners.

The block has two holes, the parity corners `0110` and `1001`. That gives three rounds:

1. **The row and the column without a hole.** Only column `11**` and row `**11` miss both holes. Their three block corners are data, so they are ready at once. They fill `1100` and `0011`.
2. **The diagonals through `1100` and `0011`.** A diagonal needs one edge corner before it can give the other. Now two edge corners are known. Each of them sits on two diagonals that miss the holes, and each such diagonal fills one more edge corner: `0001`, `0010`, `1000`, `0100`.
3. **The rows with a hole.** Row `**10` holds the hole `0110`, and row `**01` holds the hole `1001`. Their edge corners are known now, so the hole is the only corner missing.

No other order can start. Before round 1, every diagonal misses two corners, and every other row and column misses two as well: its edge corner and its hole.

The example uses data `0`, `0`, `1`, `1`, `0`, `0`, `1` on `0101`, `1010`, `0111`, `1011`, `1101`, `1110`, `1111`.

| Round | Step | Line | Known corners | Corner filled |
| --- | --- | --- | --- | --- |
| 1 | 1 | column `11**` | `1101`, `1110`, `1111` = 0, 0, 1 | `1100` = 1 |
| 1 | 2 | row `**11` | `0111`, `1011`, `1111` = 1, 1, 1 | `0011` = 1 |
| 2 | 3 | diagonal B through `1100` | `0111`, `1010`, `1100` = 1, 0, 1 | `0001` = 0 |
| 2 | 4 | diagonal C through `1100` | `0101`, `1011`, `1100` = 0, 1, 1 | `0010` = 0 |
| 2 | 5 | diagonal B through `0011` | `0011`, `0101`, `1110` = 1, 0, 0 | `1000` = 1 |
| 2 | 6 | diagonal C through `0011` | `0011`, `1010`, `1101` = 1, 0, 0 | `0100` = 1 |
| 3 | 7 | row `**10` | `0010`, `1010`, `1110` = 0, 0, 0 | `0110` = 0 |
| 3 | 8 | row `**01` | `0001`, `0101`, `1101` = 0, 0, 0 | `1001` = 0 |

Each small grid below is one step. The coloured cells are the line of that step, in the colour of its direction. The cell with the dark border is the corner it fills.

![Eight small grids, one for each encoding step. Each shows the bits known so far, the line used in the colour of its direction, and the corner that the step fills with a dark border](figures/encode_steps.svg)

The diagonals A are not used. The diagonal A through `1100` and `0011` holds both holes, so it is never ready before the end.

The finished codeword:

![The grid with the bit of every corner for this codeword. Data corners are blue; each yellow parity corner shows the step that filled it](figures/encode.svg)

Eight lines fill the eight parity corners. The other seven lines come out even without more work: each of them is an XOR of the eight. Those seven are the two columns with a hole, and five diagonals.

The three triples agree, as they must:

| Triple | Bits | Number of 1s |
| --- | --- | --- |
| A: `0101`, `1010`, `1111` | 0, 0, 1 | 1, odd |
| B: `0110`, `1011`, `1101` | 0, 1, 0 | 1, odd |
| C: `0111`, `1001`, `1110` | 1, 0, 0 | 1, odd |
| Whole word | | 7, odd |

## Decoding by counting failing lines

Take the codeword above and flip two corners: `1110` and `0011`.

### Step 1: count the failing lines through every corner

Check all 15 lines. Six fail. Then give every corner its **fail count**: how many of its 4 lines fail.

![Two grids with a fail count in every cell. Left: 1110 and 0011 count 3 and every other corner counts 2 or fewer. Right: after 0011 is flipped back, 1110 counts 4 and every other corner counts 1 or 0](figures/two_flips.svg)

The two flipped corners count 3. Every other corner counts 2 or fewer.

Why 3 and not 4: `1110` and `0011` happen to share a line, a diagonal B. That line holds two flips, so it stays even and passes. The other 3 lines through each of them hold one flip, and fail.

### Step 2: flip the worst corner, and count again

A corner with 3 or more failing lines out of 4 has a majority against it. Flip the corner with the highest count; on a tie, either will do. Here `0011` goes first.

After that flip only `1110` is wrong. All 4 of its lines fail, and every other corner counts 1 or 0. Flip `1110`, and every line passes: the word is a codeword again.

The same three states on the tesseract:

![Three tesseracts with a fail count on every corner: the received word, the word after flipping 0011 back, and the word after flipping 1110 back](figures/two_flips_tesseract.svg)

### In general

- Every corner sits on *q* lines that share no other corner. On the tesseract *q* = 4.
- With at most *q*/2 flips, every flipped corner has at least *q*/2 + 1 failing lines, and every other corner has at most *q*/2 ([proved below](#the-worst-corner-is-a-flipped-corner)).
- So the corner with the highest count is always a flipped one. Flip it, count again, and repeat until every line passes.

The code sends 7 data bits in 15 and fixes 2 flips: the code that was missing from the table at the top.

| Code | Data bits | *d* | Flips fixed |
| --- | --- | --- | --- |
| 1 parity layer (Hamming) | 11 | 3 | 1 |
| **15 lines** | **7** | **5** | **2** |
| 2 parity layers | 5 | 7 | 3 |

## From the grid to a program: the ring

Everything so far can be done by hand on the grid. A program could do the same with a table of the 15 lines. For long blocks that table is large: the code of length 4095 has 4095 lines of 64 corners each.

A ring removes the table. On a ring, **every line is one pattern, rotated.**

### One move around the ring

Put the 15 corners on a ring. Start at `0001` and keep moving on. One **move** changes the two halves of the address:

- the new first half is the XOR of the two old halves;
- the new last half is the old first half, **turned**: `01` → `10` → `11` → `01`, and `00` stays `00`.

From `0001`: the halves are `00` and `01`. Their XOR is `01`, and `00` turned is `00`. The next corner is `0100`. From `0100`: the XOR is `01`, and `01` turned is `10`. The next corner is `0110`.

`0001` → `0100` → `0110` → `1110` → `0101` → `0010` → `1000` → `1011` → `0111` → `1010` → `0011` → `1100` → `1101` → `1001` → `1111` → back to `0001`.

The walk visits every corner once. Number the positions 0 to 14 along it.

The move is the usual "shift, and XOR on overflow" of a cyclic code, written for the halves of the grid ([Appendix A](#appendix-a-the-field-behind-the-grid)). On the tesseract the turn is small enough to do by eye. On a larger cube the turn is a multiplication of the half by a fixed number.

A move has one property that matters: **it keeps XOR.** If *a* ⊕ *b* = *c*, the three corners after one move still satisfy it. XOR of halves keeps XOR, and so does turning: `01` ⊕ `10` = `11`, and after a turn `10` ⊕ `11` = `01`.

### Every fifth bead is a direction

Colour each bead by the direction its address belongs to, as a step:

![Left: a ring of 15 numbered beads in five colours, where beads five apart share a colour. Right: the grid with the same five colours and the ring position of every corner](figures/directions.svg)

Beads 5 apart have the same colour. One move sends every direction to the next one:

columns → rows → diagonals B → diagonals C → diagonals A → columns.

So a move sends a square to a square. It keeps XOR, so the three steps of the square stay a triple of the form *a*, *b*, *a* ⊕ *b*, and that triple is the next direction. A move never produces `0000`, so it sends a line to a line.

### One line, rotated

Take the row `**01`: the corners `0001`, `0101`, `1001`, `1101`. On the ring they sit at positions **0, 4, 12, 13**. Call it line 0.

Move every corner of line 0 on by one bead. The result is a line again: `0100`, `0010`, `1111`, `1001`, the diagonal B through `1111`, at positions 1, 5, 13, 14.

![Two rings of 15 numbered beads with the corner stored at each. On the left, line 0 marks positions 0, 4, 12 and 13; on the right, line 1 marks positions 1, 5, 13 and 14](figures/ring.svg)

Fifteen moves give 15 different lines, and there are only 15. So **every line is the pattern 0, 4, 12, 13, rotated.**

![The 15 lines of the tesseract, each drawn on its own small tesseract in the colour of its direction and numbered by its rotation](figures/all_lines.svg)

The pattern shows the directions too. Going around the ring, the gaps between the beads 0, 4, 12, 13 are 1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 13, 14: every gap except 5 and 10, and none twice.

- **No gap of 5 or 10.** Beads that far apart belong to one direction. The square through them is the one that holds `0000`, which is not a check.
- **No gap twice.** That is another way to see that two lines can't share two corners, [proved below](#two-lines-share-at-most-one-corner).

For `1111` at position 14, the beads 5 and 10 further on are positions 4 and 9: the corners `0101` and `1010` that were left over above.

A code whose checks are one pattern rotated is a **cyclic code**. The decoder never needs a table of lines: it needs 4 numbers. For (4095, 3367) it needs 64.

### Data on seven beads in a row

The grid put the data on 7 corners of the block. A program can choose differently, because **any 7 corners that fix the other 8 will do**: the 128 codewords stay the same, and only the corners that are read as data change.

The program puts the data on **7 beads in a row**, positions 8 to 14. Then encoding needs no lines at all, only one codeword, shifted (see [the code](#the-code)).

| | Data corners | Encoder |
| --- | --- | --- |
| The grid | `0101`, `1010`, `0111`, `1011`, `1101`, `1110`, `1111` | completes 8 lines |
| The ring | positions 8–14: `0111`, `1010`, `0011`, `1100`, `1101`, `1001`, `1111` | shifts one codeword |

The two do not agree, and they can't: no ring that rotates lines onto lines has the grid's 7 data corners in a row.

The example codeword is the same word in both. The grid reads its data as `0011001`. The ring reads the data `1011001` at positions 8 to 14, and the whole word along the ring is `010000111011001`.

## The code

`encode` puts the data on positions 8 to 14 of the ring and works out the parity on positions 0 to 7. `decode` is the flip-the-worst loop from [above](#decoding-by-counting-failing-lines), with ring positions in place of corners: positions 3 and 10 hold the corners `1110` and `0011`.

`SEED` is the codeword with a 1 on position 8 and 0 on positions 9 to 14. There is only one, because the data positions fix the rest. Completing lines one at a time, as on the grid, puts its other 1s on positions 0, 4, 6 and 7, and every line holds two of its five 1s or none. Rotated up so that its top 1 lands on a data position, it clears that position and touches only the positions below. For longer codes the crate computes its seed from `LINE`.

```rust
/// The 15 corners sit on a ring: position i holds the i-th corner of the walk.
const N: usize = 15;
/// Line l holds the positions l, l + 4, l + 12 and l + 13, counted around the ring.
const LINE: [usize; 4] = [0, 4, 12, 13];
/// The codeword with a 1 on position 8 and 0 on 9..15: its 1s are at 0, 4, 6, 7 and 8.
const SEED: [bool; 9] = [true, false, false, false, true, false, true, true, true];

/// Data goes on positions 8..15; positions 0..8 are parity.
///
/// Example, data 1011001:
///   out: [0, 1, 0, 0, 0, 0, 1, 1,   1, 0, 1, 1, 0, 0, 1]
fn encode(data: &[bool; 7]) -> [bool; N] {
    let mut rest = [false; N];
    rest[8..].copy_from_slice(data);
    // clear positions 14 down to 8 with rotated copies of SEED;
    // what is left on positions 0..8 is the parity
    for top in (8..N).rev() {
        if rest[top] {
            for (j, &bit) in SEED.iter().enumerate() {
                rest[top - 8 + j] ^= bit;
            }
        }
    }
    let mut word = rest;
    word[8..].copy_from_slice(data);
    word
}

/// failing[l] is true when line l holds an odd number of 1s.
fn failing_lines(word: &[bool; N]) -> [bool; N] {
    std::array::from_fn(|l| LINE.iter().fold(false, |odd, d| odd ^ word[(l + d) % N]))
}

/// How many of the 4 lines through position c fail.
fn fail_count(failing: &[bool; N], c: usize) -> usize {
    LINE.iter().filter(|&&d| failing[(c + N - d) % N]).count()
}

/// Corrects up to 2 flips. Returns false when it gives up.
///
/// Example, the codeword above with positions 3 and 10 flipped:
///   in:   [0, 1, 0, 1, 0, 0, 1, 1,   1, 0, 0, 1, 0, 0, 1]
///   fail counts: positions 3 and 10 have 3, every other has 2 or fewer
///   out:  [0, 1, 0, 0, 0, 0, 1, 1,   1, 0, 1, 1, 0, 0, 1], true
fn decode(word: &mut [bool; N]) -> bool {
    for _ in 0..=4 {
        let failing = failing_lines(word);
        if !failing.contains(&true) {
            return true; // every line is even: a codeword
        }
        // the corner with the most failing lines; ties go to the highest position
        let worst = (0..N).max_by_key(|&c| fail_count(&failing, c)).unwrap();
        if fail_count(&failing, worst) < 3 {
            return false; // no corner has a majority of failing lines
        }
        word[worst] ^= true;
    }
    false // more than 4 flips: too far from the received word
}
```

`encode` works because rotating a codeword gives a codeword (a rotation moves every line onto another line), and the XOR of codewords is a codeword. So XORing in rotated copies of `SEED` never leaves the code. Each copy clears one data position, and what remains differs from the data only on the parity positions.

Run on all 128 codewords with every pattern of one or two flips, `decode` returns the codeword every time, and `encode` gives the same words as the crate's `EgCyclic::new(2)`.

### Every corner at once

[Part 3](/intuitive-information/error-correction-hypercube-part-3/) packed 64 corners into a `u64` because every copy of a group was the same bit pattern, shifted. Here every line is the same pattern, rotated, so the whole word can be checked with four rotations:

```rust
/// Rotates a 15-bit word by `by` positions around the ring.
fn rotl(x: u16, by: usize) -> u16 {
    ((x << by) | (x >> (N - by))) & 0x7fff
}

/// Position i at bit i. Bit l of the result is set when line l fails.
fn failing_lines_packed(word: u16) -> u16 {
    LINE.iter().fold(0, |f, &d| f ^ rotl(word, (N - d) % N))
}

/// Bit c is set when 3 or more of the 4 lines through position c fail.
fn majority_packed(failing: u16) -> u16 {
    let [a, b, c, d] = LINE.map(|d| rotl(failing, d));
    (a & b & c) | (a & b & d) | (a & c & d) | (b & c & d)
}
```

With one or two flips, `majority_packed` returns exactly the flipped positions, so one pass repairs the block with no loop over corners.

The crate does the same on words of 255 to 4095 bits. Instead of a table of lines, it stores only the *q* rotations of the base line, in each direction: 64 bytes at length 255, 256 bytes at 4095.

With 16 to 64 lines per corner, a formula like `majority_packed` no longer fits. The crate keeps the counts in binary instead, spread over a few words: one word holds the 1s digit of 64 corners' counts, the next word the 2s digit, and so on. Adding one rotated copy of the failing lines is binary addition done with XOR and AND on those words, and comparing every count with a threshold takes a few more. Each operation handles 64 corners.

It decodes in three stages:

1. **Clean blocks stop at once.** If no line fails, there is nothing to do.
2. **A few passes over the whole word.** Count the failing lines of every corner at once and flip every corner above a threshold. The threshold starts high (3/4 of the lines) and comes down to a bare majority, so the first passes only flip corners that are almost certainly wrong. Lowering the threshold when decoding stalls is from Kou, Lin and Fossorier [[4]](#ref-4); the crate runs each pass on 64 corners at a time.
3. **Peeling for the hard blocks.** If the passes do not reach a codeword, go back to the received word and flip the worst corner one at a time, as `decode` does above.

## From the tesseract to longer blocks

### The family

The same construction works on the 2*s*-cube for every *s* ≥ 2. The first *s* address bits pick the column and the last *s* bits pick the row, on a grid of *q* × *q* corners with *q* = 2<sup>*s*</sup>. The lines are the rows, the columns and *q* − 1 families of diagonals. A line is a subcube with *q* corners, every corner sits on *q* lines, and two lines share at most one corner. All the lines are still one pattern of *q* positions, rotated around a ring of 4<sup>*s*</sup> − 1.

| *s* | Cube | Code (*n*, *k*) | Rate | Votes per corner | Flips guaranteed |
| --- | --- | --- | --- | --- | --- |
| 2 | 4-cube | (15, 7) | 0.47 | 4 | 2 |
| 3 | 6-cube | (63, 37) | 0.59 | 8 | 4 |
| 4 | 8-cube | (255, 175) | 0.69 | 16 | 8 |
| 5 | 10-cube | (1023, 781) | 0.76 | 32 | 16 |
| 6 | 12-cube | (4095, 3367) | 0.82 | 64 | 32 |

Here *n* = 4<sup>*s*</sup> − 1 and *k* = 4<sup>*s*</sup> − 3<sup>*s*</sup>. At length 255 the lines give (255, 175) with 8 flips guaranteed, against Part 2's (255, 163) with 7: more data and more flips.

### What changes on larger cubes

A script builds the grid, the lines and the ring for *s* = 2 to 6 and checks them. On all five cubes:

- the rows, the columns and the diagonals use every step once, two lines share at most one corner, and every corner sits on *q* lines;
- the move walks through every corner and keeps XOR, every (*q* + 1)-th bead is a direction, and every line is one pattern rotated, with no gap twice;
- the edge corners are the parity of a row or a column of the block;
- the code has 4<sup>*s*</sup> − 3<sup>*s*</sup> data bits.

Three things in this post are special to the tesseract:

- **Three rooks are not enough.** A direction still takes one step from every row and every column of the board. It must also be closed under XOR: the XOR of two of its steps is another of its steps. On the tesseract every set of rooks is closed. On the 6-cube, 168 of the 5040 sets are.
- **The turn needs a choice.** The turn becomes "multiply the half by a fixed number *w*", and only some *w* give a ring through every corner. On the 6-cube, 3 of the 7 values do.
- **The diagonals cost more than the parity of their sets.** Every set through 0…0 still has the parity of the whole word. That gives *q* − 2 conditions on the block, and the block needs more:

| Cube | Edge parity | Block parity | From the parity of the sets |
| --- | --- | --- | --- |
| 4-cube | 6 | 2 | 2 |
| 6-cube | 14 | 12 | 6 |
| 8-cube | 30 | 50 | 14 |
| 10-cube | 62 | 180 | 30 |
| 12-cube | 126 | 602 | 62 |

The line encoder still works past the tesseract: on the 6-cube, completing one line at a time fills all 63 corners from data on the block.

### Why the cube needs an even number of dimensions

On the *m*-cube, a line with 2<sup>*s*</sup> corners has a direction of 2<sup>*s*</sup> − 1 steps. The construction needs the 2<sup>*m*</sup> − 1 non-zero addresses split into such directions with nothing left over, so 2<sup>*s*</sup> − 1 must divide 2<sup>*m*</sup> − 1. That happens only when *s* divides *m*.

| Cube | Non-zero addresses | Split into directions | Lines |
| --- | --- | --- | --- |
| 4-cube | 15 | 5 × 3 | every 5th bead; 4 votes |
| 6-cube | 63 | 9 × 7 | every 9th bead; 8 votes |
| 8-cube | 255 | 17 × 15 | every 17th bead; 16 votes |
| 5-cube | 31 | none: 31 is prime | — |
| 7-cube | 127 | none: 127 is prime | — |
| 9-cube | 511 | 73 × 7 | every 73rd bead; 72 votes |

- **Even cubes, *m* = 2*s*.** There are 2<sup>*s*</sup> + 1 directions, one for every (2<sup>*s*</sup> + 1)-th bead, and each corner gets 2<sup>*s*</sup> votes. This is the family in the table above.
- **The 5-cube and the 7-cube.** No split exists. Rotated patterns can still be tried one by one, and a search over all of them finds nothing useful: on the 5-cube every pattern whose rotations meet at most once gives back Part 2's (31, 6) code, and on the 7-cube no pattern of 8 corners has rotations that meet at most once.
- **The 9-cube.** 9 = 3 × 3, so lines of 8 corners work, with 73 directions. The code is (511, 139) with 72 votes per corner. Many votes cost many data bits: this is a cube of side 8 in three dimensions, where the even cubes are squares in two.

An odd cube can still borrow from the next even one. The 7-cube is the half of the 8-cube whose addresses start with 0. Keep only the codewords of (255, 175) that are 0 on the other half: every line is still a line, cut to the half, and the result is a (127, 55) code with 16 votes per corner. The 5-cube gets (31, 9) with 8 votes the same way. The half is not a ring of its own, so the decoder works on the ring of the larger cube.

These are the **Euclidean geometry codes** EG(2, 2<sup>*s*</sup>) (Rudolph [[1]](#ref-1); Weldon [[2]](#ref-2), 1966–1967). In the crate they are `EgCyclic::new(s)`.

## More flips than the guarantee

Two flips are all the tesseract guarantees. With three, the highest count can point at the wrong corner.

Here it does not. Flip `1110`, `1000` and `0011`:

![Three tesseracts with fail counts for three flips: the received word, then after each of the first two corrections](figures/three_flips.svg)

Eight corners now count 3 or more, so "flip everything with a majority" would wreck the word. But the three flipped corners count 4 and the others at most 3. Flipping only the worst and counting again fixes `0011`, then `1000`, then `1110`.

This flip-the-worst loop is **peeling**. On the tesseract it is mostly luck. Of the 455 ways to flip 3 corners, the decoder above repairs 119, gives up on 48, and lands on a different codeword for 288. Distance 5 allows nothing better: three flips are often closer to another codeword.

On longer blocks the picture changes. Each corner has 16 or 32 votes, and a random pattern rarely lines up badly.

### Which decoder the numbers use

The charts below and in the [next section](#measured-speeds-and-error-rates) do not measure the decoder these codes were born with. Rudolph's and Weldon's decoder counts once and flips every corner with a majority of failing lines. That decoder fixes *q*/2 flips and, past that, almost nothing. Its guarantee is smaller than that of a BCH code of the same rate, so on its own the code loses to BCH at every length.

What wins is peeling, from Kou, Lin and Fossorier [[4]](#ref-4): flip only the worst corner and count again. Their paper compares its decoders with the Shannon limit and with other LDPC codes, not with BCH; the comparison with BCH here is the crate's. A small simulation runs both decoders, and two in between, on the same random flips. The table gives the share of blocks that came back as the sent codeword:

| Block | Flips | Count once, flip all | Repeat that | Peel | Crate's `EgCyclic` |
| --- | --- | --- | --- | --- | --- |
| *n* = 255, guarantee 8 | 9 | 0% | 37% | 99.9% | 99.9% |
| | 10 | 0% | 36% | 99.2% | 99.2% |
| | 12 | 0% | 0.03% | 71% | 74% |
| *n* = 1023, guarantee 16 | 17 | 3% | 100% | 100% | 100% |
| | 22 | 0% | 10% | 100% | 100% |
| | 26 | 0% | 0% | 98.6% | 99.2% |

*20,000 random patterns per row at n = 255 and 5,000 at n = 1023. BCH of the same rate fixes 10 or 11 flips at 255, and 24 or 25 at 1023.*

The crate adds speed, not repairs. It runs on [Part 3](/intuitive-information/error-correction-hypercube-part-3/)'s packed words, 64 corners per instruction, and first tries passes over the whole word: flip every corner above a high threshold at once, then lower the threshold step by step. If that ends on a codeword, it is done. If not, it goes back to the received word and peels. The passes add a few repaired blocks (the last two columns), but their job is speed.

So the comparisons with BCH are for this decoder: the lines of the 1960s with the peeling of 2001, in Part 3's packed words.

### Past the guarantee with that decoder

![Two charts of blocks corrected against the number of flips. At n = 255 EgCyclic corrects everything up to 8 flips, 99% at 10, 95% at 11, 74% at 12. At n = 1023 it corrects everything measured up to 22 flips and 99% at 26, while the equal-rate BCH codes stop at 24 and 25](figures/beyond_guarantee.svg)

*Random flip patterns decoded by the crate's `EgCyclic`: 20,000 per point at n = 255, 5,000 at n = 1023. A BCH decoder fixes every pattern up to its limit and none past it.*

- **At 1023** the guarantee is 16 flips, but all 5,000 random patterns of 22 flips were repaired, and 99% of those with 26. The BCH codes of the same rate stop dead at 24 and 25.
- **At 255** the guarantee is 8. The decoder repairs 99% of patterns with 10 flips and 74% with 12, where BCH fixes all of 10 or 11 and none of 12.

So the guarantee is smaller than BCH's, and the code still fails less often, because it fails gradually instead of all at once.

**Knowing when it failed.** Past the guarantee the loop can also wander to a different codeword. But peeling stops, and reports a failure, when no corner has a majority of failing lines. At 1023 that catches almost every failure: in the measurement above, of 5,000 blocks with 28 flips, 484 came back marked as failed and 1 came back as a wrong codeword.

## Measured speeds and error rates

The crate's [results page](https://github.com/btue113/ECC-HyperCube/blob/main/docs/RESULTS.md) compares `EgCyclic` with BCH codes of the same rate on random flips, with the Linux kernel's `lib/bch.c` as the BCH decoder. `EgCyclic` here is the peeling decoder [described above](#which-decoder-the-numbers-use), not the count-once decoder of the 1960s, which loses to BCH:

![Word error rate and single-thread decode time against bit flip rate for EgCyclic and equal-rate BCH codes at n = 255, 1023 and 4095](figures/eg_overview.svg)

- **Fewer failed blocks:** 1.5–2× lower word error rate than equal-rate BCH at *n* = 255, and 3.5–24× lower at 1023 and 4095.
- **Faster on noisy blocks:** 1.2–2.6× faster than the kernel's decoder, with 64 to 256 bytes of tables. At *n* = 4095 above 1.25% flips, more blocks fall back to peeling one corner at a time, and the kernel's decoder is faster.
- **Where BCH wins:** the kernel's decoder is faster on a block with no flips. At *n* = 255 a slightly lower-rate BCH code has the lower error rate below about one failed block in a million, because its guarantee is larger. The lines also give only one rate per length.

## Why it works

### Tilted squares are even in Part 2's code

The claim: in a codeword with 2 parity layers, every tilted square that misses `0000` holds an even number of 1s.

**A square is a corner and two steps**, as [above](#a-square-is-a-direction-shifted): start at a corner and take the first step, the second step, or both. The square is straight when each step flips one bit. It is tilted when a step flips several bits at once: a **diagonal step**.

Take the tilted square `0001`, `0011`, `1101`, `1111`, starting from `1111`:

- one step flips bit 3: `1111` → `1101`;
- the other flips bits 1 and 2 together: `1111` → `0011`, and `1101` → `0001`.

**A diagonal step is two shorter steps.** Flipping bits 1 and 2 is flipping bit 2, then bit 1: `1111` → `1011` → `0011`. Stop halfway, and the side `1111`, `1101` has moved to a middle pair, `1011`, `1001`. That makes two squares:

- the side and the middle: `1111`, `1101`, `1011`, `1001`, the straight square `1**1`;
- the middle and the far side: `1011`, `1001`, `0011`, `0001`, the straight square `*0*1`.

XOR the two squares and the middle pair cancels. What is left is the side and the far side: the tilted square.

![Two tesseracts. Left: the straight squares 1**1 and *0*1 share the middle pair 1001 and 1011. Right: the four corners that are left, 0001, 0011, 1101 and 1111, form a tilted square](figures/glue.svg)

Both straight squares are even, so the tilted square is even: even ⊕ even = even.

**The same works for any tilted square.** Take a diagonal step and split it into two shorter steps. The square becomes the XOR of two squares that share the middle pair, and each of the two has a shorter diagonal, or none. Split again until every step flips a single bit. Then every piece is straight, Part 2 proved that straight squares that miss `0000` are even, and so the tilted square is even.

Two details keep the pieces valid:

- **The pieces must miss `0000`.** The side and the far side belong to the square, which misses it. If the middle pair holds `0000`, take the two shorter steps in the other order. That gives a different middle pair, which shares no corner with the first, so one of the two misses `0000`.
- **The pieces must be squares.** A square can be walked with different pairs of steps; use the pair that flips the fewest bits. Then a shorter step never equals the other step of the square. If it did, the square could be walked with fewer flipped bits.

A diagonal line has no step that flips a single bit, so it takes more splits. The diagonal A `0001`, `0100`, `1011`, `1110` comes out as `01**` ⊕ `0**1` ⊕ `*01*` ⊕ `**10`.

Nothing here used the size of the cube or the number of steps. On the *m*-cube with *p* parity layers, the same splitting shows that every tilted subcube with at least *m* − *p* steps that misses 0…0 is even, because Part 2 proved it for the straight ones.

### Two lines share at most one corner

Line *l* holds the positions *l* + 0, *l* + 4, *l* + 12, *l* + 13, counted around the ring of 15.

Suppose two lines *a* and *b* share two different positions *x* and *y*. In line *a* they are *a* + \(d_1\) and *a* + \(d_2\); in line *b* they are *b* + \(d_3\) and *b* + \(d_4\), where every \(d_i\) is one of 0, 4, 12, 13. Then

$$
x - y = d_1 - d_2 = d_3 - d_4 \pmod{15}.
$$

Every gap between two different beads of the pattern is different, so \(d_1 = d_3\) and \(d_2 = d_4\). Then *a* + \(d_1\) = *b* + \(d_1\), so *a* = *b*: they are the same line.

Position *c* sits on the lines *c* − 0, *c* − 4, *c* − 12 and *c* − 13: exactly 4 lines, and by the argument above any two of them share only *c*.

The grid gives the same result without the ring: two lines with [no step in common](#a-square-is-a-direction-shifted) share at most one corner.

On the 2*s*-cube the pattern has *q* beads on a ring of *q*<sup>2</sup> − 1, and again no gap repeats.

### The worst corner is a flipped corner

Suppose *t* ≤ *q*/2 corners flipped. A line fails when it holds an odd number of flips, so a line with exactly one flip always fails.

- **A flipped corner *c*.** Each of the other *t* − 1 flips shares at most one line with *c*. So at least *q* − (*t* − 1) of *c*'s lines hold no flip but *c* itself, and fail:
  $$
  \text{count}(c) \ge q - t + 1 \ge \tfrac{q}{2} + 1.
  $$
- **A corner *c* that did not flip.** Each flip sits on at most one of *c*'s lines, so at most *t* of them fail:
  $$
  \text{count}(c) \le t \le \tfrac{q}{2}.
  $$

Every flipped corner counts higher than every other corner. The highest count is on a flipped corner; flipping it back leaves *t* − 1 flips, and the same argument applies again.

On the tesseract, *q* = 4 and *t* = 2: flipped corners count 3 or 4, the rest at most 2, as in the figure.

### Distance *d* = *q* + 1

- **At least *q* + 1.** Take a non-zero codeword and a corner *c* that holds a 1. Each of the *q* lines through *c* is even, so it holds another 1. The lines share only *c*, so those are *q* different corners: at least *q* + 1 ones in all.
- **At most *q* + 1 on the tesseract.** The codeword with 1s at ring positions 0, 4, 6, 7, 8 has five. For larger *s* the distance is also exactly *q* + 1 [[4]](#ref-4); this post does not prove it.

### What this post does not prove

The count *k* = 4<sup>*s*</sup> − 3<sup>*s*</sup>. On the tesseract the grid gives it: 6 edge corners and 2 block corners are parity, which leaves 15 − 8 = 7 data bits. For the general formula see Kasami, Lin and Peterson [[3]](#ref-3).

### What was checked by computer

One script checks the larger cubes ([above](#what-changes-on-larger-cubes)). Another draws the figures and checks the claims about the tesseract by trying all cases:

- the 5 directions use each of the 15 steps once, and the board can be filled with three directions in exactly 2 ways;
- two of the 15 lines share at most one corner, and every corner sits on 4 lines;
- the rule has 128 codewords, and the fewest 1s in a non-zero codeword is 5;
- the 7 data corners of the grid take every one of the 128 values, and completing the 8 lines of the encoding table gives the codeword every time;
- in every codeword, the five triples through `0000` have the same parity;
- with one or two flips, exactly the flipped corners count 3 or more;
- the move walks the ring, keeps XOR, and every line is the pattern 0, 4, 12, 13 rotated;
- no ring that rotates lines onto lines has the grid's 7 data corners in a row;
- Part 2's 32 codewords are inside this code, and this code is inside the Hamming code.

## What's next

1. **Soft information.** Counting failing lines treats a shaky bit like a solid one, as voting did in Part 2. A receiver that knows how sure it is of each bit can weigh the votes instead of counting them. [Part 5](/intuitive-information/error-correction-hypercube-part-5/) starts there.
2. **Other shapes.** The lines here live on a square grid, which fixes one rate per length. Lines in three dimensions give other lengths and rates.

## Appendix A: the field behind the grid

The grid is a plane over the field GF(4), and the ring is the field GF(16).

**A half is an element of GF(4).** Read `00` as 0, `01` as 1, `10` as ω and `11` as ω<sup>2</sup> = ω + 1. Adding is XOR. Turning a half is multiplying it by ω.

**The grid is the Euclidean geometry EG(2, 4).** A corner is the point (*x*, *y*): *x* is the first half and *y* is the last half. The lines of the plane are the squares of the five directions:

- columns: *x* = *c*; rows: *y* = *c*;
- diagonals A: *y* = *x* + *c*; diagonals B: *y* = ω*x* + *c*; diagonals C: *y* = ω<sup>2</sup>*x* + *c*;
- the plane has 20 lines; 5 pass through `0000`, and the other 15 are the checks.

The three rooks are the three slopes 1, ω and ω<sup>2</sup>. The other way to fill the board is the same plane with the names ω and ω<sup>2</sup> swapped.

**The ring is multiplication in GF(16).** The move sends (*x*, *y*) to (*x* + *y*, ω*x*). It is linear over GF(4), so it sends lines to lines, and it has order 15. Its powers, with 0, form the field GF(16), and a move is multiplication by a generator α of that field. Position *i* of the ring holds α<sup>*i*</sup>.

**The primitive polynomial is still there.** The generator satisfies α<sup>4</sup> = α + 1, the polynomial *x*<sup>4</sup> + *x* + 1. The ring shows it: position 4 holds `0101`, and positions 1 and 0 hold `0100` and `0001`, whose XOR is `0101`. A cyclic code is usually written with the address bits as 1, α, α<sup>2</sup>, α<sup>3</sup>, and then a move is a shift to the left with `0011` XORed in on overflow. Here the address bits are the halves of the grid, so the same multiplication looks like the rule on the halves. The turn hides a second polynomial: ω<sup>2</sup> = ω + 1.

**Larger cubes.** On the 2*s*-cube a half is an element of GF(2<sup>*s*</sup>), and the move is (*x*, *y*) → (*x* + *y*, *wx*). It walks the whole ring exactly when a root of *t*<sup>2</sup> + *t* + *w* generates GF(4<sup>*s*</sup>). On the tesseract both ω and ω<sup>2</sup> do.

The field is only needed to name these things. The directions come from the three rooks, the data comes from the grid, and that tilted squares are even in Part 2's code is the gluing argument [above](#tilted-squares-are-even-in-part-2s-code).

## Appendix B: where these codes come from

- **Rudolph (1967)** built majority-decodable codes from the lines of finite geometries [[1]](#ref-1); **Weldon (1966)** studied cyclic codes whose checks are one rotated pattern with no repeated gap, a difference set [[2]](#ref-2).
- **Kasami, Lin and Peterson (1968)** put them in one family with Reed–Muller codes [[3]](#ref-3).
- **Kou, Lin and Fossorier (2001)** looked at them again as low-density parity-check codes and decoded them by repeated bit flipping, far past the guarantee [[4]](#ref-4). The peeling above is that idea.
- The (15, 7) code on the tesseract is also the BCH code that fixes two flips. The two families part ways from length 63 up.

## References

1. <span id="ref-1"></span>L. D. Rudolph, "A class of majority logic decodable codes," *IEEE Transactions on Information Theory*, vol. 13, no. 2, pp. 305–307, 1967.
2. <span id="ref-2"></span>E. J. Weldon, Jr., "Difference-set cyclic codes," *Bell System Technical Journal*, vol. 45, no. 7, pp. 1045–1055, 1966.
3. <span id="ref-3"></span>T. Kasami, S. Lin and W. W. Peterson, "Polynomial codes," *IEEE Transactions on Information Theory*, vol. 14, no. 6, pp. 807–814, 1968.
4. <span id="ref-4"></span>Y. Kou, S. Lin and M. P. C. Fossorier, "Low-density parity-check codes based on finite geometries: a rediscovery and new results," *IEEE Transactions on Information Theory*, vol. 47, no. 7, pp. 2711–2736, 2001.
