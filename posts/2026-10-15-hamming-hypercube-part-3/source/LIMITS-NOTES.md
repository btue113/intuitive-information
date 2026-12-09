# The limits of RM codes (notes for a possible "limits" section)

Not published: `source/` is excluded by the Hugo mount. Written 2026-11-10.

## Story line

1. Why Hamming is perfect: in `CubeCode(m, 1)` each of the m parity corners
   (one `1`) asks "is the cheater on my face?". The m answers spell the
   cheater's m-digit address: 2^m − 1 seats + "no cheater" = 2^m answers, all
   used. Hamming bound met exactly: n + 1 = 2^(parity bits).
2. More parity layers waste parity bits. With p layers (weights 1..p) the code
   catches t = 2^p − 1 cheaters and spends C(m,1) + … + C(m,p) parity bits.
   A good code needs only about m bits per extra cheater (one address).
3. The waste is not monotone: p = m − 1 leaves only `11…1` as data, an odd
   repetition code, which is perfect again. The only perfect binary codes are
   Hamming, odd repetition and Golay (23,12) (Tietäväinen, van Lint 1973); the
   RM family holds the first two as its two ends. Worst near rate 1/2.
4. Root cause: minimum distance 2^(p+1) ≈ √n at rate 1/2, so the guaranteed
   correctable fraction → 0 as the cube grows. Reed's decoder only reaches the
   guarantee.
5. But: RM codes achieve capacity under ML decoding (BEC: Kudekar et al. 2017;
   BMS: Abbe–Sandon 2023, check citation). Low-weight codewords exist but are
   rare, so typical errors rarely reach them. That is why soft list decoding
   (Part 4) does well. The weakness is in the worst-case guarantee and in
   Reed's decoder, not in the code.

## Numbers (computed 2026-11-10)

Efficiency = Hamming-bound minimum parity bits / RM parity bits.

| m | p | caught t | RM parity | minimum | efficiency |
|---|---|---|---|---|---|
| 7 | 1 | 1 | 7 | 7 | 1.00 (Hamming) |
| 7 | 2 | 3 | 28 | 18.4 | 0.66 |
| 7 | 3 | 7 | 63 | 36.5 | 0.58 |
| 7 | 5 | 31 | 119 | 98.8 | 0.83 |
| 7 | 6 | 63 | 126 | 126 | 1.00 (repetition) |
| 15 | 1 | 1 | 15 | 15 | 1.00 |
| 15 | 3 | 7 | 575 | 92.7 | 0.16 |
| 15 | 7 | 127 | 16,383 | 1,195.5 | 0.07 |
| 15 | 12 | 4,095 | 32,646 | 17,801.5 | 0.55 |
| 15 | 14 | 16,383 | 32,766 | 32,766 | 1.00 |

Guaranteed corrections vs primitive BCH at equal n and k (BCH from
cyclotomic cosets):

| n | k | RM (Reed) t | BCH t |
|---|---|---|---|
| 15 | 11 | 1 | 1 |
| 127 | 64 | 7 | 10 |
| 255 | 163 | 7 | 12 |
| 1,023 | 638 | 15 | 42 |
| 4,095 | 2,510 | 31 | 147 |
| 32,767 | 16,384 | 127 | 1,316 |

Measured on the hard decoder (`CubeCode::decode`, random error positions):

- n = 127, t = 7: 7 errors 4000/4000 fixed; 10 → 114/4000; 12 → 17/4000;
  14 → 1/4000; 16 → 0.
- n = 32,767, t = 127: up to 160 errors 40/40; 180 → 39/40; 200 → 19/40;
  250 → 0/40. So Reed's decoder reaches about 1.5 t, about 0.6% errors, while
  the rate-1/2 BSC limit is about 11%.

## Fixing the parity waste: freeze fewer corners (BCH), 2026-11-11

