---
title: "Error correction on the hypercube (part 3): Fast decoding with one sweep, bit-packing, and a voting plan"
date: 2026-11-24
draft: false
slug: error-correction-hypercube-part-3
part: 3
description: "Part 2's voting decoder is correct but slow: it reads the same corners again and again. Three steps keep its answers and make it up to 1,100× faster to encode, 3,900× faster on a clean block and 11× faster on a noisy one: one sweep over the edges checks every group at once, packing 64 corners into a u64 reads a whole copy in two instructions, and one voting plan per layer polls only the copies a majority needs."
series: "Error correction on the hypercube"
tags: [error-correcting-codes, reed-muller, hypercube, algorithms]
---

## The problem: the decoder reads the same corners again and again

The voting decoder from [Part 2](/intuitive-information/error-correction-hypercube-part-2/), Reed's majority-logic decoder [[1]](#ref-1), fixes up to \(2^p - 1\) flips on the *m*-cube. On the tesseract it takes a fraction of a microsecond per block. On the 15-cube with *p* = 7 (*n* = 32,767, *k* = 16,384, fixing 127 flips), Part 2's code takes 92 ms to encode a block and 250 ms to decode one, even when nothing flipped.

The time goes to three places in [Part 2's code](/intuitive-information/error-correction-hypercube-part-2/#the-code):

- **`encode` sums every group from scratch.** Each parity corner reads the rest of its group on its own:

  ```rust
  word[v] = (v + 1..n)
      .filter(|&c| c & v == v)
      .fold(false, |a, c| a ^ word[c]);
  ```

  The groups overlap, so the same corners are read again and again. On the 3-cube with *p* = 1, summing the faces of `100`, `010` and `001` takes 12 reads of 7 corners: the edge `110`–`111` is summed twice, for the face of `100` and the face of `010`, and `111` is read three times.

  {{< cube widget="reads" caption="Each corner shows how many times it is read. Click a face to add or remove its sum; hover over one to see its corners." >}}

  `decode` never checks the groups at all, so it votes even when nothing flipped.
- **`copy_parity` reads one corner at a time.** Its loop visits every corner of a copy:

  ```rust
  parity ^= word[f | g];
  ```

  On the 3-cube with *p* = 1, data corner `110` polls 3 copies of its edge: `110`–`111`, `100`–`101` and `010`–`011`. `copy_parity` reads them one corner at a time, 6 reads for one data bit, and the voters `101` and `011` read the same 6 corners again in other pairs.

  {{< cube widget="copyreads" flips="101" caption="The received word is Part 1's codeword with `101` flipped. Step through the reads of one voter; the row below the cube is the word in memory. Green copies say 1, orange say 0, and a dashed copy holds the flipped corner." >}}
- **`decode` polls every copy of every data corner, more than a majority needs.** The two loops

  ```rust
  for v in (1..n).filter(|v| v.count_ones() == weight) {
      while f != 0 { ones += copy_parity(&word, v, f) as usize; /* ... */ }
  ```

  run `copy_parity` on all copies of all *k* data corners. On the 3-cube with *p* = 1, `110`, `101` and `011` each read 6 corners, and `111` then reads all 7: 25 reads of 7 corners for 4 data bits.

  {{< cube widget="pollall" caption="Step through the voters in the order `decode` polls them. Each corner shows how many times it has been read; the current voter's copies are blue." >}}

  `111` polls all 7 of its single corners, though 3 of them already decide the vote, and every voter works out its own copies as it goes. [Step 3](#step-3-one-voting-plan-per-layer) fixes this.

The rest of this post fixes these three issues, one step each. All three keep Part 2's answers for up to \(2^p - 1\) flips; only the work changes.

## Step 1: every check in one sweep

Make one pass per axis of the cube. In the pass for axis *i*, every corner with a 0 in bit *i* XORs in the current value of its neighbour with a 1 in bit *i*. After *m* passes, every corner holds the XOR of its whole group: the check of every parity corner and the switch of every data corner.

On the 3-cube, start from the data `1010` on `111`, `110`, `101`, `011`, with the parity corners at 0:

1. **Pass 1 (last bit).** `110` adds `111`, `100` adds `101` and `010` adds `011`: each now holds one edge.
2. **Pass 2 (middle bit).** `100` adds `110`, which already holds the edge `110`–`111`, so `100` now holds its whole face. `101` adds `111`, and `001` adds `011`.
3. **Pass 3 (first bit).** `010` adds `110` and `001` adds `101`, completing their faces; `011` adds `111`.

{{< cube widget="sweep" caption="Press **Next pass** to run the sweep one axis at a time. Blue arrows are the additions of the current pass." >}}

The parity corners `100`, `010`, `001` end up holding 0, 1, 0: the parity bits that Part 1's table computes for `1010`. The 9 additions computed all 7 groups at once, the 3 faces and the 4 switches; summing the 3 faces on their own took 12 reads above.

In general the sweep takes \(m \cdot 2^{m-1}\) additions, about *n* log₂ *n* / 2; on the 3-cube that is 12, counting the 3 into the unused corner 0.

Run on a list of switches instead of a word, the same sweep flips the subcube below every switch that is 1. So one function does both directions:

- **word → checks and switches**: if every parity corner comes out 0, the word is a codeword and the decoder stops without voting;
- **switches → word**: encoding, cancelling a whole layer of answers at once, and rebuilding the codeword at the end.

**Before**, [Part 2's `encode`](/intuitive-information/error-correction-hypercube-part-2/#the-code) sums the group of each parity corner on its own:

```rust
fn encode(word: &mut [bool], p: u32) {
    let n = word.len();
    for weight in (1..=p).rev() {
        for v in (1..n).filter(|v| v.count_ones() == weight) {
            word[v] = (v + 1..n)
                .filter(|&c| c & v == v)
                .fold(false, |a, c| a ^ word[c]);
        }
    }
}
```

**After**, one sweep computes every group at once:

```rust
/// One pass per axis: afterwards values[v] is the XOR of every corner
/// whose 1s include v's. Running it twice gives back the input.
///
/// Example, the 3-cube above: data 1010, parity corners 0,
/// as values[0..8]:
///   in:  [0, 0, 0, 0,   0, 1, 0, 1]
///   out: [0, 0, 1, 1,   0, 0, 1, 1]
/// The parity corners 100, 010, 001 now hold 0, 1, 0.
fn superset_xor(values: &mut [bool]) {
    let mut half = 1;
    while half < values.len() {
        for block in values.chunks_exact_mut(2 * half) {
            let (lower, upper) = block.split_at_mut(half);
            for (a, b) in lower.iter_mut().zip(upper) {
                *a ^= *b;
            }
        }
        half *= 2;
    }
}
```

and `encode` becomes two sweeps: turn the data into switches, set the switches of the parity corners to 0, and turn the switches back into a word.

```rust
/// Same result as Part 2's encode.
///
/// Example, the 3-cube with p = 1 and data 1010 on 111, 110, 101, 011:
///   in:  [0, 0, 0, 0,   0, 1, 0, 1]
///   out: [0, 0, 1, 0,   0, 1, 0, 1]   (Part 1's codeword)
fn encode(word: &mut [bool], p: u32) {
    superset_xor(word); // word -> switches
    for v in 0..word.len() {
        if v.count_ones() <= p {
            word[v] = false; // a codeword's parity switches are 0
        }
    }
    superset_xor(word); // switches -> codeword
    word[0] = false; // corner 0 is unused
}
```

`superset_xor` is the binary Möbius transform. Why it computes every group, and why it undoes itself, is shown [below](#why-it-works).

## Step 2: 64 corners in one `u64`

Store corner *c* at bit *c* of a machine word. A step along axis *i* is then a jump of 2<sup>*i*</sup> bits, so every copy of a group is the same bit pattern, shifted. One AND keeps the copy's corners and one popcount XORs them: a whole copy in two instructions instead of one read per corner.

On the 3-cube the word fits in one byte. Voter `110` polls three edges along the last bit, so each copy is the pattern `11` shifted to the copy's lower corner. The copies of `101` and `011` jump 2 and 4 bits instead, with patterns `101` and `10001`; the instructions are the same.

{{< cube widget="copyreads" mode="mask" flips="101" caption="The same received word as above: Part 1's codeword with `101` flipped. Each step reads one whole copy with a mask. Green copies say 1, orange say 0, and a dashed copy holds the flipped corner." >}}

**Before**, [Part 2's `copy_parity`](/intuitive-information/error-correction-hypercube-part-2/#the-code) reads one corner at a time:

```rust
fn copy_parity(word: &[bool], v: usize, f: usize) -> bool {
    let free = !v & (word.len() - 1);
    let (mut parity, mut g) = (false, free);
    loop {
        parity ^= word[f | g];
        if g == 0 { return parity; }
        g = (g - 1) & free;
    }
}
```

**After**, the whole copy at once:

```rust
/// The word packed in one u64, corner c at bit c (up to m = 6).
///
/// Example, the 3-cube word above, 1s at 010 and 111: word = 0b1000_0100
///   v = 110, f = 110: mask 0b1100_0000 -> one 1  -> true
///   v = 110, f = 100: mask 0b0011_0000 -> no 1s  -> false (101 flipped)
fn copy_parity(word: u64, v: u64, f: u64, m: u32) -> bool {
    // one bit per corner of the copy at 0: each free axis doubles it
    let free = !v & ((1 << m) - 1);
    let mut lanes = 1u64;
    for axis in 0..m {
        if free >> axis & 1 == 1 {
            lanes |= lanes << (1 << axis);
        }
    }
    // shift the pattern onto the copy and count its 1s
    (word & (lanes << f)).count_ones() & 1 == 1
}
```

Longer blocks keep corner *c* at bit `c & 63` of word `c >> 6`: a copy first XORs the words it spans, then masks once.

## Step 3: one voting plan per layer

Poll only the copies a majority needs, in one order shared by the whole layer, and stop as soon as one side has a majority.

- **\(2^{p+1} - 1\) copies are enough.** A voter's copies share no corners, so each flip spoils at most one vote. With up to \(2^p - 1\) flips, the other \(2^p\) votes are a majority.
- **One plan per layer.** Write a copy with `*` at the voter's 0s. The digits at its 1s, upper first, are the plan entry, and every voter in the layer uses the same entries:

| Plan | `110` | `101` | `011` |
| --- | --- | --- | --- |
| `11` | `11*` (`110`–`111`) | `1*1` (`101`–`111`) | `*11` (`011`–`111`) |
| `01` | `01*` (`010`–`011`) | `0*1` (`001`–`011`) | `*01` (`001`–`101`) |
| `10` | `10*` (`100`–`101`) | `1*0` (`100`–`110`) | `*10` (`010`–`110`) |

`111` has no 0s, so its copies are single corners; it polls the first three of its layer's plan, `111`, `011`, `101`, instead of all 7.

{{< cube widget="pollall" mode="plan" caption="Step through the voters with one plan per layer. Each corner shows how many times it has been read; the current voter's copies are blue, numbered in plan order." >}}

**What it saves.** A voter with *w* ones has \(2^w - 1\) copies, and the plan keeps at most \(2^{p+1} - 1\) of them.

- **Lowest data layer, *w* = *p* + 1:** \(2^{p+1} - 1\) is exactly all of its copies, so the plan saves nothing there. On the 3-cube, `110`, `101` and `011` still poll all 3 edges.
- **Heavier layers, *w* > *p* + 1:** the plan drops \(2^w - 2^{p+1}\) copies per voter, more the heavier the layer. On the 3-cube only `111` gains: 7 corners become 3, the whole 25 → 21.

The early stop helps every layer, the lowest included. The lowest layer holds most of the reads, which caps the gain:

| Reads | [Problem 3](#the-problem-the-decoder-reads-the-same-corners-again-and-again) (Part 2) | Plan | Plan, stopping at a majority (best case) |
| --- | --- | --- | --- |
| 3-cube, *p* = 1 | 25 | 21 | 14 |
| Tesseract, *p* = 2 | 71 | 63 | 36 |
| 15-cube, *p* = 7 | 536 million | 323 million | 162 million |

That is at most 1.7× fewer reads, 3.4× with the early stop, and the work still grows like *k* · *n*: every copy is a subcube, so each voter still reads most of the cube. Folding the cube in half changes that; it comes later, with soft decoding.

**Before**, [Part 2's `decode`](/intuitive-information/error-correction-hypercube-part-2/#the-code) polls every non-zero setting *f* of the voter's 1s:

```rust
let (mut ones, mut votes, mut f) = (0, 0, v);
while f != 0 {
    ones += copy_parity(&word, v, f) as usize;
    votes += 1;
    f = (f - 1) & v;
}
```

**After**, each layer's plan is built once:

```rust
/// One layer's plan: the 1s each copy clears (bit j = j-th lowest 1).
///
/// Example, the 3-cube's voters with two 1s:
///   in:  weight = 2, p = 1
///   out: [0b00, 0b10, 0b01]   (for 110: copies 11*, 01*, 10*)
fn plan(weight: u32, p: u32) -> Vec<u64> {
    let mut plan: Vec<u64> = (0..(1u64 << weight) - 1).collect();
    plan.sort_by_key(|&c| (c.count_ones(), c.reverse_bits()));
    plan.truncate((1 << (p + 1)) - 1);
    plan
}
```

Each voter maps the plan's entries onto its own 1s, so one plan serves the whole layer, and scores each copy with Step 2's `copy_parity`. The crate's `CubeCode::vote` does this on words longer than 64 bits.

## Measured speeds

Microseconds per block on one CPU core: Part 2's code as printed, against the crate's `CubeCode`, which uses all three steps. Noisy blocks have \(2^p - 1\) random flips, the most the code guarantees to fix; both decoders return the codeword every time.

| (*m*, *p*) | *n* | Encode | Check a clean block | Decode a noisy block |
| --- | --- | --- | --- | --- |
| (4, 2) | 15 | 0.32 → 0.38 | 0.44 → 0.36 | 0.43 → 1.27 |
| (7, 3) | 127 | 3.0 → 0.39 (8×) | 5.0 → 0.30 (17×) | 9.4 → 5.5 (2×) |
| (8, 3) | 255 | 6.9 → 0.66 (10×) | 18.6 → 0.50 (37×) | 18.4 → 9.1 (2×) |
| (10, 4) | 1,023 | 100 → 2.4 (41×) | 261 → 1.8 (143×) | 260 → 58 (4×) |
| (12, 5) | 4,095 | 1,415 → 9.2 (153×) | 4,296 → 7.2 (598×) | 4,349 → 528 (8×) |
| (15, 7) | 32,767 | 91,780 → 80 (1,144×) | 252,183 → 65 (3,887×) | 249,219 → 23,734 (11×) |

- **Encoding and clean blocks** gain the most: Step 1's sweep replaces summing every group, and a clean block stops after it without voting.
- **Noisy blocks** gain less, up to 11×: they still vote, and voting still grows like *k* · *n*.
- **On the tesseract** the crate is slower on a noisy block, 1.27 against 0.43 µs: packing and planning cost more than they save on 15 bits.

## Why it works

### The sweep computes every group

Follow corner `100` on the 3-cube through the three passes:

- **Pass 1 (last bit).** `100` adds `101`. It now holds the edge `100`, `101`.
- **Pass 2 (middle bit).** `100` adds `110`, which pass 1 already gave `111`. It now holds `100`, `101`, `110`, `111`, its whole face.
- **Pass 3 (first bit).** The first bit of `100` is 1, so it adds nothing. The face is the group of `100`.

{{< cube widget="sweep" follow="100" caption="Pick a corner and press **Next pass**. Green rings mark the corners added into it so far; the bright arrow is what it adds in this pass." >}}

In general, number the axes in the order of the passes. After the pass for axis *j*, corner *v* holds the XOR of the corners that match *v* on the bits above *j* and have a 1 at least wherever *v* does on bits 0 to *j*: for `100` after pass 1, those are `100` and `101`.

- **Before any pass** that set is *v* itself.
- **The pass for axis *j*** changes only corners with a 0 in bit *j*. Such a corner *v* adds its neighbour with a 1 in bit *j*, which holds the same kind of set with that bit set to 1. Together they make the same set with bit *j* free, which is the claim for *j*.

After the last pass the set is every corner whose 1s include *v*'s: the group of *v*. In each pass where *v* has a 0, its set doubles: from a corner to an edge to a face.

### The sweep undoes itself

Each pass replaces the pair (*a*, *b*) on an edge with (*a* ⊕ *b*, *b*). Doing that twice gives (*a* ⊕ *b* ⊕ *b*, *b*) = (*a*, *b*). Passes on different axes commute, since the result is the XOR over a set that does not depend on their order, so running all *m* passes twice gives back the input.

Run on a word with a single 1 at corner *v*, the sweep puts a 1 at every corner *u* whose group contains *v*: every *u* whose 1s are all among *v*'s, which is the subcube below *v*. On the 3-cube, a single 1 at `110` becomes 1s at `110`, `100` and `010`. So the sweep turns a list of switches into the XOR of the subcubes below them, which is how Part 2 rebuilds a word.

### Two sweeps encode

A sweep gives each corner the XOR of its group, and the group includes the corner itself. So setting a corner to 0 before a sweep makes its result the XOR of the *other* entries in its group. `encode` uses this twice.

Follow parity corner `0010` on the tesseract with Part 2's data `10110`. Its group is the cube of `0010`: the data corners `0111`, `1011`, `1110`, `1111` and the parity corners `0011`, `0110`, `1010`.

1. **Parity corners at 0, sweep 1.** `0010` gets the XOR of the other bits in its group. The other parity corners are still 0, so only the data counts:
   $$
   s[0010] = \underbrace{0 \oplus 1 \oplus 0 \oplus 1}_{\text{data } 0111,\ 1011,\ 1110,\ 1111} \oplus \underbrace{0 \oplus 0 \oplus 0}_{\text{parity } 0011,\ 0110,\ 1010:\ \text{still } 0} = 0.
   $$
2. **Parity switches to 0.** A word is a codeword exactly when every parity corner's switch, the XOR of its group, is 0. The data corners keep their switches.
3. **Sweep 2.** It turns the switches back into a word *x*. The sweep undoes itself, so sweeping *x* would give back the switches just set, 0 at `0010`: the group of `0010` in *x* XORs to 0. So `0010` is again the XOR of the other bits in its group, as in step 1, but now the parity bits are filled in:
   $$
   x[0010] = \underbrace{0 \oplus 1 \oplus 0 \oplus 1}_{\text{data } 0111,\ 1011,\ 1110,\ 1111} \oplus \underbrace{0 \oplus 1 \oplus 0}_{\text{parity } 0011,\ 0110,\ 1010:\ \text{filled in}} = 1.
   $$
   The same holds for every parity corner at once.
   The data corners come back unchanged: the group of a data corner holds only data corners, whose switches were never touched, so the two sweeps cancel there.

{{< cube widget="subcube" m="4" p="2" corner="0010" caption="The cube of `0010`, drawn in place in Part 2's tesseract with data `10110`; the other corners are hidden. Yellow: `0010`; purple: the parity corners above it; blue: data. Switch between one sweep and the codeword to see `0010` change." >}}

With one parity layer, as on the 3-cube with *p* = 1, no group holds a second parity corner, so sweep 1 already gives the parity bits. With more layers it gives `0010` a 0 where the codeword has 1, and sweep 2 fills in every layer at once, the job Part 2's `encode` does one layer at a time.

## How good is the code?

Speed is one question. The other is how many flips a code survives for the share of its bits that carry data, its **rate** *k*/*n*. Shannon answered the second one in 1948 [[2]](#ref-2): if each bit flips with probability *p*, no code can have a rate above

$$1 - H(p), \qquad H(p) = -p \log_2 p - (1 - p) \log_2 (1 - p),$$

and long enough codes come as close to it as you like. That is the **Shannon limit** for hard flips.

The usual code to compare against is **BCH** (Hocquenghem, 1959; Bose and Ray-Chaudhuri, 1960 [[3]](#ref-3), [[4]](#ref-4)). It runs in flash memory controllers and in DVB-S2 satellite TV, and it has the same lengths as the cube, 2<sup>*m*</sup> − 1. It fixes *t* flips with about *m* · *t* parity bits, using arithmetic in a field of 2<sup>*m*</sup> elements instead of geometry. This series uses it only as a yardstick.

The figure places every code by the flip rate at which it loses 1 block in 1,000: the cube's codes for every *p*, decoded with this post's voting, and BCH codes of the same length.

![Rate against the flip rate each code survives, for 63-bit and 1023-bit blocks. At 63 bits the hypercube codes and BCH lie on one curve. At 1023 bits BCH survives several times more flips at most rates. Both stay far below the Shannon limit.](figures/shannon.svg)

- **On short blocks, the cube is among the leaders.** At 63 bits the two families lie on one curve. With *p* = 1 they are the same Hamming code, and at the lowest rate the cube survives 12.2% flips against BCH's 10.9%, because voting also fixes many patterns beyond its guarantee.
- **On long blocks, it falls behind.** At 1023 bits and rate 62% (*p* = 4, *t* = 15), the cube survives 0.67% flips. The BCH code with the same *k* fixes 42 flips and survives 2.5%.
- **Both are far from the limit.** At rate 1/2 the limit allows 11% flips; BCH at 1023 bits survives about 3.5%. Part of that gap is the finite block length, and part is that every decoder so far sees only hard 0s and 1s.

## What's next

1. **Hard flips at long lengths: change the code.** However fast it is decoded, the cube's code falls behind BCH on long blocks, as the right panel shows, because the layers spend parity unevenly. [Part 4](/intuitive-information/error-correction-hypercube-part-4/) keeps the cube and this post's packed words, but checks the cube along tilted lines instead of layers, giving every corner the same number of votes.
2. **Soft information.** Every decoder so far sees only hard 0s and 1s. [Part 5](/intuitive-information/error-correction-hypercube-part-5/) starts on decoders that know how sure they are of each bit. Folding the cube in half comes with them: the voters share their reads, so noisy blocks no longer cost *k* · *n*.

## References

1. <span id="ref-1"></span>I. S. Reed, ["A class of multiple-error-correcting codes and the decoding scheme,"](https://doi.org/10.1109/TIT.1954.1057465) *Transactions of the IRE Professional Group on Information Theory*, vol. 4, no. 4, pp. 38–49, 1954. Reed's majority-logic decoder is the voting this post speeds up.
2. <span id="ref-2"></span>C. E. Shannon, ["A mathematical theory of communication,"](https://doi.org/10.1002/j.1538-7305.1948.tb01338.x) *Bell System Technical Journal*, vol. 27, pp. 379–423 and 623–656, 1948.
3. <span id="ref-3"></span>A. Hocquenghem, "Codes correcteurs d'erreurs," *Chiffres*, vol. 2, pp. 147–156, 1959.
4. <span id="ref-4"></span>R. C. Bose and D. K. Ray-Chaudhuri, ["On a class of error correcting binary group codes,"](https://doi.org/10.1016/S0019-9958(60)90287-4) *Information and Control*, vol. 3, no. 1, pp. 68–79, 1960.
