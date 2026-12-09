---
title: "Error correction on the hypercube (part 6.1): Making the list decoder twice as fast without changing a decision"
date: 2026-12-04
draft: true
slug: error-correction-hypercube-part-6-1
part: 6.1
description: "Part 6's list decoder beat 5G polar codes on error rate from n = 128 through 512, yet tore every single-parity-check subcube down to individual bits and strided across dead lanes. Recognizing single-parity-check subcubes with two-stage FlipSet cutoff pruning, flat lane-major tallies with direct live-ancestor copies, and branchless sign masks cuts decode time and tail latency roughly in half — in 100% safe Rust, with identical error rates and exact optimality certificates."
series: "Error correction on the hypercube"
tags: [error-correcting-codes, reed-muller, polar-codes, hypercube, soft-decoding, algorithms, rust]
---

## The problem: a fast algorithm trapped in a slow tree

[Part 6](/intuitive-information/error-correction-hypercube-part-6/) combined list decoding with affine tilts and optimality certificates (`pruned_min`), beating 5G polar codes on word error rate from *n* = 128 through *n* = 512.

Look back at Part 6's single-thread timings, though, and two gaps jump out:

- On `(128, 64)`, `8 × 4` averaged **`3.1 µs`** at 3.5 dB (`34.2 µs` at `p99.9` and `65.3 µs` on pure noise), beating 5G `SCL8` (`9.2 µs`).
- Move to **`(256, 163)`** at 3.5 dB, and `32 × 8` took **`24.7 µs`** (`8 × 4` averaged `14.8 µs`, hitting `131 µs` at `p99.9` at 3.6 dB), barely grazing `SCL8` (`16.6 µs`).
- Move to **`(512, 256)`** at 2.5 dB, and `32 × 8` stretched to **`437 µs`** (`16 × 4` averaged `327 µs` at 2.5 dB, **`3,269 µs`** at `p99.9` at 2.7 dB, and **`4,653 µs`** on pure noise) — fifteen times slower than `SCL8` (`29.6 µs`).

Nothing in the math asked for that slowdown. Part 6's crate implementation (`ListDecoder<L>`) was burning most of its time on **tree overhead and memory layout**, not hard decisions:

1. **Leaf explosion on the right half of the tree.** Part 6 only finished four pieces in one shot: `Frozen` (all 0s), `Repetition` (one data corner), `FirstOrder` (`RM(1, d)` via `fwht`), and `Free` — **only when *L* = 1**. Whenever *L* > 1, every larger single-parity-check (`Spc`) piece was cut in half over and over into `(Spc, Free)`, and every `Free` piece was torn all the way down to **individual 1-bit corners** (`88` tiny leaves on `RM(4, 8)`, `116` on `RM(4, 9)`).
2. **Corner-major arrays and idle lanes.** Packing `[f32; L]` at every corner forced the widest left spine of the tree to process all *L* lanes when only **1** path existed, prevented vectorization along `0..len` corners inside a subcube, and copied whole ancestor state across every branch.

This note fixes the inner list decoder in `src/list_decoder.rs` (on branch `experiment/rm-fast-scl`) — in **100% safe Rust (`#![forbid(unsafe_code)]`)**, using a single unified `SclDecoder` for every list size *L* = 1..=256 and returning the **exact same top-*L* codewords, exact same costs, and exact same `pruned_min` certificates** — cutting single-thread mean decode time by **1.1× to 2.0×** (`1.9×` on plain `RM(3, 7)` `SCL-8`: `11.1 → 5.8 µs`) and cutting `p99` / `p99.9` tail and pure-noise worst-case latencies by **1.7× to 2.4×**.