In the cyclic description of the punctured code, the "corners" are the
exponents s of the spectrum (m-digit labels), and RM freezes exactly the
corners of weight 1..p (MacWilliams–Sloane ch. 13). A BCH code with designed
distance 2^(p+1) − 1 (same guarantee t = 2^p − 1) freezes only some of them:

> **Rule (checked for every m ≤ 15, p ≤ 7):** BCH freezes a corner of weight
> 1..p only if its 1s fit inside p + 1 cyclically consecutive digits.
> Spread-out low-weight corners carry data instead.

So RM ⊂ BCH with the same distance: every RM parity corner whose 1s are
spread out is wasted. BCH needs only about m parity bits per error (m·t).

| m | p | t | RM data | BCH data | freed corners |
|---|---|---|---|---|---|
| 7 | 2 | 3 | 99 | 106 | 7 |
| 7 | 3 | 7 | 64 | 78 | 14 |
| 10 | 4 | 15 | 638 | 873 | 235 |
| 10 | 5 | 31 | 386 | 718 | 332 |
| 12 | 5 | 31 | 2,510 | 3,723 | 1,213 |
| 15 | 7 | 127 | 16,384 | 30,862 | 14,478 |

On the 15-cube, BCH keeps t = 127 with 1,905 parity bits instead of 16,383.
For p = 1 (Hamming) and p = m − 2 the two codes are the same.

Catch: the BCH picture lives in the spectrum over GF(2^m) (positions are
powers of α, not cube points), so the cube's vote and fold decoders do not
carry over; BCH needs Berlekamp–Massey + Chien search.

### Freeing corners step by step (`-- freeing`), hard input

Cube: unfreeze the most reliable weight-p corners (beta-expansion order) of
RM on 2^m corners, decode with SCL. Cyclic: free the spread-out cosets one at
a time (the rest stay frozen), decode with Berlekamp–Massey (BM) up to t.

n = 128 / 127, p = 3, RM t = 7 (2000 trials; cube uses SCL32):

| errors | cube k=64 | +1 (65) | +2 (66) | +7 (71) | +14 (78) | cyclic k=64 | k=71 | k=78 (BCH) |
|---|---|---|---|---|---|---|---|---|
| 7 | 100% | 100% | 100% | 95% | 80% | 100% | 100% | 100% |
| 8 | 100% | 100% | 99% | 90% | 67% | 0% | 0% | 0% |
| 10 | 99% | 97% | 96% | 74% | 30% | 0% | 0% | 0% |
| 12 | 89% | 84% | 81% | 38% | 2% | 0% | 0% | 0% |
| 14 | 51% | 43% | 37% | 3% | 0% | 0% | 0% | 0% |

n = 1024 / 1023, p = 4, RM t = 15 (200 trials; cube uses SCL8):

| errors | cube k=638 | +10 (648) | +50 (688) | +200 (838) | cyclic k=638 | k=643 | k=753 | k=873 (BCH) |
|---|---|---|---|---|---|---|---|---|
| 15 | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| 16 | 100% | 100% | 100% | 92% | 0% | 0% | 0% | 0% |
| 20 | 100% | 100% | 100% | 36% | 0% | 0% | 0% | 0% |
| 25 | 100% | 100% | 100% | 0% | 0% | 0% | 0% | 0% |
| 30 | 92% | 94% | 95% | 0% | 0% | 0% | 0% | 0% |
| 35 | 74% | 74% | 75% | 0% | 0% | 0% | 0% | 0% |

Readings:
- Cyclic: every freed coset keeps the guarantee exactly (100% up to t), as the
  BCH bound says; BM is a cliff, 0% from t + 1 on.
- Cube: freeing a corner halves the formal guarantee (a single weight-p
  coefficient makes a codeword of weight 2^p), but with list decoding a few
  freed corners cost little: at n = 1024, +50 data bits (8%) show no loss up
  to 35 errors. At n = 128 the cost shows from +7. Too many (+200) collapses.
