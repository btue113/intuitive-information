---
title: "Error correction on the hypercube (part 1): Hamming codes"
date: 2026-11-22
draft: false
slug: error-correction-hypercube-part-1
part: 1
description: "Put the bits of a block on the corners of a cube, with one corner removed, and make every face even. A single flipped bit then makes the faces spell out its own address. That is the Hamming code."
series: "Error correction on the hypercube"
tags: [error-correcting-codes, hamming, reed-muller, hypercube]
---

## The problem: bits flip in transit

A noisy channel such as a radio link, a disk or a memory cell flips each bit with some small probability. The receiver can't tell which bits flipped.

![101010 goes through a noisy channel and arrives as 111010: the second bit flipped](figures/channel.svg)

The fix is to send extra bits. An **error-correcting code** (ECC) turns *k* data bits into an *n*-bit **codeword**, and the receiver turns whatever arrives back into *k* bits. Two numbers measure a code:

- the **rate** *k*/*n*, the share of the sent bits that carry data;
- how many flips per block it survives.

The simplest code repeats every bit three times, and the receiver takes the majority of each triple. That survives one flip in every triple, but the rate is 1/3: two of every three bits sent are overhead.

![1 is repeated as 111, the channel flips the middle bit to give 101, and a majority vote corrects it back to 111](figures/repetition.svg)

The goal of this post is to survive one flip per block at a rate above 1/3.

## Three bits on a square

{{< cube widget="face-flip" m="2" caption="Blue corners hold data, yellow corners hold parity. Click a corner to flip its bit; hover over a side to see its corners." >}}

Name the corners of a square by 2-bit addresses, `00` to `11`, so that the two ends of every side differ in one bit. Remove corner `00`. The other 3 corners hold one bit each:

- **parity corners**: `10` and `01`, the corners with a single 1;
- **data corner**: `11`.

Each parity corner owns a **side**: the two corners that share its 1. The side of `10` is `10` and `11`, and the side of `01` is `01` and `11`. The rule is that every side holds an even number of 1s, so each parity corner copies the data bit: `1` is sent as `111`. That is the triple repetition code from above, drawn on a square.

The receiver counts the 1s on each side. A flipped bit makes every side it sits on odd. Corner `10` sits only on its own side, so only that side fails; corner `11` sits on both, so both fail. **The failing sides spell out the address of the flipped corner.** This gives the same answer as the majority vote.


Corner `00` is removed because it sits on no side: flipping it would change no count, so nobody could see it. Every other corner sits on a different, non-empty set of sides, and that set is its address.

Adding a dimension keeps this structure and raises the rate above 1/3.

## Seven bits on a cube

{{< cube widget="face-flip" m="3" fallback="figures/hamming_cube.png" alt="Hamming (7, 4) on the 3-cube" caption="Click a corner to flip its bit; hover over a face to see its corners." >}}

Add one dimension. On a cube with corner `000` removed, 7 corners hold one bit each:

- **parity corners**: `100`, `010` and `001`, the corners with a single 1;
- **data corners**: `011`, `101`, `110` and `111`.

Each parity corner now owns a **face**: the four corners that share its 1. The face of `100` is `100`, `101`, `110` and `111`. Every face must hold an even number of 1s. That sends 4 data bits in 7, a rate of 4/7 instead of 1/3. This is the Hamming (7, 4) code (R. W. Hamming, "Error detecting and error correcting codes", *Bell System Technical Journal*, 1950), drawn on a cube.

To encode, each parity corner counts the 1s on the rest of its face and adds a 1 if that count is odd. With data `1010` on `111`, `110`, `101`, `011`:

| Parity corner | Rest of its face | 1s | Parity bit |
| --- | --- | --- | --- |
| `100` | `101`, `110`, `111` | 1 + 0 + 1 = 2 | 0 |
| `010` | `011`, `110`, `111` | 0 + 0 + 1 = 1 | 1 |
| `001` | `011`, `101`, `111` | 0 + 1 + 1 = 2 | 0 |

Each face contains only one parity corner, so the three can be set independently.

Decoding works as on the square. Corner `101` sits on the faces of `100` and `001` but not on the face of `010`, so those two faces fail and the third passes: fail, pass, fail, or `101`.

Each added dimension adds one parity corner but doubles the number of corners: the square sends 1 data bit in 3, the cube 4 in 7. The next dimension continues the pattern.

## Longer blocks: the tesseract and beyond

The same construction works on the *m*-cube for every *m*. Remove corner 0…0, put parity on the *m* corners with a single 1, and data on the rest. Each parity corner owns the half of the cube whose corners share its 1. On the tesseract (*m* = 4), that half is a whole 3-cube: 15 corners, 4 of them parity and 11 data, which is Hamming (15, 11).

{{< cube widget="face-flip" m="4" caption="The tesseract: the inner cube holds the corners that start with 0, the outer cube those that start with 1. Each check now covers a whole 3-cube." >}}


| *m* | Code | Data bits *k* | Rate *k*/*n* |
| --- | --- | --- | --- |
| 3 | Hamming (7, 4) | 4 | 0.57 |
| 4 | Hamming (15, 11) | 11 | 0.73 |
| 5 | Hamming (31, 26) | 26 | 0.84 |
| 7 | Hamming (127, 120) | 120 | 0.94 |
| *m* | Hamming (2<sup>*m*</sup> − 1, 2<sup>*m*</sup> − *m* − 1) | 2<sup>*m*</sup> − *m* − 1 | → 1 |

