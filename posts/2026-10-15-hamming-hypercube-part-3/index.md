---
title: "Catching cheaters faster: three shortcuts on the hypercube (part 3)"
date: 2026-10-15
draft: true
slug: hamming-hypercube-part-3
part: 3
description: "Same trick, faster hands. Three shortcuts make my 2013 decoder up to hundreds of times faster without changing a single answer: all the checks in four sweeps, 64 corners per step, and one voting plan per layer."
series: "Hamming codes on the hypercube"
tags: [error-correcting-codes, reed-muller, hypercube, algorithms]
---

*Part 2 explained the trick as my 2013 program does it. This post keeps the trick exactly as it is and makes the magician faster: three shortcuts, and how you might think of them yourself. Every answer stays the same as the 2013 program's, down to the last bit.*

## The magician is slow

On a tesseract nobody notices. But the same program also runs the 15-cube version, which seats 32,767 people and catches up to 127 cheaters, and there the magician takes about a fifth of a second to fix every damaged block. Where does the time go? Three places:

1. **Checking groups one by one.** Every group is counted from scratch, even though groups overlap a lot.
2. **Asking questions one corner at a time.** To get an answer, the magician walks over every corner of a voting cube and adds their bits one by one.
3. **Keeping a list for every corner.** Before the show starts, the program writes down, for every secret corner, which cubes it will ask. Thousands of lists.

None of these is part of the trick. They're just how the magician moves his hands. Let's speed them up one at a time.

## Shortcut 1: all the checks at once

Look at the groups again. The cube group of 0010 holds 0010, 0011, 0110, 0111, 1010, 1011, 1110 and 1111. Inside it sit the square groups of 0110, 0011 and 1010, and inside those sit the edge groups of the secrets. When part 2 checks the ten groups one by one, it reads the same corners again and again: 56 reads for 15 seats.

So here's the question: can a corner reuse the sums its neighbors have already made?

It can. Take one direction, say the left-to-right edges. Every corner with a 0 in that direction adds in the bit of its neighbor across the edge. Then do the same for the next direction, and the next. After four quick passes, one per direction, every parity corner holds the sum of its whole group. Here it is on part 2's three-cheater word:

![All ten checks at once: four passes over the edges](figures/sweep.gif)

![The last frame: the same six failing groups as part 2](figures/sweep_final.png)

The six failing groups are exactly part 2's fingerprint. That's 4 passes of 7 additions, 28 in all, instead of 56 reads. The gap grows fast: on a 15-cube, adding up every corner's group one by one takes about 14 million additions, and the passes take about 250,000.

Why does it work? Follow one corner. Each pass, a corner adds in its neighbor's sum, but only toward corners with more 1s, never fewer. So the area it has added up grows from a corner, to an edge, to a square, to a cube, and it can only grow inside its own group:

![Corner 0010's sum grows from an edge to its whole cube](figures/grow.png)

### Running it backwards

The passes have one more property that I love: do them twice and you're back where you started. In one pass, a corner adds in its neighbor's bit; do the same pass again and it adds the same bit a second time, and in the land of even and odd, adding something twice is the same as not adding it at all. Passes in different directions don't get in each other's way, so the whole sweep undoes itself.

That turns encoding into four steps. Put the secrets on their corners and leave the parity corners at 0. Sweep: now every parity corner shows whether its group is odd. We want every group even, so write 0 on all of them. Sweep again to undo the first sweep. The secrets come back untouched (they only ever add up corners above them, and those are all secrets), and the parity corners now hold exactly the bits that make every group even:

![Encoding 10110 with two sweeps](figures/encode.png)

Out comes 101100011000110, the same word as in part 2.

The same sweep shows up two more times in part 2's decoder. "Take the four answers out of the picture" is a sweep of the answers, and so is "a heavy corner's secret is its edge's answer combined with 1111's bit". So one small routine does all the adding up.

## Shortcut 2: 64 corners in one step

The votes are still left. To answer one question, the magician walks over the corners of one voting cube and adds their bits. On a big cube, that's a long walk for every answer.

But a computer doesn't really add one bit at a time. It works on a whole word of 64 bits at once, and counting the 1s in a word is a single instruction (it's called popcount). So the question becomes: can we lay the corners out so that a voting cube sits inside one word?