- Equal-k comparison favours BCH for hard decoding at n = 1024: BCH with
  k = 638 guarantees 42 errors, while RM + SCL8 at k = 638 is at ~74% for 35.
  At n = 128 RM + SCL32 (51% at 14 errors) goes past BCH's k = 64 guarantee
  (t = 10) in typical errors.

### Equal data: BCH vs RM (Reed, SC, SCL) vs PAC, hard input (`-- equalk`)

Same error positions for every code (errors only in the first 2^m − 1 spots).

k = 64 (BCH n = 127, t = 10; RM/PAC n = 128), 1000 trials:

| errors | BCH | RM Reed | RM SC | RM SCL8 | RM SCL32 | PAC SCL32 | PAC SCL256 |
|---|---|---|---|---|---|---|---|
| 10 | 100% | 5% | 61% | 99% | 99% | 100% | 100% |
| 11 | 0% | 3% | 44% | 96% | 95% | 100% | 100% |
| 12 | 0% | 0% | 26% | 81% | 88% | 100% | 100% |
| 14 | 0% | 0% | 9% | 35% | 46% | 76% | 87% |
| 16 | 0% | 0% | 1% | 6% | 7% | 8% | 8% |
| time | 6 µs | 5 µs | 4 µs | 19 µs | 51 µs | 224 µs | 1.7 ms |

k = 638 (BCH n = 1023, t = 42; RM/PAC n = 1024), 100 trials:

| errors | BCH | RM Reed | RM SC | RM SCL8 | RM SCL32 | PAC SCL32 |
|---|---|---|---|---|---|---|
| 30 | 100% | 0% | 39% | 91% | 100% | 100% |
| 35 | 100% | 0% | 20% | 72% | 91% | 93% |
| 40 | 100% | 0% | 3% | 33% | 63% | 63% |
| 42 | 100% | 0% | 4% | 36% | 57% | 56% |
| 43 | 0% | 0% | 0% | 26% | 41% | 50% |
| 45 | 0% | 0% | 2% | 16% | 31% | 37% |
| time | 164 µs | 73 µs | 33 µs | 247 µs | 964 µs | 7.3 ms |

Readings:
- n = 128: list decoding beats BCH. RM SCL8 is at least as good as BCH up
  to its guarantee and keeps going past it (88% at 12 with L = 32); PAC is
  100% to 12 and 87% at 14. BCH is cheaper (6 µs) and certain up to 10.
- n = 1024: BCH wins. It is 100% to 42 at 164 µs; RM SCL32 and PAC SCL32
  fall to ~60% around 40 at 1–7 ms. Past 42 BCH drops to 0% while the list
  decoders degrade gently (31–37% at 45).
- The crossover is between n = 128 and n = 1024 for hard input.

## Open: how to improve (see the conversation of 2026-11-10)

First experiment: the same hard bits fed to the SC/SCL decoder as LLR ±1
(`ReedMuller::decode_soft_list`), against Reed's decoder. Fixed / trials,
average time per block on one core.

| code | errors | Reed | SC (L=1) | SCL L=8 | SCL L=32 |
|---|---|---|---|---|---|
| RM(3,7), n=128 | 7 | 2000/2000, 5 µs | 2000, 4 µs | 2000, 21 µs | 2000, 61 µs |
| | 10 | 94 | 1160 | 1970 | 1972 |
| | 12 | 13 | 545 | 1590 | 1744 |
| | 14 | 0 | 141 | 722 | 969 |
| | 16 | 1 | 25 | 116 | 149 |
| RM(7,15), n=32768 | 200 | 10/20, 27 ms | 20/20, 1.0 ms | 20/20, 37 ms | 20/20, 158 ms |
| | 400 | 0/20 | 6/20 | 17/20 | 19/20 |
| | 800 | 0/20 | 0/20 | 0/20 | 0/20 |

SC alone is about 27× faster than Reed on the 15-cube and fixes about twice as
many errors. Still far from what ML could do (thousands).

## Experiments, 2026-11-11