Codes that place bits on the corners of an *m*-cube and check parity on subcubes are **Reed–Muller codes** (D. E. Muller, 1954; I. S. Reed, 1954). The code RM(*r*, *m*) has length 2<sup>*m*</sup>, and the Hamming code is RM(*m* − 2, *m*) with corner 0 removed, which is called **punctured**. Later posts use the rest of the family.

Every Hamming code fixes exactly one flip per block. The rate climbs toward 1, but a longer block is also more likely to hold two flips. At a 5% flip chance, Hamming (7, 4) loses 4.4% of blocks against 2.9% for triple repetition, but it sends 7 bits instead of 12:

{{< cube widget="channel" modes="raw,rep3,ham74" caption="The same 4 data bits sent three ways." >}}

## Why it works

### Codewords on the cube

Every corner except `000` holds one bit. A word is a **codeword** when every face holds an even number of 1s, which is the same as saying the XOR of the bits on every face is 0.

### Codeword + codeword is a codeword

Add two codewords *x* and *y* corner by corner, with XOR. Take any face, with corners \(c_1, \dots, c_4\). XOR can be regrouped freely, so

$$
\bigoplus_{i=1}^{4} (x \oplus y)[c_i]
= \Big(\bigoplus_{i=1}^{4} x[c_i]\Big) \oplus \Big(\bigoplus_{i=1}^{4} y[c_i]\Big)
= 0 \oplus 0 = 0.
$$

The face XOR of the sum is the XOR of the two face XORs, and both are 0. That holds for every face, so *x* ⊕ *y* is a codeword. The all-zeros word is a codeword too, since every face holds no 1s at all.

### Distance *d*

The **distance** between two words is the number of corners where they differ. A code's distance *d* is the smallest distance between any two of its codewords. Each flip moves the received word one step away from the codeword that was sent:

- up to *d* − 1 flips can't turn one codeword into another, so they are always **detected**;
- up to \(\lfloor (d-1)/2 \rfloor\) flips leave the received word closer to the sent codeword than to any other, so they can be **corrected**.

The corners where *x* and *y* differ are exactly the 1s of *x* ⊕ *y*, so the distance between them is the number of 1s in *x* ⊕ *y*:

$$
\operatorname{dist}(x, y) = \operatorname{ones}(x \oplus y).
$$

That turns *d* into a count of 1s:

- for two different codewords, *x* ⊕ *y* is a non-zero codeword, so their distance is at least the fewest 1s in a non-zero codeword;
- a non-zero codeword *w* is exactly as far from the all-zeros codeword as it has 1s, so that minimum is reached.

So *d* is the fewest 1s in any non-zero codeword,

$$
d = \min_{w \,\ne\, 0} \operatorname{ones}(w),
$$

