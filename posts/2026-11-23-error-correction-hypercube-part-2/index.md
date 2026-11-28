---
title: "Error correction on the hypercube (part 2): Reed–Muller codes and majority voting"
date: 2026-11-23
draft: false
slug: error-correction-hypercube-part-2
part: 2
description: "Put parity on more layers of the cube and the code fixes more flips. The failing groups no longer spell an address, so the decoder asks each question many times, on parallel copies of the same subcube, and takes the majority."
series: "Error correction on the hypercube"
tags: [error-correcting-codes, reed-muller, majority-logic, hypercube]
---

## The problem: one flip is not enough

The Hamming code from [Part 1](/intuitive-information/error-correction-hypercube-part-1/) has distance *d* = 3, so it fixes one flip per block. With two flips it corrects the wrong corner.

Part 1 also showed that *d* is the fewest 1s in any non-zero codeword. On the cube, setting data corner `011` to 1 turns on only two parity corners, `010` and `001`, so a codeword with three 1s exists and *d* = 3. To fix more flips, every codeword must hold more 1s: a single data 1 has to turn on many parity corners, not two. That needs more parity corners, each checking a smaller group.

## More parity layers

Keep the cube and its removed corner 0…0. Part 1 made the corners with a single 1 in their address the parity corners. Now sort the corners into **layers** by how many 1s their address has: layer 1 is `100`, `010`, `001`; layer 2 is `110`, `101`, `011`; and so on. Pick a number *p* and make the first *p* layers parity; the rest hold data. Part 1 was *p* = 1.

{{< cube widget="face-flip" m="3" layers="1,2" p="1" caption="Switch between one and two parity layers. Yellow corners own faces, purple corners own edges, blue corners hold data. Click corners to flip them; hover over a check to see its group." >}}

Each parity corner *v* owns a **group**: every corner whose address has 1s wherever *v* has them. The group of `100` is the face `100`, `101`, `110`, `111`, as in Part 1; the group of `110` is the edge `110`, `111`. A corner with more 1s owns a smaller group: on the *m*-cube, a corner with *w* ones owns a subcube of dimension *m* − *w*. The rule is unchanged: the group of every parity corner must hold an even number of 1s. Data corners have groups too, but nothing forces them to be even; they come back in the decoder.

### The cube with 2 parity layers

On the 3-cube with *p* = 2, the six corners with one or two 1s are parity, and only `111` holds data:

- `100`, `010` and `001` own faces, as in Part 1;
- `110`, `101` and `011` own edges: the group of `110` is `110` and `111`.

An even edge means `110` equals `111`, and likewise for `101` and `011`; the faces then force the last three corners to match too. Every corner copies `111`, so `1` is sent as `1111111`: the 7× repetition code, with *d* = 7. Part 1's square was 3× repetition; one more dimension and one more parity layer give 7×.

Compare it with Part 1's code on the same cube:

| Parity layers | Data bits | *d* | Flips corrected | Flips detected |
| --- | --- | --- | --- | --- |
| 1 (Hamming) | 4 | 3 | 1 | 2 |
| 2 (repetition) | 1 | 7 | 3 | 6 |

The extra parity layer corrects three flips instead of one and detects six instead of two, but it carries 1 data bit instead of 4. On the cube that trade is extreme; on larger cubes the next layer costs much less.

### The tesseract with 2 parity layers

On the tesseract with *p* = 2, 10 corners are parity and 5 hold data:

- the four corners with one 1 own cubes;
- the six corners with two 1s own squares: the group of `1100` is `1100`, `1101`, `1110` and `1111`;
- the data sits on `1111` and the four corners with three 1s.

Encoding fills one layer at a time, from the data down. Each parity corner's group holds only corners from the layers above it, which are already set. With data `10110`:

{{< cube widget="layers" m="4" p="2" caption="Encoding data `10110`, one row per layer. Each parity corner links to the rest of its group, all in the rows above it. Hover over or tap a corner: solid lines come from 1s, dashed lines from 0s." >}}

For example, the square of `1001` holds `1011`, `1101`, `1111`, which are 1, 1, 1: three 1s, so `1001` is 1. The cube of `0100` holds the layer-2 corners `1100`, `0110`, `0101` (0, 1, 0) and the data corners `1110`, `1101`, `0111`, `1111` (0, 1, 0, 1): three 1s, so `0100` is 1.