Name the corners 0000 to 1111 and read them as numbers. Then the whole tesseract is one row of 16 bits, and a voting cube is a fixed pattern of positions in that row. To answer a question: keep only the marked bits (an AND with a mask), count the 1s, and look at odd or even. Here are corner 1110's seven questions from part 2:

![The tesseract as one row of bits](figures/row.png)

Same seven answers, same majority, but each answer now takes one step instead of a walk. And the masks are one shape slid along the row, so the program doesn't even store them. On a 15-cube the row is 512 words long: the lowest six directions of a voting cube fit inside one word, and only the other directions need a hop to another word.

## Shortcut 3: one voting plan per layer

Remember part 2's figure 5? The four heavy corners play the same game, each along its own direction. That's a hint: the plan for which copies vote, and in which order, shouldn't depend on the corner at all.

And it doesn't. Write the plan once for the layer as a list of patterns: 111, 110, 101, 011, 100, 010, 001. Each corner writes the plan's digits into the places where it has 1s, and 0 in its own direction:

![One voting plan per layer](figures/pattern.png)

Corner 1110's column is exactly part 2's seven edges, in the same order. So instead of a list of cubes for every secret corner, the program keeps one short plan per layer. For the 15-cube code that catches 127 cheaters, that's 8 plans instead of 16,384 lists, and getting ready for the show takes 57 microseconds instead of 20 milliseconds.

## Same trick, same answers

**Naysayers:** So it's a different decoder now?

**Me:** No. Same groups, same seven (or 255) questions, asked in the same order, same majorities, same "take the answers out of the picture", level by level. Only the adding up got faster.

I didn't want to take that on faith either. The fast version gives exactly the same output as the plain one on 1,134 random jobs, for every cube size from 2 to 15 dimensions, and on every code up to 10 dimensions it agrees with a line-by-line copy of the 2013 algorithm even on words so damaged that no decoder could save them. Here's what the three shortcuts buy, in microseconds, on one CPU core:

| Code | Getting ready | Encoding | Checking a clean block | Fixing a noisy block |
| --- | --- | --- | --- | --- |
| 8-cube, catches 7 | 20.3 → 1.1 | 2.6 → 0.7 | 2.5 → 0.4 | 18.6 → 6.9 |
| 12-cube, catches 31 | 911 → 8.9 | 251 → 9.6 | 245 → 5.6 | 3,180 → 571 |
| 15-cube, catches 127 | 20,533 → 57 | 7,609 → 78 | 7,453 → 46 | 181,444 → 25,631 |

There are faster magicians out there, but they use different tricks: other ways to count the votes, or decoders that look for the most likely message instead of voting. Those are a story for another day. This one is still the trick from 2013, just with quicker hands.

## The code

The shortcuts live in the [Rust port of ECC-HyperCube](https://github.com/btue113/ECC-HyperCube). The plain version, line for line the 2013 algorithm, is kept under the tag `v0.2-plain-port` if you want to compare the two.

## References

1. Bui, T. (2026). Catching three cheaters with a tesseract: Reed–Muller codes on the hypercube (part 2). *Intuitive Information*.
2. Knuth, D. E. (2011). *The Art of Computer Programming, Volume 4A: Combinatorial Algorithms, Part 1*. Section 7.1.3, Bitwise tricks and techniques (sideways addition, i.e. popcount, and stepping through subsets).
3. [Algebraic normal form](https://en.wikipedia.org/wiki/Algebraic_normal_form), Wikipedia: turning a truth table into its polynomial is the same adding-up, done there with a table of XOR passes.
