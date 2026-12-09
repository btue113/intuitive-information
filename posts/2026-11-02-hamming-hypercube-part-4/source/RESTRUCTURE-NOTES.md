# Part 4 restructure notes (thinking in progress)

Not published: `source/` is excluded by the Hugo mount in `hugo.toml`.

**Orientation (changed 2026-11-06):** Part 4 now follows Parts 1–3: the
**front** face is `0..` and the **back** face is `1..` (drawn shifted up-right).
The notes below were written with the old Part 4 names, where "back" meant
`0..` and "front" meant `1..`. Read them as "back" = the `0..` half (mixed,
decided first) and "front" = the `1..` half (pure).

## The problem with the current draft

The post states the input (a soft score on every corner, data and parity, plus
the cube's structure) and the output (the original codeword), but never derives
the path between them.

Current flow:
1. Soft beats hard (3-bit square). Fine.
2. Soften Part 2's parallel-edge voter: it fails on the 7-bit example. Two flaws
   are named (a close call is final, nobody looks back).
3. "We just need Part 3's sweep." Then `box_plus` and `L1 ± L0` are handed over
   as rules.
4. Walk the tree (Round 1, Round 2, scoreboard), then the benchmark.

Gaps:
- Nothing explains *why* folding the cube is the answer.
- The two flaws in step 2 are really fixed by the **list** and the **parity
  checkpoints**, not by the fold itself.
- The parallel-edges detour does two jobs: (a) series continuity ("why not just
  soften Part 2's voter?") and (b) introducing `box_plus`. Neither needs it in the
  main line. `box_plus` falls out of the fold on a single edge, and the
  continuity question fits the naysayer/benchmark section after the solution.

## Proposed order: derive the tree from the problem

1. **The goal.** Pick the codeword that disagrees least with the wire, where each
   disagreement costs that corner's certainty. All zeros costs 0.30 + 0.10 =
   0.40. The trap word (1s at 001, 010, 011) costs 0.90. There are 16 codewords
   here, so brute force works; at (128, 64) there are 2^64, so we need structure.

2. **One fold of the cube.** Back face `0..`, front face `1..`. Part 3's sweep
   says every codeword has this shape:
   - the front face is any 4 bits with **even parity** (8 choices);
   - back ⊕ front is **0000 or 1111** (2 choices).

   8 × 2 = 16 gives every codeword exactly once. Frozen corners never need
   introducing: they are just why the two small codes are "even parity" and
   "all or nothing". Decoding the cube = decoding two small codes in order.
   (General form, Plotkin: back ⊕ front ∈ RM(r−1, m−1) is decided first,
   front ∈ RM(r, m−1) second.)

3. **The two rules fall out.**
   - Decide back ⊕ front first. You only have noisy readings of each bit, so how
     sure are you of the XOR of two noisy bits? As sure as the shakier one: that
     is `box_plus`. It can be shown on a single edge; no parallel edges needed.
   - Then decide the front. Once the XOR is known, each back corner is a second
     reading of its front twin, so add the scores (subtract if the XOR was
     1111): that is `L1 ± L0`.

4. **Greedy fails, and the list fixes it** (same numbers as now, but motivated):
   - back ⊕ front edge scores: [0, +0.30, +0.10, −0.30]. Choosing 1111 costs
     0.30; choosing 0000 costs 0.40. Greedy takes the bait.
   - front under 0000: [−0.90, −0.60, −0.80, −1.20], already even, costs 0.
   - front under 1111: [−0.90, −1.20, −1.00, +0.60], odd, so the weakest bit
     must flip: costs 0.60.
   - Totals: 0.40 vs 0.90. Keeping both candidates one step longer is the whole
     idea of the list.

5. **Recurse.** Each small code is a smaller cube, so fold again down to single
   corners. Frozen corners are forced and charge a penalty; free corners fork.
   That is the tree. The existing Round 1 / Round 2 walkthrough becomes the
   check that it gives the same answer.

6. **The codeword comes out.** back = front ⊕ (back ⊕ front). Unwinding the
   folds is Part 3's sweep. This answers "how do we get the original codeword".

7. **Naysayer: why not soften Part 2's voter?** Move the `soft_voter_trap`
   figure and the level-voter text here, next to the benchmark table.

8. Familiar tree in disguise, the code, references: unchanged.

What survives: the hard/soft opener, both Round figures, the scoreboard, the
benchmark. The voter section moves down. Step 2 needs one new figure: the cube
split into an even-parity front face and an all-or-nothing back ⊕ front.

## Verified facts (checked in Python and against the switch formulas)

- Corner bit = XOR of switches at that corner and every superset of it.
- Front codewords: x100 = u101^u110^u111, x101 = u101^u111, x110 = u110^u111,
  x111 = u111. The XOR of all four is 0, so the face has even parity (8 words).
- back ⊕ front = sweep of back switches; only u011 is free there and 011 contains
  every 0.. corner, so it is 0000 or 1111.
- "Switch at 001 is 0" is the same statement as the Hamming parity rule
  bit(001) = bit(011) ⊕ bit(101) ⊕ bit(111).
- Level voter on the example: vote(011) = −0.30 + 0.10 + 0.30 = +0.10 (wrong);
  101 → −0.90, 110 → −1.10. With exact tanh box_plus instead of min-sum: +0.042,
  still wrong (the `soft-cube-list` branch's voter uses tanh). After stripping
  011 = 1, vote(111) = −2.50.

## Step 1 framing: two binary trees (figure: `figures/decision_tree.png`)

Made by `make_decision_tree()` in `p4.py`; not yet placed in the post.

- **Fold tree (top of figure).** Fold the cube bit by bit: root → `0..`/`1..` →
  `00.`…`11.` → corners. Reading the 0/1 branch labels from root to leaf spells
  the corner's label, so the leaves come out in sweep order (numeric order).
  This tree holds no choices; it is the divide-and-conquer recipe for computing
  each corner's arriving score (log2 n levels, n log n work).
- **Decision tree (bottom).** One column per corner in sweep order. Parity
  corners are forced (path goes straight, may pay a penalty); secret corners
  fork. 2^k = 16 leaves, one per codeword. Goal = cheapest leaf.
  - Greedy (L = 1) = follow the cheaper branch: takes the bait at 011 (0.30 < 0.40).
  - List (L) = beam search keeping the L cheapest partial paths.
  - L = ∞ = brute force over every leaf.
- **Not true DP.** The front face's subproblem depends on the whole earlier
  choice (scores flip between L1 + L0 and L1 − L0), so there is no small reusable
  state. Exact DP (Viterbi on the trellis) exists but its state count blows up
  with code size. The tree decoder reuses partial work along each path like DP,
  and caps the width like beam search.

**Verified, general:** for a complete path, the min-sum penalty equals that
codeword's disagreement cost with the wire, Σ|y| over corners where the
codeword's bit disagrees with the sign of y. All 16 leaves of the example match.
In 3,000 random trials (m = 3..6, random y, arbitrary u) the max difference was
1e-14. So the cheapest leaf is the maximum-likelihood codeword, and an unbounded
list is exact ML decoding. Possible closing line for the post. (Check the
literature for who states this first before claiming it as new.)

Leaf costs in the example, sorted: 0.4 (all 0s), 0.9 (bait), 1.2, 1.3, 1.5,
1.8, 1.9, 2.1, 2.2, 2.4, 2.5, 2.8, 3.0, 3.1, 3.4, 3.9.

## Why the 0.. half first (added to the post after "Notice the magic in Step 3")

Front face = v (pure); back face = w ⊕ v (mixed), because the sweep adds each
1-side corner into its 0-side twin. Deciding w first uses all 8 corners (twin
XOR cancels v), then v gets all 8 too (two readings added). Deciding v first
hears 4 corners, then w hears 4. "0 first" follows from the sweep's direction:
flip the sweep and the 1.. half would go first.

Greedy (L = 1) WER, 3,000 blocks, 0.. first vs 1.. first: RM(1,4) 3 dB 2.5% vs
50.5%; RM(2,5) 3 dB 3.6% vs 73.7%; RM(2,6) 3.5 dB 1.9% vs 91.9%; RM(3,7) 3.5 dB
5.8% vs 98.8%. Script: scratchpad `p4check/order01.py` (temporary).

The polarization link (w = small heavily frozen code, weak box_plus evidence;
v = larger code, strong added evidence) is not in the post yet. It fits the
restructure.

## Why this sweep order (fold-direction choice)

All 6 bit orders are valid fold orders for RM. On the 7-bit example, greedy
fails only in the 2 orders that decide 011 before parity corner 100 has been
visited; the other 4 decode correctly even with L = 1. Early parity feeds the
guess; late parity checks it (only useful with a list). Decoding under several
orders and keeping the cheapest is permutation / automorphism-ensemble decoding.
Hard peeling (weight order) and the sweep order both obey "a corner comes after
every corner inside it"; weight order puts all parity first, so nothing gets
checked after a guess.

## Open item in the current draft

Line ~78, "After that, all 7 corners should hold the same bit, u[111], so 111
just adds them up" is a leap, and the post hasn't introduced switches yet at
that point. Proposed replacement (not applied):

> **Level 2, at `111`.** The voter strips `011 = 1` out of the cube: it flips
> every corner whose `1`s all sit inside `011`'s, which is `001`, `010` and `011`
> itself (and the empty `000`). `101` and `110` voted `0`, so stripping them
> changes nothing. Once those three are stripped, only two codewords are left:
> all `0`s or all `1`s, depending on `111`. So all 7 corners are now copies of
> one bit, the 7-seat version of Part 1's repetition game, and the soft vote is
> the plain sum:

If the restructure goes ahead, this whole section moves to step 7 anyway.