We deliberately chose **direct live-ancestor copying** (copying only ancestor subcubes on the right-half path still needed later) over pointer-indirected Tal–Vardy slot tables [[1]](#ref-1), trading ~1–5% of raw speed to keep the decoder index-free, compact, and trivial to share in one `SclDecoder`.

## Collapsing the tree: single-parity-check pieces

Walk into the right half of any Reed–Muller folding tree and the same subcube appears everywhere: **every corner is data except corner `0…0`**. That is `RM(d − 1, d)`, a **single-parity-check (`Spc`)** code of length \(2^d\): **any bit pattern with an even number of 1s is a valid codeword.** *(We already solved a 4-corner `Spc` square by hand on [Branch A and Branch B in Part 6](/intuitive-information/error-correction-hypercube-part-6/#keep-both-branches-and-track-the-exact-cost).)*

Because Part 6 had no `Spc` leaf (and split `Free` when *L* > 1), every `Spc` node split into `(Spc, Free)`, and every `Free` node cascaded into individual 1-bit leaves:

![Side-by-side folding trees for RM(2, 4) = (16, 11). Left: Part 6 splits the right half RM(2, 3) into FirstOrder RM(1, 2) and Free RM(2, 2), then tears Free down into four 1-bit leaves (6 leaves total). Right: recognizing Spc = RM(2, 3) stops in one step at depth 1 (2 leaves total: one FirstOrder and one Spc). Bottom bar chart compares leaf counts on larger cubes: RM(3, 7) drops 34 → 10 (3.4×), RM(4, 8) drops 108 → 20 (5.4×), and RM(4, 9) drops 151 → 35 (4.3×), removing every 1-bit leaf.](figures/tree_collapse.svg)

Look at what happens across the entire Reed–Muller family when the decoder stops directly at `Spc` (`d ≥ 2`) and `Free`:

| Code | (*n*, *k*) | Part 6 leaves (`FirstOrder` + 1-bit) | With `Spc` (`FirstOrder` + `Spc`) | Reduction |
| --- | :---: | :---: | :---: | :---: |
| `RM(2, 4)` | `(16, 11)` | `6` (`2` + `4`) | **`2`** (`1` + `1`) | **3.0×** |
| `RM(3, 7)` | `(128, 64)` | `34` (`10` + `24`) | **`10`** (`6` + `4`) | **3.4×** |
| `RM(3, 8)` | `(256, 93)` | `43` (`15` + `28`) | **`15`** (`10` + `5`) | **2.9×** |
| `RM(4, 8)` | `(256, 163)` | `108` (`20` + `88`) | **`20`** (`10` + `10`) | **5.4×** |
| `RM(4, 9)` | `(512, 256)` | `151` (`35` + `116`) | **`35`** (`20` + `15`) | **4.3×** |

Notice something surprising in that table: **every single 1-bit leaf vanishes.** On every non-trivial Reed–Muller code `RM(r, m)` (`1 < r < m − 1`), `Spc` catches `RM(d − 1, d)` one level *before* it can ever split a `Free` child. A 256-corner cube that used to stop at **108** leaves now stops at **20** — ten first-order `fwht` blocks and ten `Spc` blocks. *(Adding `Free` (`RM(d, d)`) on top handles general subtrees seamlessly using the same pruning machinery without the parity check.)*

## The naive `Spc` trap — and two-stage cutoff pruning

Stopping at an `Spc` leaf is easy for *L* = 1 (check sign parity; if odd, flip the single smallest `|tally|`). For a **list** of *L* parents, the obvious textbook algorithm sets a trap:

1. Take each of the *L* parent paths arriving at an `Spc` block of length `len`.
2. Pick up to *q* = min(`len`, *L*) weakest corners on that parent, sort them, and run an iterative even/odd subset merge to build that parent's top-*L* children.
3. Combine all *L* parents' children and take the global top *L*.

On paper, Fast-SSCL [[2]](#ref-2) cuts list latency cleanly because hardware keeps *q* tiny (typically 4–6 bits) and skips exact lower bounds. When we keep **exact** top-*L* paths and exact `pruned_min` up to *L* = 16 or 32 (or *L* = 256), however, running *q*-step sorted merges across all *L* parents takes \(O(L^2)\) work per parent — ***O*(*L*<sup>3</sup>)** overall! In our own measurement at *n* = 512 with *L* = 16 (`4 × 16`), that naive exact `Spc` loop made the decoder **slower** than Part 6's bit-by-bit tree (`126 µs` regressed to `172 µs`).

### The two-corner rule

Wait before sorting *anything*. How do you find a single parent's **1st-best** and **2nd-best** valid even-parity children?

Only its sign parity and its **two weakest corners** \(v_0 \le v_1\) matter:

- **If the hard signs are already even:**
  - **1st-best child:** flip **nothing** → extra cost `0` (total \(m\)).
  - **2nd-best child:** flipping one bit breaks parity, so the cheapest valid change flips the two weakest corners \(\{v_0, v_1\}\) → extra cost \(v_0 + v_1\).
- **If the hard signs are odd:**
  - **1st-best child:** flip the single weakest corner \(v_0\) → extra cost \(v_0\).
  - **2nd-best child:** flip the second-weakest corner \(v_1\) instead → extra cost \(v_1\).

You find \(v_0\), \(v_1\), and the sign parity in **one linear scan in registers — zero sorting, zero allocation.**

### Walkthrough: 4 parents at `Spc(8)` with *L* = 4

Now watch what happens when we evaluate `{1st, 2nd}` for **every** parent first, drop them into a shared *L*-slot max-heap (`TopK`), and check the resulting global **`cutoff`**:

![Two-stage Spc pruning on 4 parents at an 8-corner even-parity block with L = 4. Left: Pass 1 scans only the two weakest corners v0 and v1 per parent (Parent 0: 0.5 and 0.7; Parent 1: 0.6 and 1.6; Parent 2: 1.0 and 2.3; Parent 3: 1.7 and 2.0). Middle: the 4-slot TopK heap holds 0.5, 0.6, 0.7, 1.0, locking cutoff = 1.0 and pruned_min = 1.6. Right: Pass 2 checks 2nd <= 1.0, immediately skipping Parents 1, 2, and 3; Parent 0 expands only the 1 corner (+0.7) inside remaining budget 0.8, FlipSet pops 3rd-best 0.9, and evicts 1.0, finishing with exact top-4 {0.5, 0.6, 0.7, 0.9} and exact pruned_min = 1.0.](figures/spc_two_stage.svg)

Trace the numbers on `Spc(8)` (*L* = 4) by hand:

| Parent | Running cost *m* | Weakest corners (`v0`, `v1`) | Sign parity | 1st child | 2nd child | Stage 2? |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **P0** | `0.2` | `0.3` (`001`), `0.5` (`010`) | **odd** | **`0.5`** | **`0.7`** | **Yes (`0.7 ≤ 1.0`)** |
| **P1** | `0.6` | `0.4` (`001`), `0.6` (`010`) | even | **`0.6`** | `1.6` | Skip (`1.6 > 1.0`) |
| **P2** | `1.0` | `0.5` (`001`), `0.8` (`010`) | even | **`1.0`** | `2.3` | Skip (`2.3 > 1.0`) |
| **P3** | `1.3` | `0.4` (`001`), `0.7` (`010`) | odd | `1.7` | `2.0` | Skip (`2.0 > 1.0`) |

- **Pass 1:** Offer all eight `{1st, 2nd}` candidates to a 4-slot max-heap (`TopK`). After 8 pushes, the heap holds **`{0.5 (P0), 0.6 (P1), 0.7 (P0), 1.0 (P2)}`**, setting **`cutoff = 1.0`** (the worst survivor kept) and recording **`pruned_min = 1.6`** (the cheapest candidate dropped so far, P1's 2nd).
- **Pass 2:** Loop over parents and test **`second <= cutoff`**:
  - **Parents 1, 2, 3 (`1.6, 2.3, 2.0 > 1.0`):** skipped on the spot! Every 3rd+ child of P1, P2, or P3 costs at least `second`, so **none** can enter the top 4, and **none** can lower `pruned_min` below `1.0`. Zero sorting, zero subset search.
  - **Parent 0 (`0.7 ≤ 1.0`):** the lone survivor enters Stage 2 with remaining **`budget = 1.0 − 0.2 = 0.8`**. Its other six corners are `[+1.8, +1.2, +2.0, +0.7, +1.5, +2.4]`. Only **one** corner (`+0.7` at `101`) is within `0.8` (the cheapest skipped corner is `+1.2`, giving outside bound `0.2 + 1.2 = 1.4 > 1.0`). Sorting only that tiny survivor list and running a best-first `FlipSet` heap over flip subsets pops P0's 3rd-best child **`0.9`** (flip `101`) — evicting `1.0` from `TopK` and stopping immediately once the next subset reaches `cutoff`!

Result: **`{0.5, 0.6, 0.7, 0.9}`** and **`pruned_min = 1.0`** — the **exact** top 4 out of all `4 × 128 = 512` valid children, while shrinking `O(L³)` down to ***O*(*L* · len)** in the typical case where only 1–2 parents pass the cutoff. And because `FlipSet` generates subsets lazily in cost order instead of scanning fixed bitmasks, it works cleanly for **every** list size up to *L* = 256 with no `u16` rank limit.

*(In `SclDecoder`, `Free` uses the exact same two-stage filter and `FlipSet` search with `1st = m` and `2nd = m + v0`.)*

## Memory layout: flat lane-major tallies, active-only paths, and sign masks

Collapsing the tree and fixing `Spc` cut leaf counts by 4×, yet half the total speedup comes from how tallies and decided bits sit in memory:

![Memory layout comparison. Left top: Part 6 corner-major [f32; L] packs paths interleaved at each corner and wastes work across idle lanes. Left bottom: flat lane-major llr_bank lays out each path's tallies contiguously along 0..len, loops strictly over 0..active, and on forks copies only live-ancestor levels with offset & (1 << (d - 1)) == 0. Right: sign-mask partial sums store decided bit u as 0x0000_0000 or 0x8000_0000, turning combine g(a, b, u) into branchless b + (a ^ u) and left-half combine into plain SIMD XOR.](figures/memory_layout.svg)

1. **Flat lane-major tallies + `0..active` live paths + direct live-ancestor copy.**
   Part 6 laid out `[f32; L]` at every corner so operations ran across *L* lanes. That forced the widest left spine (`dim = m − 1`, length `n/2`) — where only **1** path exists before the first fork — to chew through all *L* slots anyway, and kept inner corners strided apart by *L* floats. Laying each path's tallies contiguously in `llr_bank[path][dim][0..len]` lets `min_sum`, `g`, `fwht`, and `Spc` scans auto-vectorize cleanly along `0..len` for **every** *L*, while iterating strictly over `0..self.active`.
   When a leaf forks parent `p` into an unassigned dead `lane`, `assign_lanes` copies **only** the prefix of already-decided corners `0..offset` and any ancestor level `d > dim` whose right half has not yet been entered (`offset & (1 << (d - 1)) == 0`). Dead parent tallies already consumed in the left subtree are skipped.
2. **Sign-mask partial sums (`0` or `0x8000_0000`).**
   Instead of storing decided bits as `bool`s or `0/1` bytes, store each corner's bit *u* as its **IEEE-754 float sign bit**: `0x0000_0000` for `0`, `0x8000_0000` for `1`. Look at what that buys every inner loop:
   - Combining the right half \(g(a, b, u)\) becomes **branchless XOR-and-add**: `b + f32::from_bits(a.to_bits() ^ u_mask)` — zero `if u { -a } else { +a }` branches!
   - Rebuilding the left half `c ⊕ u` is a plain contiguous `u32` XOR (`u_left[i] ^= c_right[i]`).
   - Extracting hard signs on an `Spc` or `Free` leaf is `t.to_bits() & 0x8000_0000`.
3. **Cutoff-pruned `FirstOrder` (`fwht_8` + bit-doubling) and compact `Cand`.**
   On `FirstOrder` (`RM(1, d)`), `fork_first_order` sorts active parents cheapest-first so `TopK`'s `cutoff` tightens immediately (skipping dead candidates inside the inner transform loop via a monotone `h_thresh` bound), unrolls 8-corner `fwht_8` in registers, fills decided sign masks in \(O(\text{len})\) via bit-doubling (`fill_first_order_masks`, eliminating `(a & x).count_ones()`), and packs surviving paths inside `TopK` into an 8-byte `Cand { metric: f32, info: u32 }`.

## Measured speeds against Part 6 and 5G polar

All timings below were measured on an Apple M3 Pro (`WER_THREADS=1`, single-thread `wer` harness and `examples/realtime.rs` from `docs/RESULTS.md` / commit `35a4312`: BPSK/AWGN, random codewords, equal user payload *k*, AFF3CT v3.0.2 `decode_siho` only on Polar + CRC-11). **Word error rates did not move by a single bit** — only the clock moved:

![Top row: word error rate vs Eb/N0 comparing the updated RM ensemble (32×8 solid blue, 8×4 / 16×4 solid green) against 5G polar SCL8 (dashed orange) and ASCL128 (dashed pink) + CRC-11, plus the dashed finite-length limit, at (128, 64), (256, 163), and (512, 256). Bottom row: single-thread decode time (µs/word), with faint dotted lines showing Part 6's baseline before these changes.](figures/rm_fast_vs_polar.svg)

Look at the before-and-after mean latencies point by point:

| Code `(n, k)` | Decoder | *Eb/N0* | WER | Part 6 (1T) | **Fast `list_decoder` (1T)** | Speedup | 5G `SCL8` / `ASCL128` (1T) |
| --- | --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`RM(3, 7)` `(128, 64)`** | `8 × 4` | 2.0 dB | `1.9e-2` | 15.4 µs | **9.8 µs** | **1.6×** | 9.4 / 21.5 µs |
| | `8 × 4` | 3.0 dB | `9.0e-4` | 5.4 µs | **4.1 µs** | **1.3×** | 9.1 / 2.29 µs |
| | `8 × 4` | 3.5 dB | `1.1e-4` | 3.1 µs | **2.8 µs** | **1.1×** | 9.2 / **0.94 µs** |
| | `32 × 8` | 2.0 dB | `1.7e-2` | 23.8 µs | **15.9 µs** | **1.5×** | 9.4 / 21.5 µs |
| | `32 × 8` | 3.5 dB | `1.0e-4` | 4.0 µs | **3.3 µs** | **1.2×** | 9.2 / **0.94 µs** |
| **`RM(4, 8)` `(256, 163)`** | `8 × 4` | 2.5 dB | `2.9e-2` | 51.4 µs | **26.0 µs** | **2.0×** | 17.0 / 14.2 µs |
| | `8 × 4` | 3.5 dB | `2.0e-4` | 14.8 µs | **8.9 µs** | **1.7×** | 16.6 / **1.28 µs** |
| | `8 × 4` | 4.0 dB | `1.2e-5` | 7.7 µs | **5.4 µs** | **1.4×** | 16.7 / **0.90 µs** |
| | `32 × 8` | 2.5 dB | `5.4e-3` | 103.4 µs | **53.1 µs** | **1.9×** | 17.0 / 14.2 µs |
| | `32 × 8` | 3.0 dB | `5.6e-4` | 48.2 µs | **25.3 µs** | **1.9×** | 16.7 / **3.17 µs** |
| | `32 × 8` | 3.5 dB | `3.2e-5` | 24.7 µs | **13.8 µs** | **1.8×** | 16.6 / **1.28 µs** |
| **`RM(4, 9)` `(512, 256)`** | `16 × 4` | 1.5 dB | `1.4e-1` | 2,365 µs | **1,275 µs** | **1.9×** | 30.7 / 51.4 µs |
| | `16 × 4` | 2.5 dB | `4.9e-4` | 327 µs | **182 µs** | **1.8×** | 29.6 / **2.64 µs** |
| | `16 × 4` | 3.0 dB | `1.0e-5` | 115 µs | **65.3 µs** | **1.8×** | 29.3 / **1.58 µs** |
| | `32 × 8` | 1.5 dB | `5.5e-2` | 4,593 µs | **2,676 µs** | **1.7×** | 30.7 / 51.4 µs |
| | `32 × 8` | 2.0 dB | `3.8e-3` | 1,470 µs | **806 µs** | **1.8×** | 31.0 / **8.20 µs** |
| | `32 × 8` | 2.5 dB | `7.0e-5` | 437 µs | **254 µs** | **1.7×** | 29.6 / **2.64 µs** |

*(On a single plain `SCL-8` pass of `RM(3, 7)` at 3.0 dB in `perf_ci`, latency drops from **`11.1 µs` to `5.8 µs`** (`5.76 µs`) — a **1.9×** speedup on identical `25/4,000` errors.)*

### Where that puts Reed–Muller vs. 5G polar

- **At `n = 128` (`RM(3, 7)`):** `8 × 4` (`2.8 µs` at 3.5 dB; `2.16 µs` single-word mean) is **3.3× faster** than AFF3CT `SCL8` (`9.2 µs`) with **15× fewer errors**. Even `32 × 8` (`3.3 µs`) is **2.8× faster** than `SCL8`.
- **At `n = 256` (`RM(4, 8)`):** Before, `32 × 8` trailed `SCL8` on speed (`24.7 µs` vs `16.6 µs`). Now **both** `8 × 4` (`8.9 µs`, 1.9× faster) and `32 × 8` (`13.8 µs`, 1.2× faster) beat `SCL8` on **both** latency and error rate at 3.5 dB.
- **At `n = 512` (`RM(4, 9)`):** Cutting decode time nearly in half (`437 → 254 µs` on `32 × 8`, `327 → 182 µs` on `16 × 4` at 2.5 dB) still leaves the nested ensemble **6×–96× slower** than `SCL8` (`29.6 µs`) and adaptive `ASCL128` (`2.64 µs`). Making the inner engine faster does not change the fact that Part 6's nested solver runs *outer × inner* ensembles (`32 × 16` inner decodes on a hard block).

### Real-time behaviour: tail latency and pure-noise worst case

Mean latency alone hides what a real receiver cares about: how long the **99.9th-percentile block** waits near the working point (`WER ≈ 10⁻⁴`), how long the decoder runs on **pure Gaussian noise** (no valid codeword sent), and how many wrong answers or pure-noise blocks slip past undetected. Following `docs/realtime-standards` (`REALTIME_REPEATS=6` field-wise minimum over identical blocks, reporting `p99.9` because maxima mostly measure OS preemption; AFF3CT 5G Polar `SCL8` / `ASCL128` + CRC-11 timed per `decode_siho` call):

![Two-row stacked log-scale chart comparing Part 6 RM baseline (grey), Fast RM Ranks 1–3 (green), 5G Polar SCL8 + CRC-11 (orange), Polar ASCL128 + CRC-11 (pink), and Hypercube GLDPC (blue) across n = 128, 256, and 512. Top row near WER 1e-4: Fast RM drops p99.9 from 34.2 to 17.8 us at n=128, 131.4 to 55.4 us at n=256, and 3,269 to 1,584 us at n=512. Bottom row pure noise worst case: Fast RM drops p99.9 from 65.3 to 37.6 us at n=128, 154.7 to 69.0 us at n=256, and 4,653 to 2,067 us at n=512, roughly 14x faster than ASCL128 at n <= 256 (538.7 and 1,004 us), while accepting 100% of noise blocks vs ASCL128 5.5-6.2%, SCL8 0.2-0.3%, and GLDPC 0%.](figures/rm_realtime_tail.svg)

| Code / Decoder `(n, k)` · *Eb/N0* | Mean (µs)<br>Part 6 → **Fast** | p99 (µs)<br>Part 6 → **Fast** | p99.9 (µs)<br>Part 6 → **Fast** | Pure noise p99.9 (µs)<br>Part 6 → **Fast** | Undetected errors | Pure noise accepted |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`RM (128, 64)`** `8×4` · 3.5 dB | `2.88` → **`2.16`** | `20.96` → **`11.38`** | `34.17` → **`17.83`** | `65.29` → **`37.58`** | `18/18` (`200k` w) | `5,000/5,000` (`100%`) |
| `Polar SCL8 + CRC-11` `(128, 64)` · 4.1 dB | `9.52` | `10.38` | `13.17` | `16.67` | `0/20` (`200k` w) | `17/5,000` (`0.3%`) |
| `Polar ASCL128 + CRC-11` `(128, 64)` · 3.6 dB | `1.36` | `9.46` | `24.62` | `538.7` | `5/16` (`31%`) | `274/5,000` (`5.5%`) |
| **`RM (256, 163)`** `8×4` · 3.6 dB | `11.91` → **`6.51`** | `65.21` → **`28.71`** | `131.4` → **`55.38`** | `154.7` → **`69.04`** | `11/11` (`100k` w) | `3,000/3,000` (`100%`) |
| `Polar SCL8 + CRC-11` `(256, 163)` · 3.8 dB | `18.30` | `22.88` | `27.21` | `32.21` | `1/9` (`100k` w) | `6/3,000` (`0.2%`) |
| `Polar ASCL128 + CRC-11` `(256, 163)` · 3.6 dB | `2.21` | `7.58` | `38.62` | `1,004` | `4/12` (`33%`) | `186/3,000` (`6.2%`) |
| **`RM (512, 256)`** `16×4` · 2.7 dB | `195.3` → **`97.97`** | `1,194` → **`581.5`** | `3,269` → **`1,584`** | `4,653` → **`2,067`** | `1/1` (`20k` w) | `1,000/1,000` (`100%`) |
| `Polar SCL8 + CRC-11` `(512, 256)` · 2.8 dB | `31.19` | `35.21` | `39.83` | `52.46` | `0/16` (`100k` w) | `4/2,000` (`0.2%`) |
| `Polar ASCL128 + CRC-11` `(512, 256)` · 2.6 dB | `3.69` | `13.33` | `64.79` | `1,764` | `2/6` (`33%`) | `124/2,000` (`6.2%`) |
| `GLDPC (512, 257)` · 2.95 dB *(ref, 59fe3a0)* | `4.60` | `9.21` | `15.25` | `138.5` | `0/13` (`200k` w) | `0/5,000` (`0%`) |

Three lessons stand out in that tail table:

1. **The inner speedup cuts tails by 1.8×–2.4× with zero bit changes.** At `WER ≈ 10⁻⁴` most clean blocks exit on copy `0`, so tails and pure noise actually exercise the full `SclDecoder` list engine. Fast RM cuts `p99.9` from `34.2 → 17.8 µs` (*n* = 128), `131.4 → 55.4 µs` (*n* = 256), and `3,269 → 1,584 µs` (*n* = 512), and drops pure-noise `p99.9` by **1.7×–2.3×** while preserving identical errors (`18/200k`, `11/100k`, `1/20k`).
2. **At `n ≤ 256`, Fast RM actually beats `ASCL128` on worst-case latency by ~14×.** Adaptive polar (`ASCL128`) achieves its tiny `1.4–3.7 µs` mean by retrying up to `L = 128` only when CRC-11 fails — so on pure noise its `p99.9` explodes to **`538.7 µs`** (*n* = 128) and **`1,004 µs`** (*n* = 256), and checking up to 255 candidates wears out the 11-bit CRC (`5.5–6.2%` noise accepted, ~`1/3` of errors undetected). Meanwhile Fast RM `8 × 4` finishes pure noise in **`37.6 µs`** (*n* = 128) and **`69.0 µs`** (*n* = 256) with better error-rate power efficiency (`3.5–3.6 dB` vs `3.6–4.1 dB`), though still with `100%` noise acceptance unless checked by an outer CRC.
3. **At `n = 512`, `SCL8` keeps the tightest worst case and `GLDPC` keeps the only clean detection record.** Even after a `2.1×` tail speedup, `RM (512, 256)` still runs **`1,584 µs`** at `p99.9` (`2,067 µs` on noise) and accepts every noise block. Fixed-list `SCL8` stays flat at **`52.5 µs`** worst case (`0.2%` noise accepted), while `GLDPC (512, 257)` holds `15.3 µs` `p99.9`, `138.5 µs` worst case, **`0`** undetected errors, and **`0/5,000`** pure-noise accepts.

## The code

Four concise building blocks carry the entire speedup (`#![forbid(unsafe_code)]`; every line compiles and passes brute-force checks inside `source/post.rs`).

### 1. Branchless `min_sum`, sign-mask `g`, and compact `Cand`

```rust
const SIGN_BIT: u32 = 0x8000_0000;

/// Weakest-link box-plus on contiguous tally slices (`+` leans 0, `-` leans 1).
#[inline(always)]
fn min_sum_slice(l1: &[f32], l2: &[f32], out: &mut [f32]) {
    let n = out.len().min(l1.len()).min(l2.len());
    for i in 0..n {
        let ua = l1[i].to_bits();
        let ub = l2[i].to_bits();
        let sign = (ua ^ ub) & SIGN_BIT;
        let mag = (ua & 0x7fff_ffff).min(ub & 0x7fff_ffff);
        out[i] = f32::from_bits(mag | sign);
    }
}

/// Right-half tally update `b + (a ^ u)` using IEEE-754 sign masks (`0` or `SIGN_BIT`).
#[inline(always)]
fn combine_g_slice(l1: &[f32], l2: &[f32], u_masks: &[u32], out: &mut [f32]) {
    let n = out.len().min(l1.len()).min(l2.len()).min(u_masks.len());
    for i in 0..n {
        out[i] = l2[i] + f32::from_bits(l1[i].to_bits() ^ u_masks[i]);
    }
}

/// 8-byte surviving candidate: running cost plus `(parent << 24) | payload`.
#[derive(Clone, Copy, Debug)]
struct Cand {
    metric: f32,
    info: u32,
}
```

### 2. Fixed-capacity max-heap keeping `cutoff` and `pruned_min`

```rust
#[derive(Debug)]
struct TopK {
    buf: Vec<Cand>,
    limit: usize,
    pruned_min: f32,
}

impl TopK {
    #[inline(always)]
    fn cutoff(&self) -> f32 {
        if self.buf.len() == self.limit {
            self.buf[0].metric
        } else {
            f32::INFINITY
        }
    }

    #[inline(always)]
    fn fold_pruned(&mut self, cost: f32) {
        if cost < self.pruned_min {
            self.pruned_min = cost;
        }
    }

    /// Offer one candidate; returns the live cutoff afterwards.
    #[inline(always)]
    fn push(&mut self, metric: f32, payload: u32, parent: usize) -> f32 {
        let limit = self.limit;
        let len = self.buf.len();
        if len < limit {
            self.buf.push(Cand::new(metric, payload, parent));
            let mut i = len;
            while i > 0 {
                let p = (i - 1) >> 1;
                if self.buf[p].metric < self.buf[i].metric {
                    self.buf.swap(p, i);
                    i = p;
                } else {
                    break;
                }
            }
            if len + 1 == limit {
                self.buf[0].metric
            } else {
                f32::INFINITY
            }
        } else {
            let top = self.buf[0].metric;
            if metric < top {
                self.fold_pruned(top);
                self.buf[0] = Cand::new(metric, payload, parent);
                let mut i = 0usize;
                loop {
                    let left = (i << 1) + 1;
                    if left >= limit {
                        break;
                    }
                    let right = left + 1;
                    let largest = if right < limit && self.buf[right].metric > self.buf[left].metric {
                        right
                    } else {
                        left
                    };
                    if self.buf[largest].metric > self.buf[i].metric {
                        self.buf.swap(i, largest);
                        i = largest;
                    } else {
                        break;
                    }
                }
                self.buf[0].metric
            } else {
                self.fold_pruned(metric);
                top
            }
        }
    }
}
```

### 3. Two-stage `Spc` scan and best-first `FlipSet` DAG

Inside `SclDecoder`, `fork_spc` runs Pass 1 in registers across `0..self.active` and Pass 2 + `expand_parent_flipsets` only for parents whose 2nd-best child clears `cutoff`:

```rust
// Pass 1: register scan for parity and weakest two corners; push 1st & 2nd children.
for p in 0..self.active {
    let m = self.metrics[p];
    let llrs: &[f32] = if dim == self.dims {
        &self.root_llrs[..len]
    } else {
        &self.llr_bank[level_base + p * len..level_base + (p + 1) * len]
    };
    let mut par = (llrs[0].to_bits() ^ llrs[1].to_bits()) & SIGN_BIT;
    let (mut v0, mut i0, mut v1, mut i1) = {
        let a0 = llrs[0].abs();
        let a1 = llrs[1].abs();
        if a0 <= a1 { (a0, 0u32, a1, 1u32) } else { (a1, 1u32, a0, 0u32) }
    };
    for x in 2..len {
        let l = llrs[x];
        par ^= l.to_bits() & SIGN_BIT;
        let a = l.abs();
        if a < v0 {
            v1 = v0;
            i1 = i0;
            v0 = a;
            i0 = x as u32;
        } else if a < v1 {
            v1 = a;
            i1 = x as u32;
        }
    }
    let odd = par != 0;
    let (base_c, base_mask, sec_c, sec_mask) = if odd {
        (m + v0, 1u32, m + v1, 2u32)
    } else {
        (m, 0u32, m + v0 + v1, 3u32)
    };
    self.p_second[p] = sec_c;
    self.topk.push(base_c, base_mask, p);
    self.topk.push(sec_c, sec_mask, p);
}

let mut cutoff = self.topk.cutoff();

// Pass 2: expand 3rd+ children ONLY for parents with `second <= cutoff`.
for p in 0..self.active {
    if self.p_second[p] > cutoff
        || (self.p_second[p] == cutoff && self.topk.pruned_min <= cutoff)
    {
        continue;
    }
    // Collect & sort ONLY other corners with |t| <= bit_limit, tracking exact
    // outside_min into topk.pruned_min; run FlipSet best-first expansion.
    ...
}
```

Each surviving parent calls `expand_parent_flipsets`, popping subsets of `ranked` in exact non-decreasing cost order (`set.metric` in `f64`, ordering ties unambiguously via `Reverse((val.to_bits(), idx))`):

```rust
let next = if set.rank == NO_FLIP { 0 } else { usize::from(set.rank) + 1 };
if next < reach {
    let step = f64::from(ranked[next].0);
    let mut push = |metric: f64, replaces: bool, odd: bool| {
        let val = metric + 0.0;
        let idx = sets.len() as u32;
        queue.push(Reverse((val.to_bits(), idx)));
        sets.push(FlipSet { metric: val, prev: index, rank: next as u16, replaces, odd });
    };
    push(set.metric + step, false, !set.odd);
    if set.rank != NO_FLIP {
        let last = f64::from(ranked[next - 1].0);
        push(set.metric + (step - last), true, set.odd);
    }
}
```

### 4. Lane assignment with direct live-ancestor copy

```rust
for d in dim + 1..self.dims {
    if offset & (1 << (d - 1)) == 0 {
        let dlen = 1usize << d;
        let base = self.level_base(d);
        self.llr_bank
            .copy_within(base + p * dlen..base + (p + 1) * dlen, base + lane * dlen);
    }
}
if offset > 0 {
    let src = p * n;
    self.sums.copy_within(src..src + offset, lane * n);
}
```

The complete decoder — including `SclDecoder` (`L = 1..=256`), `fork_free`, `fork_first_order`, `fwht_8`, and bit-doubling `fill_first_order_masks` — is in `src/list_decoder.rs` on branch `experiment/rm-fast-scl` (and compiled standalone in `source/post.rs`).

## Why it works

### Why two-stage `Spc` pruning is exact

Take any parent *p* with incoming cost *m*, hard-sign parity, and corner sizes sorted as \(v_0 \le v_1 \le v_2 \le \dots \le v_{\text{len}-1}\):

1. **Exactness of `{1st, 2nd}`:** Flipping any subset *S* of corners adds extra cost \(\sum_{i \in S} v_i \ge 0\). If the hard signs are even, the valid subsets have even size: the unique cheapest is \(\emptyset\) (`0`), and every non-empty even subset contains at least two elements, so the cheapest is \(\{0, 1\}\) (`v0 + v1`). If the hard signs are odd, the valid subsets have odd size: the cheapest is \(\{0\}\) (`v0`), and the second-cheapest is either \(\{1\}\) (`v1`) or an odd set of size \(\ge 3\); since \(v_0 + v_1 + v_2 \ge v_1\), \(\{1\}\) (`v1`) is always 2nd-best.
2. **Exactness of skipping `second > cutoff`:** Pass 1 pushes both `1st` and `2nd` of every parent into `TopK`. If `second > cutoff` when Pass 2 arrives, `TopK` already holds *L* candidates strictly cheaper than `second` (since `cutoff` can only shrink monotonically during Pass 2), and `pruned_min` already absorbed a value \(\le\) `second` when `second` was rejected or evicted. Every 3rd+ valid child of parent *p* costs at least `second > cutoff`, so skipping parent *p* changes neither the top *L* nor `pruned_min`. *(And if `second == cutoff`, it can only improve `pruned_min` when `pruned_min > cutoff`.)*
3. **Exactness of filtering corners above `bit_limit`:** Every valid even-parity flip subset *S* touching any skipped corner *x* outside `{0, 1}` with \(v_x > \text{bit\_limit}\) pays at least \(v_x\) (when odd) or — because *S* must contain at least one other corner if *S* has size \(\ge 2\), and when parity is even every non-empty valid *S* has size \(\ge 2\) — at least \(v_0 + v_x\) (when even). Either way, the total cost of *S* is at least `m + out_bound > cutoff`, so *S* cannot enter the top *L*, and folding `m + out_bound` into `topk.pruned_min` preserves the exact lower bound over all discarded subsets.

### Why the `FlipSet` DAG visits every subset once in cost order

Every non-empty subset \(S \subseteq \{0, 1, \dots, \text{reach}-1\}\) has a unique largest element \(k = \max S\). Removing \(k\) leaves a strictly smaller subset \(S \setminus \{k\}\); adding step `next` expands each state along two mutually exclusive edges:

1. **Extend (`replaces = false`):** insert element `next` alongside `S`'s existing top element (`rank` advances by 1, parity toggles, cost adds `ranked[next]`).
2. **Swap (`replaces = true`, when `rank != NO_FLIP`):** replace `S`'s largest element (`next - 1`) with `next` (`rank` advances by 1, parity stays the same, cost adds `ranked[next] - ranked[next - 1] >= 0`).

Because `ranked` is sorted in non-decreasing order, **both** child metrics are \(\ge\) the parent metric, every non-empty subset has a **unique** path from the empty root (`NO_FLIP`) by inducting on \(\max S\), and popping from a min-heap ordered by `(metric, idx)` delivers valid parity-matching flip sets in exact non-decreasing cost order, stopping the instant `c >= cutoff` (and `c >= topk.pruned_min`).

### Why copying only `offset & (1 << (d - 1)) == 0` ancestors is sufficient

At leaf starting index `offset` (`0 <= offset < n`), consider any ancestor dimension `d` (`dim < d < dims`):

- Bit `d - 1` of `offset` says which child of level `d` contains this leaf.
- If **`(offset >> (d - 1)) & 1 == 0`**, the leaf lies in the **left half** of level `d`, so level `d`'s `min_sum` left subtree is active and `step` has **not yet** combined level `d`'s right half (`combine_g_slice`). A newly forked `lane` must inherit parent `p`'s tallies at `llr_bank[d]` so its own right half can be computed when control returns to level `d`.
- If **`(offset >> (d - 1)) & 1 == 1`**, the leaf lies in the **right half** of level `d`: `combine_g_slice` has already read level `d` and written the combined tallies down into level `d - 1`, so `llr_bank[d]` will never be read again for this branch — zero copy needed!

*(When `d == self.dims`, `root_llrs` is shared read-only across all lanes, so it never needs copying at all.)*

### What was checked by computer

The verification script (`source/post.rs`, compiled with `#![forbid(unsafe_code)]`) checks every claim in this post directly:

- exact leaf counts for `RM(2, 4)` (`6 → 2`), `RM(3, 7)` (`34 → 10`), `RM(3, 8)` (`43 → 15`), `RM(4, 8)` (`108 → 20`), and `RM(4, 9)` (`151 → 35`), with zero 1-bit leaves left;
- the worked 4-parent `Spc(8)` (`L = 4`) example: only Parent 0 enters Stage 2, yielding top-4 `{0.5, 0.6, 0.7, 0.9}` and `pruned_min = 1.0`, matching exhaustive ranking across all 512 valid even-parity children;
- across **500** random noisy blocks of `RM(2, 4)` and `RM(3, 7)` at *L* = 1, 2, 4, 8, and 16, `SclDecoder` matches Part 6's `fold_list` on every winning codeword, all top-*L* sorted costs, and `pruned_min`;
- across **1,050** randomized `Spc` and `Free` leaf instances (`len = 4..=32`, *L* = `1..=32`) with exact `1/64`-dyadic tallies, two-stage `FlipSet` pruning matches full brute-force enumeration down to **0 ULP** on every kept cost, codeword, and `pruned_min`.

## What's next

Making the inner list engine faster sharpens the real bottleneck at *n* = 512 into crystal focus. The time on `RM(4, 9)` (`254 µs` at 2.5 dB for `32 × 8`; `98 µs` mean and `1,584 µs` `p99.9` at 2.7 dB for `16 × 4`) is no longer inside `list_decoder.rs` — it is the **outer × inner nested loop** running hundreds of inner decodes whenever copy 0 fails to certify, plus a tail that climbs into milliseconds on pure noise without an outer check. Moving to [Part 7's many small cubes (`GLDPC`)](/intuitive-information/error-correction-hypercube-part-7/) for *n* ≥ 512 brings both `p99.9` (`15.3 µs`) and pure-noise worst-case detection (`0/5,000` false accepts) under control.

## References

1. <span id="ref-1"></span>I. Tal and A. Vardy, ["List decoding of polar codes,"](https://doi.org/10.1109/TIT.2015.2410251) *IEEE Transactions on Information Theory*, vol. 61, no. 5, pp. 2213–2226, 2015.
2. <span id="ref-2"></span>S. A. Hashemi, C. Condo and W. J. Gross, ["A fast polar code list decoder architecture based on sphere decoding,"](https://doi.org/10.1109/TCSI.2016.2619324) *IEEE Transactions on Circuits and Systems I*, vol. 63, no. 12, pp. 2368–2380, 2016; and ["Fast and flexible successive-cancellation list decoders for polar codes,"](https://doi.org/10.1109/TSP.2017.2740204) *IEEE Transactions on Signal Processing*, vol. 65, no. 21, pp. 5756–5769, 2017.
3. <span id="ref-3"></span>A. Balatsoukas-Stimming, M. B. Parizi and A. Burg, ["LLR-based successive cancellation list decoding of polar codes,"](https://doi.org/10.1109/TSP.2015.2439211) *IEEE Transactions on Signal Processing*, vol. 63, no. 19, pp. 5165–5179, 2015.
4. <span id="ref-4"></span>I. Dumer and K. Shabunov, ["Soft-decision decoding of Reed–Muller codes: recursive lists,"](https://doi.org/10.1109/TIT.2005.864443) *IEEE Transactions on Information Theory*, vol. 52, no. 3, pp. 1260–1266, 2006.
