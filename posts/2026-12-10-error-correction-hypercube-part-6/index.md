---
title: "Error correction on the hypercube (part 6): Small cubes that talk"
date: 2026-12-10
draft: true
slug: error-correction-hypercube-part-6
part: 6
description: "Part 5's ensemble reaches the best its code can do, and that is still far from the limit. A long code built from many small cubes gets closer: every cube is decoded exactly, and the cubes pass tallies back and forth until they agree."
series: "Error correction on the hypercube"
tags: [error-correcting-codes, ldpc, gldpc, hermitian, hypercube, soft-decoding]
# Planning draft (2026-12-03): direction for Part 6, not the post itself. Never built or listed.
build:
  render: never
  list: never
  publishResources: false
---

# Part 6 plan: GLDPC, small cubes that talk

## Where Part 5 leaves us

Part 5 ends with three things this post must pick up:

1. **The ceiling is the code.** With 32 tilted copies, the (127, 64) Reed–Muller code is near the best any
   decoder can do on it, yet about 5× above the bound at 2.5 dB. Its 94,488 tilted 4-subcubes are
   close neighbours. A better decoder can't help; a better code can.
2. **Folding returns bits, not tallies.** Part 6 needs every small code to return tallies, so its
   neighbours know how sure it is.
3. **The Walsh–Hadamard step is exact.** Part 5 uses it for first-order pieces. In Part 6 it is the
   whole decoder of each tesseract.

Part 5's "What's next" currently says every bit sits in two tesseracts. The Hermitian code puts every bit in one
tesseract and one or two 8-bit parity checks. **Fix Part 5's wording once the variant is chosen (open question 1).**

## Thesis

Codes near the limit are long, and long codes can't be decoded exactly. So build a long code out of
many short ones that *can* be decoded exactly, and let them agree by passing tallies back and forth. Part 4's
geometry (two lines share at most one point) comes back as the property that makes the passing work.

## Outline

1. **The problem: a better decoder can't fix a weak code.** Recap Part 5's ceiling in two sentences
   and one number. Long codes are needed, but exact decoding of a long code is hopeless.
2. **Tallies out, not just in.** Build up as Part 5 did, from small to big:
   - an edge (repetition): what the *other* end says about this bit is just its tally;
   - an 8-bit parity check: what the others say about one bit is Part 5's *f* (min-sum) over the
     other 7. **Part 5's fold is already a tally-out decoder for one parity check.**
   - a tesseract, `RM(2, 4)` = (16, 11): exact tallies out for all 16 corners at once with the
     Walsh–Hadamard transform (Hartmann–Rudolph). Keep the maths light; show one corner's
     "best codeword with 0 vs best with 1" on a tiny case.
   - Key idea to name: **pass on only what the others said** (extrinsic), never echo a bit's own reading back.
3. **Two groups that check each other.** Every bit belongs to a tesseract and to one or two parity checks.
   Pass tallies tesseracts → checks → tesseracts. Worked toy example first (a 4 × 4 grid with row
   and column parity, two rounds by hand), then the real code. The toy must be small enough to draw.
4. **Why loops hurt, and why geometry helps.** A short loop sends a bit's own tally back to it as
   if it were new evidence. Part 4's "two lines share at most one corner" rules out the 4-loop; no
   triangles rules out the 6-loop: girth 8.
5. **The geometry: the Hermitian surface.** 1,105 points, 325 lines of 17, 5 lines per point, no
   triangles. Remove a point and its tangent plane: exactly 1,024 points. The remaining lines fall
   into 5 spreads of 64; each spread covers all 1,024 points once.
   - spread 0: every line is a tesseract, `RM(2, 4)`;
   - spread 1: every line splits into two 8-point parity checks;
   - spread 2: one half per line, alternating.
   Why the GF(16)-inversion twist from a line's points to the tesseract's corners: a straight map lets
   flat 4-point patterns line up into low-weight codewords (the "4 × 4 trap").
   Consider a Part 4.1-style appendix: as much of the geometry as possible without finite fields.
6. **Encoding.** Be honest: the geometry picks the checks; the encoder solves them once by row
   reduction (rank 511 → *k* = 513), and then each parity bit is the XOR of a fixed set of data bits.
   It's the one step with no picture (see open question 3).
