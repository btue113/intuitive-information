# Part 5 plan: folding + RM ensemble, soft from the start

Decided 2026-12-03:
- One merged Part 5: the folding draft (Dumer, `index.md`) shortened, plus
  automorphism-ensemble decoding (old notes: `posts/2026-11-19-hamming-hypercube-part-5`).
- Soft input from the start (fulfils Part 4's "What's next" item 1; Part 4 needs no edit).
- Part 6 is GLDPC (crate `src/gldpc.rs`: RM(2,4) / RM(3,5) small cubes, exact FWHT SISO,
  message passing). Lists stay out of Part 5 (one aside at most).

Arc: Part 4 counts failing lines, so a shaky bit counts like a solid one → soft tallies →
folding uses them → folding has a blind spot → tilt the cube and decode again.

## Outline

1. **The problem: every flip counts the same.** Picks up Part 4's "What's next" 1.
   Signed tallies; keep the folding draft's convention (+ = 0, − = 1, removed corner `0000` = 0).
2. **Folding, with confidences.** The draft cut to about half: front/back halves,
   f = min-sum → u, g = add → c, the simple pieces. Framing: the tallies were confidences
   all along. Reuse the `fold` widget; soft version of `dumer_hard_step`. One sentence
   on the exact FWHT step for first-order pieces: in Part 6 it is the whole decoder of each small cube.
3. **Cost.** n log n; one short hard-flip speed table vs Part 3's voting (keep the 120×).
4. **The blind spot: five whispers.** Tesseract, one fold: u is a repetition code, so the
   first fold is one "same or opposite?" vote. Each whisper spoils its own wire. The 4 axes
   and `1111` all fail.
5. **Tilt the cube.** x → Ax keeps the code (tie to Part 4's "tilted squares are even in
   Part 2's code"). Linear only, no shifts: the removed corner `0000` must stay put.
   On tilted wires two whispers share a wire and cancel. Every-angle chart (all 20,160 tilts).
6. **Keep the closest.** Decode M tilted copies, map back, lowest penalty wins. The first
   copy is untilted, so the result is never worse than folding. Early stop (Taipale–Pursley) as an aside.
7. **The code.** Soft `decode_fast` + ~15-line ensemble loop; point to `decode_soft_ensemble`.
8. **Measured speeds and error rates.** AWGN word error rate + time: folding alone, ensemble ×8 / ×32,
   the bound, 5G polar. Lengths 127 and 255 (255 is a "before" number for Part 6's GLDPC,
   n = 256–2048). Compare with Part 4's lines at lengths 63 and 255.
9. **What tilting can't fix.** About 98% of remaining failures are blocks where the wrong codeword is
   closer to what arrived. The ceiling is the code → Part 6 builds a different code from
   many small cubes.
10. **Why it works.** Plotkin split proof (from the draft); why a tilt keeps the code;
    min-sum approximates the exact XOR-confidence rule.
11. **What's next: GLDPC.** Folding takes confidences in but returns bits; GLDPC needs every
    small cube to return confidences too.

## Work to do before writing

- [x] Recompute the five-whispers example (`source/whispers.py`). Old values (−1.5 / +2.0)
      tie at fold total 0 with `0000` = 0. Same five whispers at −2.0, others +2.5: ML cost 10
      vs next 12; untilted fold total −0.5 → wrong word (cost 12); 4 axes + `1111` fail 0/1344
      each; the 10 other directions succeed 1344/1344 each; 13,440 / 20,160 overall.
      Tilt along `1001`: fold total +3.5.
- [ ] Regenerate the every-angle chart (now two bars: 0% and 100%, simpler than the old 86%).
- [ ] Fresh benchmarks at series lengths 2^m − 1; check whether `decode_soft_ensemble`
      handles the punctured code.
- [ ] Soft comparison points: (127, 64) at 2.5 / 3.0 / 3.5 dB; 63 and 255 vs Part 4's lines.
- [ ] Housekeeping: title, description, date; drop "Part 6 is soft"; reduce "voting stays
      the way to get Part 2's answers" to a one-line aside.