{{< cube widget="face-flip" m="4" layers="1,2" p="2" caption="The encoded `10110` codeword on the tesseract. Hover over a square check to see the two cubes it sits between; switch to *p* = 1 to compare with Hamming (15, 11)." >}}

That sends 5 data bits in 15, and *d* = 7, so up to 3 flips are fixed.

### The family

| *m* | *p* | *n* | *k* | *d* | Flips fixed |
| --- | --- | --- | --- | --- | --- |
| 3 | 1 | 7 | 4 | 3 | 1 |
| 3 | 2 | 7 | 1 | 7 | 3 |
| 4 | 2 | 15 | 5 | 7 | 3 |
| 5 | 2 | 31 | 16 | 7 | 3 |
| 5 | 3 | 31 | 6 | 15 | 7 |
| 7 | 3 | 127 | 64 | 15 | 7 |

Here *n* = 2<sup>*m*</sup> − 1, *k* is the number of corners with more than *p* ones, and \(d = 2^{p+1} - 1\), proved below. Each extra layer roughly doubles the flips the code fixes, and costs data bits.

These are the punctured Reed–Muller codes RM(*r*, *m*) with *r* = *m* − *p* − 1 (Muller [[1]](#ref-1); Reed [[2]](#ref-2), 1954). Adding corner 0…0 back as one more parity bit gives the full code of length 2<sup>*m*</sup>. For *m* = 5, *p* = 3 that is RM(1, 5), the (32, 6) code that Mariners 6 and 7 (1969) and Mariner 9 (1971) used to send their pictures of Mars [[3]](#ref-3), [[4]](#ref-4). For *m* = 7, *p* = 3 it is RM(3, 7), the (128, 64) code later posts decode.

## A new problem: the pattern is not an address

With *p* = 1 the failing groups spell the address of the flipped corner. With more layers they don't: flip `0111`, `1001` and `0100` in the tesseract above, and 6 of its 10 groups fail (`1000`, `0010`, `1001`, `0110`, `0101`, `0011`), a set that spells no single address. On the tesseract, the 576 ways to flip at most 3 of the 15 corners leave 576 different patterns, so a lookup table would work there. For (127, 64), fixing up to 7 flips would need about 9.5 × 10<sup>10</sup> entries.

Two older decoders show the choice:

- **Score every codeword** (Mariner, 1969–1971): RM(1, 5) has only 64 codewords, so the ground station compared each received block with all of them and kept the closest. A fast transform did it in 5 passes over the cube, but it still scores every codeword, and (127, 64) has 2<sup>64</sup>. [Appendix A](#appendix-a-the-mariner-decoder)
- **Vote** (Reed, 1954): find the message one layer at a time, each bit by a majority of independent checks, with no table and no list of codewords. [Appendix B](#appendix-b-reeds-decoder)

The rest of this post builds the second one on the cube, using only its geometry.

## Decoding by voting

Take the tesseract codeword from above, with data `10110`, and flip three corners: `0111`, `1001` and `0100`. Follow along in the widget; pick a voter to see what it polls.

{{< cube widget="vote" m="4" p="2" flips="0111,1001,0100" caption="Pick a voter to see its copies: green copies say 1, orange say 0, dashed copies hold a flipped corner. Click corners to flip or unflip them; with more than three flips, some vote goes wrong." >}}

### Step 1: one question, asked on 7 edges

Start with data corner `1110`. Its group is the edge `1110`–`1111`. Call the XOR of the two bits on that edge the **switch** of `1110`; in the codeword it is 1. One flip on that edge would hide it, so asking once is not enough.

The tesseract has 8 edges in the same direction, `xyz0`–`xyz1`, one for each setting of the first three bits. One of them, `0000`–`0001`, runs through the removed corner. The other 7 are **parallel copies** of the group, and in a codeword every one of them has the same XOR as the switch (proved below). Here is what they say after the flips:

| Edge | `1110`–`1111` | `1100`–`1101` | `1010`–`1011` | `1000`–`1001` | `0110`–`0111` | `0100`–`0101` | `0010`–`0011` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| XOR | 1 | 1 | 1 | **0** | **0** | **0** | 1 |

The three edges that say 0 are exactly the three that hold a flipped corner. The edges share no corners, so each flip spoils at most one of them, and 4 still say 1. The majority wins: the switch of `1110` is 1.

### Step 2: the other three directions

The tesseract has four edge directions, and each of the other data corners with three 1s owns one of them, the direction of its 0 bit: `1101` polls the edges along the third bit, `1011` along the second, `0111` along the first. Their votes come out 0 (4 to 3), 0 (5 to 2) and 1 (4 to 3). `1011` loses only two copies: its eighth edge, `0000`–`0100`, is the one through the removed corner, and that is where the flip at `0100` landed.

### Step 3: cancel the answers, then vote on `1111`

`1111` can't vote yet: its copies are single corners, and right now the corners are a mix of 0s and 1s. Steps 1 and 2 found that `1110` and `0111` answer 1 (while `1101` and `1011` already answer 0). Cancel those two answers first, so that every voter in the layer answers 0.

To cancel `1110`, flip its edge `1110`–`1111` at the `1110` end, since `1111` hasn't voted yet. In a codeword every parity corner's group is even, so flipping `1110` throws off the parity corners below it — and repairing them cascades down the layers:

- the three layer-2 squares containing `1110` (`1100`, `1010`, `0110`) each saw one flip, so those three parity corners must flip too;
- the three layer-1 cubes containing `1110` (`1000`, `0100`, `0010`) each saw three flips (one from `1110` and two from layer 2), so those three parity corners must flip too.

Together that flips `1110` and all six parity corners below it — every corner whose last bit is 0, one half of the tesseract (a 3-cube). After the cascade every parity group is even again, so the word is still a codeword plus the same three flips. Each of `1110`'s 7 parallel edges runs along the last bit, so its `0`-end flips and its `1`-end stays put: every copy of `1110` flips to 0, while every other voter's edges have both ends in the same half and don't change. To cancel `0111`, do the same downward cascade from `0111`, which flips the half whose first bit is 0.

{{< cube widget="footprint" m="4" p="2" switches="1110,0111,1111" flips="0111,1001,0100" caption="The three buttons are the switches that answer 1 (`1110` and `0111` from Steps 1–2, plus `1111` from Step 3). Hover over `1110` or `0111` to see its 7 parallel edges (dashed) and the 7 corners at their `0` ends that get flipped. Start from the received word and flip the halves of `1110` and `0111`: everything turns 1 except the three flipped corners." >}}

Now every voter in the layer answers 0, so every corner with up to three 1s acts as a parity corner. The tesseract with three parity layers is the 15× repetition code, just as the cube with two was 7×: all 15 corners hold the same bit, apart from the three flips.

So `1111` votes on 15 single corners. 12 say 1 and only the 3 flipped corners say 0, so `1111` answers 1.

### Step 4: rebuild

Undo the cancelling on a clean word: start from all 1s, the answer of `1111`, and flip the two halves again. That gives back the codeword, with `10110` on the data corners. The corners where it differs from the received word are `0111`, `1001` and `0100`, the three that flipped.

### In general

- Every data corner *v* has a **switch**, the XOR of the bits on its group: its answer.
- A corner with *w* ones has \(2^w - 1\) parallel copies of its group, which share no corners. The first layer to vote has \(w = p + 1\), so at least \(2^{p+1} - 1\) copies.
- With at most \(2^p - 1\) flips, each spoiling at most one copy, the majority of every vote is right.
- The layers vote in order, from \(p + 1\) ones up to *m*. After each layer, cancel every answer of 1 by flipping the **subcube below** its corner: every non-zero corner whose 1s are all among the corner's 1s. On the tesseract, the subcube below `1110` is the half with last bit 0.
- At the end, start from zeros and flip the subcube below every corner that answered 1. That rebuilds the codeword.

## Why it works

### Codewords with *p* parity layers

Every corner except 0…0 holds one bit. A word is a **codeword** when the group of every parity corner *v* (every corner in layers 1 through *p*) has an even number of 1s:

$$
\bigoplus_{c \in \text{group}(v)} x[c] = 0 \quad \text{for every } v \text{ with } 1 \le w(v) \le p,
$$

where *w*(*v*) is the number of 1s in *v*'s address. Just as in Part 1, XORing two codewords keeps every parity group even, so codeword ⊕ codeword is still a codeword.

### Parallel copies agree

Call a subcube **clean** when it does not contain 0…0 (at least one of its fixed coordinates is `1`). The *p* parity layers guarantee that **every clean subcube with at most *p* fixed coordinates has XOR = 0**:

- If all its fixed coordinates are `1`, say *k* ≤ *p* of them, the subcube is the group of a layer-*k* parity corner, so its XOR is 0 by definition.
- If some fixed coordinate *j* is `0`, write the subcube as the XOR of two clean subcubes with fewer `0`s: the one with *j* left free (one fixed coordinate fewer), and the one with *j* fixed to `1`.
  *Example on the tesseract (*p* = 2):* the square `10**` fixes bit 1 to `1` and bit 2 to `0`. It is the XOR of the cube `1***` (the group of `1000`, XOR = 0) and the square `11**` (the group of `1100`, XOR = 0), so `10**` also has XOR = `0 ⊕ 0 = 0`.

Removing one `0` at a time always stays clean (another fixed coordinate is still `1`) and never adds a fixed coordinate, so it ends in parity groups. Every clean subcube with at most *p* fixed coordinates has XOR = 0.

Now take any data corner *v* in layer *p* + 1 (for example `1110` on the tesseract). Its parallel copies fix *v*'s *p* + 1 coordinates to every non-zero setting. Take any two copies whose settings differ in one bit — say `111*` and `110*`: together they form `11**`, a clean subcube with *p* fixed coordinates, whose XOR is 0:

$$
\text{XOR}(\text{copy } A) \oplus \text{XOR}(\text{copy } B) = 0 \implies \text{XOR}(\text{copy } A) = \text{XOR}(\text{copy } B).
$$

Stepping one `0` to `1` at a time from any non-zero setting to 1…1 (which is *v*'s own group), every copy agrees with the next. So **all \(2^{p+1} - 1\) parallel copies have the exact same XOR as *v*'s group: its switch.**

### Voting recovers the layer

The \(2^{p+1} - 1\) parallel copies of *v*'s group fix *v*'s coordinates to different settings, so they share no corners. Each flipped bit lands in at most one copy and spoils at most one vote.

With at most \(2^p - 1\) flips, at least

$$
(2^{p+1} - 1) - (2^p - 1) = 2^p
$$

copies are unspoiled and vote for the true switch — a strict majority. So majority voting recovers every switch in layer *p* + 1 without error.

### Cancelling a layer

When a corner *v*'s switch is 1, the decoder flips the **subcube below *v*** (every non-zero corner whose 1s are all among *v*'s 1s). Check how the group of any corner *u* overlaps that subcube:

- if *u* has a `1` where *v* has a `0`, they share **0** corners;
- if *u*'s `1`s are all among *v*'s `1`s, their overlap is every corner between *u* and *v*: \(2^{w(v) - w(u)}\) corners.

That overlap count is odd (1) **only when *u* = *v***, and even (0, 2, 4, …) for every other corner *u*. So flipping the subcube below *v*:

- flips the switch of *v* from 1 to 0,
- leaves every parity group (layers 1 to *p*) even,
- leaves the switch of every other corner unchanged.

After cancelling every 1 switch in layer *p* + 1, every group in layer *p* + 1 is even too: the remaining word is a codeword with *p* + 1 parity layers, plus the exact same ≤ \(2^p - 1\) flips. The same voting argument now applies to layer *p* + 2 (which has even more copies, \(2^{p+2} - 1\)), and repeats all the way up to 1…1.

At the end, every group on the cube is even, including 1…1 (which is just that single corner). Working down from 1…1, every corner of the cancelled word must be 0 — only the flipped bits remain. Starting from all zeros and flipping back the subcube below every switch that answered 1 therefore restores the **entire** sent codeword, data and parity corners alike.

### Distance *d* = 2<sup>*p*+1</sup> − 1

- **At least \(2^{p+1} - 1\).** The sections above prove that the decoder recovers the unique sent codeword from any pattern of up to \(2^p - 1\) flips. If two codewords differed in \(2^{p+1} - 2\) or fewer corners, a word halfway between them would be within \(2^p - 1\) flips of both, and the decoder would have to return both. So \(d \ge 2^{p+1} - 1\).
- **At most \(2^{p+1} - 1\).** Take the subcube below any corner *v* in layer *p* + 1: it has \(2^{p+1} - 1\) corners, and as shown above, every parity corner *u* (*w* ≤ *p*) meets it in an even number of corners, so those \(2^{p+1} - 1\) corners form a non-zero codeword. Part 1's `001`, `010`, `011` (the subcube below `011`) is the case *p* = 1.

So *d* is exactly \(2^{p+1} - 1\).

## The code

Store corner *c* at index *c* of an array of 2<sup>*m*</sup> bits; index 0 is unused. The examples in the comments use the tesseract codeword from above, written as the array of 16 bits. `encode` fills the parity layers from the heaviest down; `decode` votes layer by layer and returns the corrected word.

```rust
/// Fills the parity corners (1..=p ones), heaviest layer first:
/// each one makes its group, every corner containing its 1s, even.
///
/// Example, the tesseract (m = 4) with p = 2 and data 10110
/// on 1111, 1110, 1101, 1011, 0111. Words are shown as word[0..16], 1 = true,
/// in groups of 4 corners: 0000-0011, 0100-0111, 1000-1011, 1100-1111.
///   in:   [0, 0, 0, 0,   0, 0, 0, 0,   0, 0, 0, 1,   0, 1, 0, 1]
///   out:  [0, 0, 1, 0,   1, 0, 1, 0,   0, 1, 0, 1,   0, 1, 0, 1]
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

/// XOR of the bits on the copy of v's group whose v-coordinates read f.
///
/// Example, on the codeword above with 0111, 1001 and 0100 flipped:
///   word = [0, 0, 1, 0,   0, 0, 1, 1,   0, 0, 0, 1,   0, 1, 0, 1]
///   v = 1110, f = 1110: edge 1110-1111 holds 0, 1 -> true
///   v = 1110, f = 1000: edge 1000-1001 holds 0, 0 -> false (1001 flipped)
fn copy_parity(word: &[bool], v: usize, f: usize) -> bool {
    let free = !v & (word.len() - 1);
    let (mut parity, mut g) = (false, free);
    loop {
        parity ^= word[f | g];
        if g == 0 { return parity; }
        g = (g - 1) & free;
    }
}

/// Majority-vote decoder: corrects up to 2^p - 1 flips.
///
/// Example, p = 2, the codeword above with 0111, 1001 and 0100 flipped:
///   in:   [0, 0, 1, 0,   0, 0, 1, 1,   0, 0, 0, 1,   0, 1, 0, 1]
///   out:  [0, 0, 1, 0,   1, 0, 1, 0,   0, 1, 0, 1,   0, 1, 0, 1]
/// The output is the codeword. Along the way 1110 votes 4 to 3 for 1,
/// as in Step 1.
fn decode(received: &[bool], p: u32) -> Vec<bool> {
    let n = received.len();
    let m = n.trailing_zeros();
    let mut word = received.to_vec();
    let mut decoded = vec![false; n];
    for weight in p + 1..=m {
        for v in (1..n).filter(|v| v.count_ones() == weight) {
            // one vote per non-zero setting f of v's coordinates
            let (mut ones, mut votes, mut f) = (0, 0, v);
            while f != 0 {
                ones += copy_parity(&word, v, f) as usize;
                votes += 1;
                f = (f - 1) & v;
            }
            if 2 * ones > votes {
                // the switch is 1: cancel it by flipping the subcube below v
                let mut c = v;
                while c != 0 {
                    word[c] ^= true;
                    decoded[c] ^= true;
                    c = (c - 1) & v;
                }
            }
        }
    }
    decoded
}
```

`decode` corrects every random pattern of up to \(2^p - 1\) flips in a test over (*m*, *p*) = (3, 2), (4, 2), (5, 2), (5, 3) and (7, 3). The crate's `CubeCode::new(m, p).decode` is the 2013 version of the same decoder. It stops polling a corner once one answer has \(2^p\) votes, so it reads at most \(2^{p+1} - 1\) copies, and for `1111` that is 7 of the 15.

## What's next

1. **Faster.** `copy_parity` reads every corner of every copy, and the copies of different voters overlap, so each corner is read many times. That is the next post.
2. **Soft information.** A receiver usually knows how sure it is of each bit. Voting counts a shaky bit the same as a solid one.

## Appendix A: the Mariner decoder

The Mariner probes kept a different kind of table from the patterns: the codewords themselves.

- **Which missions:** the (32, 6) code, RM(1, 5), first flew on Mariners 6 and 7 in 1969, where it gave a 2.2 dB gain [[3]](#ref-3), [[6]](#ref-6). Mariner 9 used it again in 1971 [[4]](#ref-4).
- **How it was decoded:** RM(1, 5) has only 64 codewords, so the ground station scored all 64 against each received block (how many corners agree) and kept the best, the codeword most likely to have been sent [[3]](#ref-3). The decoder was R. R. Green's ["serial orthogonal decoder"](https://descanso.jpl.nasa.gov/history/pdf/sps37-39v4_p247-252.pdf) [[5]](#ref-5), known as the "Green machine".
- **How it works:** one codeword at a time would take 64 × 32 comparisons per block. The machine runs a fast Hadamard transform instead, about *n* log₂ *n* + *n* + 3 operations per block [[7]](#ref-7): 5 passes, one per dimension of the cube, each pairing the corners across that dimension and adding and subtracting them.
- **The original report:** Green starts from a codeword picked from a dictionary \(H_n = H_{n-1} \otimes H_1\) [[5]](#ref-5), the structure that splits the work one dimension at a time.

The scoring is geometry, but it still scores every codeword, and that only works while there are few. (127, 64) has 2<sup>64</sup> codewords.

## Appendix B: Reed's decoder

Reed gave the codes a decoder in the same 1954 paper [[2]](#ref-2), and it needs neither table:

- **How Reed wrote the code:** a codeword is a Boolean polynomial in *m* variables of degree at most *r*, evaluated at every corner of the *m*-cube. The message is the polynomial's coefficients.
- **How he decoded:** find the coefficients of degree *r* first. Each one equals the sum of the received bits over 2<sup>*m*−*r*</sup> different sets of corners, which share no corner; take the majority of those sums. Subtract what the found terms contribute, then do the same for degree *r* − 1, and so on down. This is **majority-logic decoding**.
- **On the cube:** a coefficient is the switch of a data corner, the sets of corners are its parallel copies, and subtracting is flipping the subcube below that corner. Removing corner 0…0 costs each corner one copy, so the first layer gets \(2^{m-r} - 1 = 2^{p+1} - 1\) votes.
- **Same as Reed, except:** the full code gives each first-layer coefficient 2<sup>*m*−*r*</sup> checks, an even number, so a vote can tie. Without corner 0…0 every voter has an odd number of copies, so it never ties; both versions correct the same number of flips. The code in this post cancels each answer as soon as its corner has voted rather than after the whole layer; that changes nothing, because the subcube below a corner covers an even number of corners in every copy of any other corner in its layer.

## References

1. <span id="ref-1"></span>D. E. Muller, "Application of Boolean algebra to switching circuit design and to error detection," *Transactions of the IRE Professional Group on Electronic Computers*, EC-3, pp. 6–12, 1954.
2. <span id="ref-2"></span>I. S. Reed, ["A class of multiple-error-correcting codes and the decoding scheme,"](https://doi.org/10.1109/TIT.1954.1057465) *Transactions of the IRE Professional Group on Information Theory*, vol. 4, no. 4, pp. 38–49, 1954.
3. <span id="ref-3"></span>G. D. Forney, [*Principles of Digital Communication II*, Chapter 1](https://ocw.mit.edu/courses/6-451-principles-of-digital-communication-ii-spring-2005/586348b4c9923d82157938ca47aef270_chap1_3.pdf), MIT OpenCourseWare 6.451, 2005: the (32, 6, 16) biorthogonal code of the Mariner missions, decoded by maximum likelihood with the fast Hadamard transform, the "Green machine".
4. <span id="ref-4"></span>J. D. Cook, ["How NASA's Mariner 9 probe encoded images"](https://www.johndcook.com/blog/?p=247633).
5. <span id="ref-5"></span>R. R. Green, ["A serial orthogonal decoder,"](https://descanso.jpl.nasa.gov/history/pdf/sps37-39v4_p247-252.pdf) *JPL Space Programs Summary* 37-39-IV, pp. 247–253, 1966.
6. <span id="ref-6"></span>["Recent Advances in Coding Theory for Near Error-Free Communications"](https://ntrs.nasa.gov/api/citations/19910014755/downloads/19910014755.pdf), NASA Technical Reports Server, N91-24068, 1991.
7. <span id="ref-7"></span>["Recursive Decoding and Its Performance for Low-Rate Reed-Muller Codes"](https://arxiv.org/pdf/1703.05306), arXiv:1703.05306, 2017.