7. **It knows when it failed.** Decoding stops when every check passes. If it never does, the
   decoder says so: 0 undetected errors and 0 of 1M pure-noise blocks accepted (re-verify). Contrast
   with Part 5, which always returns some codeword, and with the CRC that polar codes need.
8. **Measured.** Word error rate and time per block. Compare at about the same length and rate:
   - Part 5's ensemble at (1023, …) or (255, 163), from Part 5's planned "before" numbers;
   - 5G polar with a CRC-aided list (ASCL128);
   - the bound.
   Numbers from commit `f35044a` to re-verify: (1024, 513) reaches 1e-4 at 2.42 dB, 14.8 / 12.2 µs
   on one thread; (2048, 1025) at 2.016 dB vs polar ASCL128's 2.02 dB, 37.5 / 31.2 µs.
9. **Why it works.** Extrinsic passing on a loop-free neighbourhood; girth from "no triangles";
   minimum-distance lower bound from the small codes (Tanner); why inversion bends flats.
10. **What's next.** Open. Candidates: rate matching (other *k* from the same geometry), hard-input
    decoding of the same code (the "fast first try" from Part 5's opening), or lifting to longer blocks.

## Sources

- Code: `~/projects/ecc-hypercube-h316`, branch `experiment/h316-gldpc`, commit `f35044a`,
  `src/h316.rs` (`HermitianGldpc`: geometry in `build_affine_h316_spreads` and `build_h316_graph`,
  encoder in `build_systematic_encoder`, decoder in `run_bp_flooding`).
- Older variant on `main`: `src/gldpc.rs` (`HypercubeGldpc`, two groups of tesseracts or
  tesseracts + 5-cubes, GF-inversion permutation). Notes: `GLDPC_GEOM_NOTES.md`,
  `GLDPC_OSD_NOTES.md`; rate matching in `~/projects/ecc-hypercube-gldpc-ratematch`.
- References to collect: Tanner (1981); Gallager (1962); Hartmann & Rudolph (1976);
  Lentmaier & Zigangirov (1999); a Hermitian generalized-quadrangle source.

## Open questions

1. **Which code is the post's code?** Recommended: `HermitianGldpc` (h316), because its checks come
   straight from a geometry, which continues Part 4. It needs merging to `main` first. Alternative:
   `main`'s `HypercubeGldpc` (two groups of tesseracts, simpler story, no girth-8 geometry).
2. **How much finite field?** Part 4.1 avoided fields. The Hermitian surface is defined over GF(16).
   Decide: field-light main text + appendix, or a companion Part 6.1.
3. **Can encoding have a picture?** Idea to test: fill each tesseract with Part 2's sweep and solve
   only the parity-check side. Unchecked.
4. **Toy example for section 3.** It must be drawable and show one round fixing what neither group fixes
   alone.
5. **Iteration count and damping.** The decoder uses flooding with damping; decide how much to show.

## Checked and ruled out

- **A Part 5-style ensemble (relabel, decode again, keep the best) can't help this code** (checked
  2026-12-03, `h316_sym.py` / `h316_lowweight.py` in the session scratchpad). The geometry has 3,686,400
  symmetries (61,440 keep the three spreads the code uses), but the code has **none**: each of the GF(16)
  twist, the spread-1 half-line split, and the spread-2 alternating halves removes all of them on its own.
  The 2,112 weight-8 checks are all of the dual code's words of weight ≤ 8 (randomized search, miss
  chance ~1e-13), so this is the code's full symmetry group, not just the decoder graph's. And even the
  untwisted, whole-line variant's 61,440 symmetries map checks to checks, which leaves belief propagation's answer
  unchanged, so they wouldn't help either. Low-signal gains must come from the decoder (OSD-like
  search, see `GLDPC_OSD_NOTES.md`) or from a different code, not from symmetry.

## Style reminders (from Part 5's review)

- Start small and build up: edge → 8-bit check → tesseract → two groups → geometry.
- Every structure the reader must imagine gets a figure (Part 5: split cube, fold steps, tree).
- Derive rules from the parity groups; never "look at the codewords".
- Every number comes from a script or test in `source/`; mark anything unverified TODO.
- Opening stays short: why the problem matters in practice, then what this post does.