the fewest `1`-bits we can place on the cube while keeping every check face even.

### *d* = 3 on the cube

A non-zero codeword needs at least three `1`-bits, and three are enough:

- **One `1`-bit is not enough.** Every corner except `000` sits on at least one check face, so a single `1` makes that face odd.
- **Two `1`-bits are not enough.** Two different corners differ in some bit position *i*, so the check face of position *i* holds one of them and not the other, making that face odd.
- **Three `1`-bits are enough.** Set a single data corner with two 1s in its address — `011` on the cube — to `1` and all other data corners to `0`, then encode. Corner `011` sits on exactly two check faces (`010` and `001`), so those two parity corners flip to `1` and the third (`100`) stays `0`. Every check face holds either 2 or 0 ones, giving a valid codeword with 1 data bit + 2 parity bits = 3 `1`-bits.

{{< cube widget="face-flip" m="3" message="0001" caption="Data `0001` (`011` = 1) sets parity corners `010` and `001` to 1, giving a valid codeword with three 1s. Hover over a face to check its count." >}}

So *d* = 3: the Hamming code can correct one flip, or detect up to two. The exact same argument works on the *m*-cube for every *m* ≥ 2 (using `0…011` and its two parity corners `0…010`, `0…001`).

### How the decoder finds the flip

To decode a received word, the receiver checks the XOR of the bits on each face (`0` = pass, `1` = fail), then XORs the parity corners (`100`, `010`, `001`) of the failing faces to get a single address — the **pattern** of failing faces.

This finds the flip because corner *c* sits on face *i* exactly when bit *i* of its address is 1. A face fails when an odd number of flipped corners sit on it, so XORing the parity corners of the failing faces gives the XOR of the flipped addresses:

$$
\text{pattern} = a_1 \oplus a_2 \oplus \cdots
$$

- **One flip** at *a*: the pattern is *a*. The decoder flips corner *a* back.
  *Example:* flip `101`. The faces of `100` and `001` fail and the face of `010` passes, so the pattern is `101`, and corner `101` is flipped back.
- **Two flips** at *a* and *b*: the pattern is *a* ⊕ *b*. It isn't 0, but it is the same pattern as a single flip at corner *a* ⊕ *b*.
  *Example:* flip `101` and `011`. The face of `001` holds both, so it stays even. The faces of `100` and `010` each hold one, so they fail. The pattern is `110` = `101` ⊕ `011`, exactly what a single flip at `110` would give. The decoder flips `110`, leaving `101`, `011` and `110` wrong. Those three form a codeword, so every face is even again, on the wrong codeword.

Flip two corners in a cube widget above, then press **Correct the pointed corner**, to see the two-flip case.

## The code

Store corner *c* at index *c* of an array. The pattern of failing faces, called the **syndrome**, is then the XOR of the indices that hold a 1:

```rust
/// Corner `c` holds `word[c]`; corner 0 is unused.
/// Bit i of the result is set when the face of corner 2^i is odd.
fn syndrome(word: &[bool]) -> usize {
    (1..word.len()).filter(|&c| word[c]).fold(0, |s, c| s ^ c)
}

/// Data sits on the corners with two or more 1s;
/// the parity corners 1, 2, 4, ... start at 0.
fn encode(word: &mut [bool]) {
    let s = syndrome(word);
    let mut p = 1;
    while p < word.len() {
        word[p] = s & p != 0; // make the face of p even
        p <<= 1;
    }
}

/// Corrects up to one flipped bit.
fn decode(word: &mut [bool]) {
    let s = syndrome(word);
    if s != 0 {
        word[s] ^= true;
    }
}
```

Each parity corner is the only parity corner on its own face, so setting one never disturbs another. Encoding and decoding each take one pass over the word. In the crate, `CubeCode::new(m, 1)` builds the same code.

## What's next

1. **More flips.** One flip per block is too few for long blocks or noisy channels. That needs a larger *d*: more parity, checked on smaller subcubes. That is the next post.
2. **Faster.** With one layer of checks, one pass is enough. With many layers, checking each subcube separately reads the same corners again and again.
