---
title: "Catching cheaters faster: three shortcuts on the hypercube (part 3)"
date: 2026-10-15
draft: true
slug: hamming-hypercube-part-3
part: 3
description: "Same trick, faster hands. Three shortcuts make my 2013 decoder up to hundreds of times faster without changing a single answer: all the checks in one sweep, 64 corners per step, and one voting plan per layer."
tags: [error-correcting-codes, reed-muller, hypercube, algorithms]
# Not part of the original series (which is parts 1-2 only). Kept as source notes for the
# rewrite in "Error correction on the hypercube"; never built or listed.
build:
  render: never
  list: never
  publishResources: false
---

*Part 2 explained the trick as my 2013 program does it. This post keeps the trick exactly as it is and makes the magician faster: three shortcuts, and how you might think of them yourself. Every answer stays the same as the 2013 program's, down to the last bit.*

## The magician is slow: three habits on the 3-cube

On a 3-cube or a tesseract nobody notices. But the same program also runs the 15-cube version, which seats 32,767 people and catches up to 127 cheaters, and there the 2013 algorithm (ported line for line to Rust) takes about a fifth of a second to fix every damaged block.

To see where the time goes, you don't need a 15-cube or even a tesseract. Look at Part 1's 7-seat cube (`CubeCode(3, 1)`, Hamming `(7, 4)`):

* **4 secret corners** have two or three `1`s in their name: `110, 111, 011, 101` (audience members 1, 2, 3, 4 from Part 1). Suppose they hold Part 1's secrets: **`1, 0, 1, 1`**.
* **3 parity corners** have a single `1`: `100, 010, 001` (members 5, 6, 7, all holding **`0`** here). Each watches one 4-corner face of the cube.
* Suppose seat **`101`** (member 4) cheats and flips its bit from `1` to **`0`**, so the 7 seats now hold:
  ```
  corner:    110   111   011   101 (cheated!)   100   010   001
  bit held:   1     0     1     0                0     0     0
  ```

Watch what the 2013 program actually does on this tiny cube:

1. **It checks (and encodes) every face from scratch, re-adding shared edges.**
   To check the 3 parity faces, the 2013 loop walks all 4 corners of each face separately and adds the **bits** sitting at those corners:
   ```
   Back face   (group of 100):  bits at (100, 101, 110, 111)  →  0 + 0 + 1 + 0 = 1 (odd → fails!)
   Bottom face (group of 010):  bits at (010, 011, 110, 111)  →  0 + 1 + 1 + 0 = 2 (even → passes)
   Right face  (group of 001):  bits at (001, 011, 101, 111)  →  0 + 1 + 0 + 0 = 1 (odd → fails!)
   ```
   Look at the repeated work:
   * Both the Back face (`100`) and Bottom face (`010`) contain the horizontal edge **`110–111`**, so the program adds `bit[110] + bit[111]` **twice**.
   * Both the Back face (`100`) and Right face (`001`) contain the vertical edge **`101–111`**, so it adds `bit[101] + bit[111]` **twice**.
   * Corner **`111`** sits in all three faces, so `bit[111]` gets read **3 times** (12 reads for 7 seats).

   On Part 2's tesseract (`CubeCode(4, 2)`), checking the 10 groups reads 15 seats **56 times**; on a 15-cube, about **13 million times**.

2. **It walks each voting edge (or subcube) one corner at a time.**
   Once the face check sees a cheater, each weight-2 secret corner (`110, 101, 011`) asks its **3 parallel edges** to vote. For corner `110`, the 3 horizontal edges are `110–111`, `100–101`, and `010–011`. To get each vote, the 2013 program loops over the two corners of that edge one by one:
   ```
   vote 1 (edge 110–111):  read bit[110] (1), read bit[111] (0)  →  1 + 0 = 1 (odd  → says 1)
   vote 2 (edge 100–101):  read bit[100] (0), read bit[101] (0)  →  0 + 0 = 0 (even → says 0, spoiled by 101!)
   vote 3 (edge 010–011):  read bit[010] (0), read bit[011] (1)  →  0 + 1 = 1 (odd  → says 1)
   ```
   Walking 2 corners per vote looks harmless on a 3-cube. On the 15-cube (`CubeCode(15, 7)`), each voting subcube has **128 corners**, and every secret corner in the first layer asks **255 subcubes**—so the inner loop walks `255 × 128 = 32,640` corners one by one just to decode a *single* secret bit.