Code: `examples/improve_rm.rs` on branch `experiment/improve-rm`
(worktree `~/projects/ecc-hypercube-improve`, not committed).
Run: `cargo run --release --example improve_rm -- bsc128|bsc32k|awgn|long`.
Sanity check: its own SCL without precoder matches the library's SCL8 on
2000/2000 noisy words.

AED = automorphism-ensemble decoding: decode M relabelled copies
(`v -> A v`, A random invertible over GF(2); RM is unchanged by these), map
back, keep the cheapest.

Hard input, RM(3,7), n = 128 (2000 trials; t = 7):

| errors | Reed | SC | SCL8 | SCL32 | SCL256 | AED8×SC | AED32×SC |
|---|---|---|---|---|---|---|---|
| 8 | 29% | 88% | 100% | 100% | 100% | 100% | 100% |
| 10 | 4% | 61% | 99% | 99% | 99% | 98% | 98% |
| 12 | 0% | 26% | 79% | 88% | 87% | 83% | 88% |
| 14 | 0% | 7% | 35% | 49% | 54% | 35% | 53% |
| 16 | 0% | 1% | 5% | 7% | 8% | 4% | 7% |
| time | 5 µs | 4 µs | 19 µs | 52 µs | 380 µs | 33 µs | 132 µs |

Hard input, RM(7,15), n = 32768 (20 trials; t = 127):

| errors | Reed (31 ms) | SC (1.1 ms) | AED4×SC (4.8 ms) | AED16×SC (19 ms) |
|---|---|---|---|---|
| 300 | 0% | 95% | 100% | 100% |
| 400 | 0% | 45% | 95% | 100% |
| 500 | 0% | 5% | 25% | 60% |
| 600 | 0% | 0% | 0% | 0% |

Soft input, AWGN, (128, 64), word error rate. "Bound" = normal approximation,
the best any (128, 64) code can do.

| decoder | 2.5 dB | 3.0 dB | 3.5 dB | time |
|---|---|---|---|---|
| bound | 8.9e-4 | 6.2e-5 | 1.9e-6 | — |
| RM SC | 2.4e-1 | 1.2e-1 | 5.8e-2 | 4 µs |
| RM SCL8 | 2.2e-2 | 4.9e-3 | 7.4e-4 | 20 µs |
| RM SCL32 | 6.2e-3 | 1.3e-3 | 1.0e-4 (10 err) | 57 µs |
| RM SCL256 | 4.1e-3 | 8.9e-4 | — | 0.39 ms |
| RM AED8×SC | 1.9e-2 | 4.1e-3 | 5.4e-4 | 35 µs |
| RM AED32×SC | 4.8e-3 | 1.1e-3 | 9e-5 (9 err) | 134 µs |
| RM AED8×SCL4 | 4.4e-3 | 9.8e-4 | 8e-5 (8 err) | 86 µs |
| RM + CRC6, SCL32 | 4.1e-3 | 8.0e-4 | 7e-5 (7 err) | 59 µs |
| PAC SCL8 | 1.6e-2 | 5.6e-3 | 7.9e-4 | 50 µs |
| PAC SCL32 | 4.1e-3 | 6.2e-4 | 7e-5 (7 err) | 0.22 ms |
| PAC SCL128 | 1.2e-3 | 1.2e-4 (7 err) | — | 0.94 ms |
| PAC SCL256 | 1.0e-3 | 8e-5 (5 err) | — | 1.9 ms |

Readings:
- Hard input: every list/ensemble decoder beats Reed by a wide margin. On the
  15-cube, Reed's 50% point is ~200 errors, SC's ~400 (28× faster), and
  AED16×SC's ~500.
- RM itself has a ceiling: SCL256 ≈ AED32 ≈ near-ML for RM(3,7); about 4–5×
  above the bound at 2.5 dB and ~14× at 3.0 dB. Better decoders can't pass it.
- PAC (same data corners + a 6-tap convolution before the sweep) breaks that
  ceiling: L = 256 sits at the bound at 2.5 dB (1.0e-3 vs 8.9e-4) and is close
  at 3.0 dB. Cost: large lists (~1–2 ms per block here, unoptimized).
- At the same list size 8, PAC is no better than RM; the gain needs L ≥ 32.
- Low-error points (≤ 10 errors) are rough.

PAC on hard input (BSC), same error patterns for both codes
(`-- pacbsc`; PAC decoder is the unoptimized one in the example):

n = 128, k = 64 (2000 trials; RM t = 7):

| errors | RM Reed | RM SCL32 | RM SCL256 | PAC SCL8 | PAC SCL32 | PAC SCL256 |
|---|---|---|---|---|---|---|
| 10 | 5% | 99% | 99% | 100% | 100% | 100% |
| 12 | 0% | 88% | 88% | 91% | 99% | 99% |
| 14 | 0% | 50% | 55% | 52% | 77% | 86% |
| 16 | 0% | 6% | 8% | 6% | 8% | 9% |
| time | 5 µs | 52 µs | 388 µs | 51 µs | 225 µs | 1.6 ms |

n = 1024, k = 638 (100 trials; RM t = 15):

| errors | RM Reed | RM SCL8 | RM SCL32 | PAC SCL8 | PAC SCL32 |
|---|---|---|---|---|---|
| 20 | 3% | 100% | 100% | 100% | 100% |
| 30 | 0% | 92% | 100% | 92% | 100% |
| 35 | 0% | 68% | 94% | 79% | 95% |
| 40 | 0% | 34% | 59% | 41% | 64% |
| time | 73 µs | 239 µs | 939 µs | 2.4 ms | 7.7 ms |

Readings:
- n = 128: PAC passes RM's ceiling at 12–14 errors (14 errors: 86% vs 55%).
  At 16 errors (= RM's distance) both collapse to ~9%: consistent with PAC
  keeping RM's minimum distance (not verified directly).
- n = 1024: the gain is small at list 32 (within noise of 100 trials); PAC's
  advantage is a short-length effect and needs large lists. The big win at
  n = 1024 is list decoding itself: 50% point ~40 errors vs ~17 for Reed.

List Reed (`-- reedlist`): Reed's level-by-level voter, but each candidate may
also flip its weakest few corners per level (paying their vote margins); keep
the L cheapest; finally pick the codeword closest to the received bits.
"Reed (all votes)" is the classical voter with every parallel copy voting.

n = 128 (1000 trials; t = 7):

| errors | Reed 2013 | Reed all votes | list L4 | list L8 | list L32 | SC | SCL8 | SCL32 |
|---|---|---|---|---|---|---|---|---|
| 8 | 29% | 20% | 34% | 41% | 54% | 87% | 100% | 100% |
| 10 | 4% | 2% | 4% | 7% | 12% | 56% | 98% | 99% |
| 12 | 1% | 0% | 0% | 1% | 2% | 27% | 80% | 88% |
| 14 | 0% | 0% | 0% | 0% | 0% | 7% | 35% | 47% |
| time | 4 µs | 6 µs | 17 µs | 32 µs | 95 µs | 4 µs | 19 µs | 52 µs |

n = 1024 (100 trials; t = 15): list Reed L32 fixes 6% at 20 errors and 0%
from 25 on; SCL8 fixes 100% at 25 and 42% at 40.

Readings:
- A list barely helps the voter. Past t, wrong decisions are spread over
  many corners of a level at once, not one or two close calls, so flipping
  the 2–4 weakest corners rarely finds the right combination.
- What SC/SCL has and the voter lacks: it never throws away the size of the
  evidence. Reed turns each vote into one bit and each corner into a
  majority; SC carries scores through the folds (box_plus, L1 ± L0), and
  visits parity corners between secret corners as checkpoints. Even SC
  without a list (4 µs) beats list Reed L32 (95 µs) by a wide margin.
- So "list decoding for the hard voter" = SCL with ±1 inputs; the voter
  structure itself is the bottleneck.