3. **It builds and stores a separate list of voting edges for every secret corner.**
   Before decoding a single bit, the 2013 constructor walks the cube and allocates a separate list of voters for every secret corner:
   ```
   corner 110's list:  [ edge 110–111,  edge 100–101,  edge 010–011 ]
   corner 101's list:  [ edge 101–111,  edge 100–110,  edge 001–011 ]
   corner 011's list:  [ edge 011–111,  edge 010–110,  edge 001–101 ]
   ```
   On the 3-cube that's 3 tiny lists. On the 15-cube it's **16,384 separate heap-allocated lists**, taking 20 milliseconds (in the line-for-line port) before the decoder even starts.

None of these three habits is part of the trick. They're just how the magician moves his hands. Let's speed them up one at a time—first on the 3-cube, then on the tesseract.

## Shortcut 1: all the checks at once

Why did checking the 3-cube's faces (`100`, `010`, `001`) repeat work? Because each face summed its 4 corners on its own instead of reusing the edges its neighbors had already summed.

What if we do **3 edge passes**—one along each axis of the cube (`horizontal`, `vertical`, `depth`)? In each pass, every corner whose address has a **`0`** in that axis adds in the **bit** of its neighbor whose address has a **`1`** in that axis (keeping `0` for even, `1` for odd):

![The 3-pass edge sweep on the 3-cube: 3 parallel additions per pass](figures/cube3_slow_vs_sweep.png)

Watch the bits inside the circles across the 3 passes (starting from `bit[110]=1, bit[011]=1`, and `0` everywhere else because `101` cheated):

1. **Pass 1 — horizontal edges (right → left, right digit `..1` into `..0`):**
   Each left-side corner (`..0`) adds in the bit of its right-side neighbor (`..1`):
   * **Corner `110`** adds `bit[111]`: `1 + 0 = 1` *(now holds the sum of shared edge `110–111`!)*
   * **Corner `100`** adds `bit[101]`: `0 + 0 = 0` *(now holds the sum of edge `100–101`)*
   * **Corner `010`** adds `bit[011]`: `0 + 1 = 1` *(now holds the sum of edge `010–011`)*

2. **Pass 2 — vertical edges (bottom → top, middle digit `.1.` into `.0.`):**
   Each top corner (`.0.`) adds in the current bit of its bottom neighbor (`.1.`):
   * **Corner `100`** adds `bit[110]`: `0 + 1 = 1` → **Back face (`100`) is DONE!**
     *(Why? Because `100` already held `100–101` and `110` already held `110–111`, so one addition combines all 4 corners of the Back face!)*
   * **Corner `101`** adds `bit[111]`: `0 + 0 = 0` *(now holds the sum of shared vertical edge `101–111`!)*
   * **Corner `001`** adds `bit[011]`: `0 + 1 = 1` *(now holds the sum of vertical edge `001–011`)*

3. **Pass 3 — depth edges (back → front, left digit `1..` into `0..`):**
   Each front corner (`0..`) adds in the current bit of its back neighbor (`1..`):
   * **Corner `010`** adds `bit[110]`: `1 + 1 = 0` (even) → **Bottom face (`010`) is DONE!** *(reuses `110`'s sum from Pass 1!)*
   * **Corner `001`** adds `bit[101]`: `1 + 0 = 1` (odd) → **Right face (`001`) is DONE!** *(reuses `101`'s sum from Pass 2!)*
   * **Corner `011`** adds `bit[111]`: `1 + 0 = 1` *(now holds the sum of depth edge `011–111`)*

Look at what the 7 circles hold at the end of Pass 3:
* The 3 parity corners (`100, 010, 001`) hold **`1, 0, 1`**—the exact 3 face checks, spelling **`101`** as the cheater!
* The 3 weight-2 secret corners (`110, 101, 011`) hold the parities of their own edges with `111`. These are the **switches**, the answers to Part 2's edge questions; we'll meet them again below.
* And the order of the 3 passes doesn't even matter: you can sweep vertical first, then horizontal, then depth, and the final numbers are identical.

Now step up to Part 2's tesseract (`CubeCode(4, 2)`), where the cube group of `0010` holds 8 corners (`0010, 0011, 0110, 0111, 1010, 1011, 1110, 1111`), containing the square groups of `0110, 0011, 1010` and the edge groups of the secrets. When Part 2 checked the ten groups one by one, it did 56 reads for 15 seats. With four edge passes—one per direction of the tesseract—every parity corner holds the sum of its whole group in `4 × 7 = 28` additions:

![All ten checks at once: four passes over the edges](figures/sweep.gif)

![The last frame: the same six failing groups as part 2](figures/sweep_final.png)

The six failing groups are exactly Part 2's fingerprint. On a 15-cube, adding up every corner's group one by one takes about 13 million additions, and the passes take about 250,000.

Why does it work in any dimension? Follow one corner (`0010` on the tesseract). Each pass, a corner adds in its neighbor's sum, but only toward corners with more 1s, never fewer. So the area it has added up grows from a corner, to an edge, to a square, to a cube, and it can only grow inside its own group:

![Corner 0010's sum grows from an edge to its whole cube](figures/grow.png)

### Running it backwards: one sweep checks, the same sweep builds

The passes have one more property that I love: **do the sweep twice and you're back where you started.** In one pass, a corner adds in its neighbor's bit; do the same pass again and it adds the exact same bit a second time—and in even/odd arithmetic, adding something twice cancels out (`b + a + a = b`). Passes in different directions (or dimensions) don't get in each other's way, so the whole sweep is its own inverse.

That means a single sweep is a two-way bridge between two views of the cube:

```
  View A: Seating on the cube                      View B: Switches & Group Checks
 ┌──────────────────────────────┐   1 sweep    ┌─────────────────────────────────────┐
 │ Secret corners = Secret bits │ ───────────► │ Secret corners = Edge switches      │
 │ Parity corners = Parity bits │              │ Parity corners = Group checks (0!)  │
 └──────────────────────────────┘ ◄─────────── └─────────────────────────────────────┘
                                  1 more sweep
                                 (exact same!)
```

* **Going left → right (1 sweep checks a codeword):** Start with a valid codeword on the cube (View A) and run **1 sweep**. Every parity corner now holds its group check (`0` if clean), and every secret corner holds its **switch** (the answer to Part 2's edge question).
* **Going right → left (1 sweep builds a codeword from switches):** If you already have the switches (for instance, after the voter finishes in `decode`, or in Part 4 & 5's polar encoder) and `0` at the parity corners (View B), running **1 sweep** turns those switches back into the codeword on the cube (View A)!

What about Part 1 and Part 2's encoder (`encode`), where the audience members at the secret corners want their **final seats on the cube (View A)** to display their chosen secret bits (`1, 0, 1, 0`) directly?
There we know the secret corners in **View A** (`1, 0, 1, 0`), and we know the parity rule in **View B** (*"every group check must be `0`"*). So `encode` simply hops from View A to View B and back—**two sweeps**:

![Encoding 1010 on the 3-cube with two sweeps](figures/encode_cube3.png)

1. **Start in View A (secrets only):** Take a new message, `1010`, written in the program's order (`111, 110, 101, 011`) rather than Part 1's member order. Put those 4 secrets on their corners and `0` at the parity corners `100, 010, 001`.
2. **Sweep 1 (View A → View B, find the switches):**
   * Because `bit[111] = 1`, each weight-2 secret corner (`110, 101, 011`) adds `bit[111]` and turns into its **switch** (`1, 0, 1`).
   * Meanwhile, parity corners `100, 010, 001` show `0, 1, 0` (the Bottom face `010` is currently odd).
3. **Enforce even groups in View B:** Write `0` on `100, 010, 001` (since every valid codeword must have `0` at the group checks in View B), while keeping the switches (`1, 1, 0, 1`) on the secret corners.
4. **Sweep 2 (View B → View A, build the codeword):** Run the exact same sweep a second time:
   * Each weight-2 secret corner adds `bit[111]` (`1`) a second time, cancelling Sweep 1 so the **original secrets (`1, 0, 1, 0`) come back untouched**!
   * And the switches push **`0, 1, 0`** onto `100, 010, 001`—the exact parity bits needed to make all three faces even!

Here is the exact same two-sweep encoder on Part 2's tesseract (`10110` → `101100011000110`):

![Encoding 10110 with two sweeps](figures/encode.png)

The same sweep shows up two more times in the decoder: stripping a layer's decoded answers out of the remaining corners is one sweep, and turning edge switches back into secret bits is another. When the corners are stored in plain binary order (`000` at index 0 up to `111` at index 7), this one 10-line loop in Rust (`superset_xor`) does all four jobs—checking, encoding, stripping, and recovering the secret bits:

```rust
fn superset_xor(values: &mut [bool]) {
    let mut half = 1; // pass step size: 1 (horizontal), 2 (vertical), 4 (depth), ...
    while half < values.len() {
        for block in values.chunks_exact_mut(2 * half) {
            let (lower, upper) = block.split_at_mut(half);
            for (a, b) in lower.iter_mut().zip(upper) {
                *a ^= *b; // 0-side corner adds in its 1-side neighbor (+half spots away)
            }
        }
        half *= 2;
    }
}
```

(In coding theory and combinatorics, this pass-by-pass sweep is a classic: it is the **fast Möbius / Reed–Muller butterfly transform** on the Boolean cube—the exact same butterfly that Part 4 will use for soft list decoding and polar codes. See references 3 and 5: the same sweep turns a truth table into its polynomial, and encodes polar codes.)

## Shortcut 2: flattening the cube into one row of bits

The votes are still left. When a cheater is present, each secret corner asks its parallel voting edges (2 corners on the 3-cube), voting squares (4 corners on the 15-seat Hamming tesseract below), or voting subcubes (128 corners on the 15-cube) to vote, and each vote is the **XOR (even/odd sum) of the bits sitting at that voting cube's corners**.

First, how do we know which corners belong to a secret corner's voting cubes?
Look at the secret corner's binary name and replace its **`0`s with blanks (`_`)**:
* On the 3-cube (`CubeCode(3, 1)`), secret corner **`101`** has one `0` in the middle → **`1_1`**.
* On the 15-seat Hamming tesseract (`CubeCode(4, 1)`), secret corner **`1010`** has two `0`s (2nd and 4th digits) → **`1_1_`**.

Every parallel voting cube for that secret corner keeps the **blanks (`_`) in the exact same places**, and every corner inside a voting cube is the sum of two binary numbers:
1. **The offset (`base`) — put `0` in every blank (`_`):**
   To pick which parallel voting cube you are on, put a non-zero combination (`11`, `10`, or `01`) into the non-blank positions (marked `*`) and **`0` in every blank `_`** (all zeros is skipped: that cube would contain the empty corner `000`). That binary number is the voting cube's **starting corner (`base`)**:
   * For **`101` (`*_*`)**: the 3 parallel vertical edges are **`1_1`** (`base = 101₂ = 5`), **`1_0`** (`base = 100₂ = 4`), and **`0_1`** (`base = 001₂ = 1`).
   * For **`1010` (`*_*_`)**: the 3 parallel squares are **`1_1_`** (`base = 1010₂ = 10`), **`1_0_`** (`base = 1000₂ = 8`), and **`0_1_`** (`base = 0010₂ = 2`).
2. **The blank offsets (`lanes`) — fill the blanks (`_`) with `0`s and `1`s while keeping `0` everywhere else:**
   * For **`*_*`** (`0_0`), filling `_` with `0` and `1` gives `000₂ = 0` and `010₂ = 2` → **spots `{0, 2}`**.
   * For **`*_*_`** (`0_0_`), filling `_ _` with `00, 01, 10, 11` gives `0000₂ = 0`, `0001₂ = 1`, `0100₂ = 4`, `0101₂ = 5` → **spots `{0, 1, 4, 5}`**.

Now look at how the corners of **any** parallel voting cube are formed: you simply **add the offset `base` to each of the blank spots in `lanes`**!
* For **`101` (`*_*`, blank spots `{0, 2}`)**:
  * Edge **`0_1`** (`base = 001₂ = 1`): corners are at spots `{0 + 1, 2 + 1}` = **`{1, 3}`** (`001, 011`)
  * Edge **`1_0`** (`base = 100₂ = 4`): corners are at spots `{0 + 4, 2 + 4}` = **`{4, 6}`** (`100, 110`)
  * Edge **`1_1`** (`base = 101₂ = 5`): corners are at spots `{0 + 5, 2 + 5}` = **`{5, 7}`** (`101, 111`)
* For **`1010` (`*_*_`, blank spots `{0, 1, 4, 5}`)**:
  * Square **`0_1_`** (`base = 0010₂ = 2`): corners are at spots `{0+2, 1+2, 4+2, 5+2}` = **`{2, 3, 6, 7}`**
  * Square **`1_0_`** (`base = 1000₂ = 8`): corners are at spots `{0+8, 1+8, 4+8, 5+8}` = **`{8, 9, 12, 13}`**
  * Square **`1_1_`** (`base = 1010₂ = 10`): corners are at spots `{0+10, 1+10, 4+10, 5+10}` = **`{10, 11, 14, 15}`**

### How a CPU does that in a few instructions

Instead of looping over those corner spots one by one, we pack the received bits of the corners in **plain binary order** (`000` at bit 0 up to `111` at bit 7) into a single CPU integer `word` (an 8-bit byte on the 3-cube, a 16-bit integer on the tesseract, or 64-bit `u64` words on larger cubes)—the exact order `superset_xor` already uses:

![Corner 110's 3 voting edges on the 3-cube and as 2-bit masks on an 8-bit row](figures/row_cube3.png)

Why does packing in binary order make voting so fast?
1. **The blank spots `{0, 1}`, `{0, 2}`, or `{0, 4}` become one bitmask `lanes`**—an integer with **`1`s at those exact blank spots** and **`0`s (drawn as `.`) everywhere else**:
   * **Corner `110` (`11_`, blank at the `1`s place, stride `+1`)**: blank spots are `{0, 1}` → `lanes` is **`11`**.
   * **Corner `101` (`1_1`, blank at the `2`s place, stride `+2`)**: blank spots are `{0, 2}` (spot 1 is skipped!) → `lanes` is **`1.1`**.
   * **Corner `011` (`_11`, blank at the `4`s place, stride `+4`)**: blank spots are `{0, 4}` (spots 1, 2, 3 are skipped!) → `lanes` is **`1...1`**.
2. **Adding `+base` to every bit position in `lanes` is a single bit-shift: `lanes << base`!**
   In a binary integer, shifting a bitmask by `base` (`lanes << base`, where `base` is the decimal value of the starting corner, like `001₂ = 1`, `100₂ = 4`, or `101₂ = 5`) moves every `1` at bit position `p` to bit position **`p + base`**:
   ```
   spot in byte:                  0     1     2     3     4     5     6     7
   corner name:                  000   001   010   011   100   101   110   111
   ---------------------------------------------------------------------------
   base mask `lanes` (0_0):       1     .     1     .     .     .     .     .   spots {0, 2}
   edge 0_1 (base = 001₂ = 1):    .     1     .     1     .     .     .     .   lanes << 1  → spots {0+1, 2+1} = {1, 3}
   edge 1_0 (base = 100₂ = 4):    .     .     .     .     1     .     1     .   lanes << 4  → spots {0+4, 2+4} = {4, 6}
   edge 1_1 (base = 101₂ = 5):    .     .     .     .     .     1     .     1   lanes << 5  → spots {0+5, 2+5} = {5, 7}
   ```
3. **Bitwise `AND` + `popcount` XORs all the selected corners at once:**
   * **`word & (lanes << base)`** zeroes out every corner in `word` except the corners of that voting cube,
   * **`.count_ones()` (`popcount`)** counts how many of those corners hold a `1` in one CPU instruction,
   * **`& 1`** checks if that count is odd (`1`) or even (`0`)—giving the **XOR of all corners in that voting cube**!

*(Packing bits in binary order, popcount, and stepping through subsets are classic bit tricks; see Knuth, reference 2.)*

![All three voting directions on the 3-cube as stride-1 (11), stride-2 (1.1), and stride-4 (1...1) masks](figures/row_strides_cube3.png)

*(Why not Gray code, `000, 001, 011, 010, …`? Its left-digit edges sit 7, 5, 3 and 1 spots apart, so no single `lanes` mask fits them. Binary order, or any reshuffle of its digits, keeps one `lanes` mask per pattern of blanks, shifted to each voting cube's `base` with `lanes << base`.)*

Now step up from 1D voting edges (2 corners) to **2D voting faces (4-corner squares)** on a tesseract (`0000` to `1111`, packed into a 16-bit number). Part 2's tesseract (`CubeCode(4, 2)`) won't do: its secrets have three or four `1`s, so they still vote with edges. Take instead the 15-seat Hamming code `CubeCode(4, 1)`, whose only parity corners are the four with a single `1`. Its secrets with two `1`s vote with squares:
* **Corner `1100` (`11__`, blanks in the `2`s and `1`s places):**
  * Filling `__` in `00__` gives blank spots **`{0, 1, 2, 3}`**—four spots in a row, so `lanes` is **`1111`**.
  * Its 3 parallel voting squares are `01__` (`base = 0100₂ = 4`), `10__` (`base = 1000₂ = 8`), and `11__` (`base = 1100₂ = 12`), which are just **`lanes << 4`** (spots 4–7), **`lanes << 8`** (spots 8–11), and **`lanes << 12`** (spots 12–15)!
* **Corner `1010` (`1_1_`, blanks in the `4`s and `1`s places):**
  * Filling `_ _` in `0_0_` gives blank spots **`{0, 1, 4, 5}`** (spots 2 and 3 are skipped in between), so `lanes` is **`11..11`**.
  * Its 3 parallel voting squares are `0_1_` (`base = 0010₂ = 2`), `1_0_` (`base = 1000₂ = 8`), and `1_1_` (`base = 1010₂ = 10`), which are just **`lanes << 2`** (spots `{2, 3, 6, 7}`), **`lanes << 8`** (spots `{8, 9, 12, 13}`), and **`lanes << 10`** (spots `{10, 11, 14, 15}`)!

![2D voting faces on the tesseract as 4-bit masks (1111 and 11..11) slid along a 16-bit row](figures/row.png)

* Every blank (`_`) you add doubles the corners inside `lanes`: **1 blank** (an edge) is 2 bits, **2 blanks** (a square) is 4 bits, **3 blanks** (a 3D cube) is 8 bits, and **6 blanks in the right six digits** (a 6D voting subcube) is **64 bits**—one 64-bit CPU word! On the 15-cube (`32,768` corners = `512` words of 64 bits), each voting subcube has 128 corners. Corners that differ only in their right six digits share a word, so the decoder XORs the subcube's words together and finishes with one `AND` + `popcount`, instead of walking 128 corners one by one.

Here is the Rust code in `CubeCode::vote` that builds `lanes` from the blanks (`_`) and scores each voting cube at `base`:

```rust
// 1. Find the blanks `_` (`free` has 1s wherever the secret corner `fixed` has 0s):
//    Start with spot 0 (`lanes = 1`), and for each blank `_` among the low six digits
//    (`shift` = 1, 2, 4, 8, 16, or 32), filling that blank with 0 keeps `lanes` and
//    filling it with 1 adds `+shift` (`lanes << shift`):
let free = (self.cw_len as u32) ^ fixed;
let mut lanes = 1u64;
let mut low_free = free & 63;
while low_free != 0 {
    let shift = low_free & low_free.wrapping_neg(); // place value of next blank `_` (1, 2, 4, ...)
    lanes |= lanes << shift;                        // add `+shift` to every spot in `lanes`
    low_free ^= shift;
}

// 2. For each parallel voting group (starting at corner `base`, where all blanks `_` are 0),
//    `lanes << (base & 63)` adds `+base` to every spot (`& 63` is base's spot inside its
//    64-bit word), `& parity_word` keeps only those corners (`parity_word` is the XOR of
//    every word the group touches), and `count_ones() & 1` XORs them:
let parity = (parity_word & (lanes << (base & 63))).count_ones() & 1 != 0;
```

## Shortcut 3: one voting plan per layer

Look at the two ingredients in `lanes << (base & 63)` above: Shortcut 2 built `lanes` from the secret corner's **`0`s** (the blanks `_`). How do we get each parallel voting cube's starting corner **`base`** without storing a separate list of voting cubes for every secret corner?

In 2013, the constructor pre-built and saved a separate list of voting cubes on the heap for every single secret corner:
* For `110` (`**_`), starting corners **`base = [110, 010, 100]`**
* For `101` (`*_*`), starting corners **`base = [101, 001, 100]`**
* For `011` (`_**`), starting corners **`base = [011, 001, 010]`**

Look at how those three lists are formed from each secret corner (called `fixed` in the code), and bold the two `*` positions (where `fixed` itself has `1`s):

| Shared 2-digit plan (`* *`) | What it flips in `fixed` | **`110`** (`1`s at `100, 010`) | **`101`** (`1`s at `100, 001`) | **`011`** (`1`s at `010, 001`) |
| :---: | :--- | :---: | :---: | :---: |
| **`11`** | flip **neither** `1`-bit | **`11`**`0` *(edge 110–111)* | **`1`**`0`**`1`** *(edge 101–111)* | `0`**`11`** *(edge 011–111)* |
| **`01`** | flip the **left** `1`-bit to `0` | **`01`**`0` *(edge 010–011)* | **`0`**`0`**`1`** *(edge 001–011)* | `0`**`01`** *(edge 001–101)* |
| **`10`** | flip the **right** `1`-bit to `0` | **`10`**`0` *(edge 100–101)* | **`1`**`0`**`0`** *(edge 100–110)* | `0`**`10`** *(edge 010–110)* |

Every starting corner `base` is just **`fixed` with zero, one, or more of its own `1`-bits flipped to `0`** (but never all of them)!
And every weight-2 corner on the 3-cube flips its `1`-bits in the **exact same order (`11, 01, 10`)**.

The exact same rule holds on the tesseract (`CubeCode(4, 2)`), where the four corners with three `1`s (`1110, 1101, 1011, 0111`) all share the single 3-digit plan `111, 011, 101, 110, 001, 010, 100` (flip none, flip one `1`-bit, then flip two `1`-bits):

![One voting plan per layer](figures/pattern.png)

That turns finding `base` into two small bit-manipulation steps on the fly inside `CubeCode::vote`:

1. **Pull out `fixed`'s individual `1`-bits into a tiny array `positions[0..weight]`:**
   * For `fixed = 101`, `positions = [001, 100]` *(its two `1`-bits, from right to left)*
   * For `fixed = 110`, `positions = [010, 100]`
   * For `fixed = 011`, `positions = [001, 010]`
2. **Generate each `base` by XOR-flipping the chosen `positions` out of `fixed`:**
   * Vote 1 (flip none, `complement = 00₂`): `base = fixed` (`101`)
   * Vote 2 (flip `positions[1]`, `complement = 10₂`): `base = fixed ^ positions[1]` (`101 ^ 100 = 001`)
   * Vote 3 (flip `positions[0]`, `complement = 01₂`): `base = fixed ^ positions[0]` (`101 ^ 001 = 100`)

Here is the Rust code in `CubeCode::vote` that does those two steps:

```rust
// 1. Pull out each '1' bit of `fixed` into `positions[0..weight]`
//    (for `fixed = 0b101`, `positions` gets `[0b001, 0b100]`):
let mut positions = [0u32; MAX_DIMS as usize];
let mut remaining = fixed;
let mut weight = 0;
while remaining != 0 {
    let position = remaining & remaining.wrapping_neg(); // lowest remaining '1' bit
    positions[weight] = position;
    weight += 1;
    remaining ^= position;
}

// 2. Walk the shared plan for this layer (`voter_complements[weight]`),
//    flipping the selected '1' bits of `fixed` to `0` to get each voting cube's `base`:
for &complement in &self.voter_complements[weight] {
    let mut base = fixed;
    let mut zeros = complement; // which of `fixed`'s 1-bits to flip to 0
    while zeros != 0 {
        base ^= positions[zeros.trailing_zeros() as usize];
        zeros &= zeros - 1;
    }
    // ... now score the voting cube at `base` using `lanes << (base & 63)` from Shortcut 2!
}
```

*(Why store the plan instead of generating it? Every corner asks the same number of copies—7 here, 255 on the 15-cube—in a fixed order: more `1`s first, then a set tie-break. A heavier corner like `1111` has 15 copies to choose from and uses only the first 7. Generating that order on the fly is fiddly; storing it once per layer in `voter_complements[weight]` is cheap.)*

Instead of building a list of cubes for every secret corner, the program keeps one short plan per layer. For the 15-cube code that catches 127 cheaters, that's 8 plans instead of 16,384 lists, and getting ready for the show takes 57 microseconds instead of 20 milliseconds.

*(The plan is just Reed's 1954 majority vote, reference 4, stored once per layer instead of once per corner.)*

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

The shortcuts live in the [Rust port of ECC-HyperCube](https://github.com/btue113/ECC-HyperCube). The plain version, line for line the 2013 algorithm, is kept under the tag `v0.2-plain-port` if you want to compare the two. The timings above are for tag `v0.3.0`, the commit that adds these three shortcuts; later features (soft decoding, CRC) make setup and clean checks somewhat slower on the main branch.

## References

1. Bui, T. (2026). Catching three cheaters with a tesseract: Reed–Muller codes on the hypercube (part 2). *Intuitive Information*.
2. Knuth, D. E. (2011). *The Art of Computer Programming, Volume 4A: Combinatorial Algorithms, Part 1*. Section 7.1.3, Bitwise tricks and techniques (sideways addition, i.e. popcount, and stepping through subsets).
3. [Algebraic normal form](https://en.wikipedia.org/wiki/Algebraic_normal_form), Wikipedia: turning a truth table into its polynomial is the same adding-up, done there with a table of XOR passes.
4. Reed, I. S. (1954). A class of multiple-error-correcting codes and the decoding scheme. *Transactions of the IRE Professional Group on Information Theory*, 4(4), 38–49. The majority-vote decoder that all three shortcuts speed up.
5. Arıkan, E. (2009). Channel polarization: A method for constructing capacity-achieving codes for symmetric binary-input memoryless channels. *IEEE Transactions on Information Theory*, 55(7), 3051–3073. The same butterfly sweep, as the polar-code encoder.
