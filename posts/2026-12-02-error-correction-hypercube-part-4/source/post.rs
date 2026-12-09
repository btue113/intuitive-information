/// The 15 corners of the tesseract sit on a ring: position i holds corner RING[i].
pub const N: usize = 15;
/// Line l holds the positions l, l + 4, l + 12 and l + 13, counted around the ring.
pub const LINE: [usize; 4] = [0, 4, 12, 13];
/// One codeword with five 1s, at positions 0, 4, 6, 7 and 8.
pub const SEED: [bool; 9] = [true, false, false, false, true, false, true, true, true];

/// Data goes on positions 8..15; positions 0..8 are parity.
///
/// Example, data 1011001:
///   out: [0, 1, 0, 0, 0, 0, 1, 1,   1, 0, 1, 1, 0, 0, 1]
pub fn encode(data: &[bool; 7]) -> [bool; N] {
    let mut rest = [false; N];
    rest[8..].copy_from_slice(data);
    // clear positions 14 down to 8 with rotated copies of SEED;
    // what is left on positions 0..8 is the parity
    for top in (8..N).rev() {
        if rest[top] {
            for (j, &bit) in SEED.iter().enumerate() {
                rest[top - 8 + j] ^= bit;
            }
        }
    }
    let mut word = rest;
    word[8..].copy_from_slice(data);
    word
}

/// failing[l] is true when line l holds an odd number of 1s.
pub fn failing_lines(word: &[bool; N]) -> [bool; N] {
    std::array::from_fn(|l| LINE.iter().fold(false, |odd, d| odd ^ word[(l + d) % N]))
}

/// How many of the 4 lines through position c fail.
pub fn fail_count(failing: &[bool; N], c: usize) -> usize {
    LINE.iter().filter(|&&d| failing[(c + N - d) % N]).count()
}

/// Corrects up to 2 flips. Returns false when it gives up.
///
/// Example, the codeword above with positions 3 and 10 flipped:
///   in:   [0, 1, 0, 1, 0, 0, 1, 1,   1, 0, 0, 1, 0, 0, 1]
///   fail counts: position 3 has 3, position 10 has 3, every other has 2 or fewer
///   out:  [0, 1, 0, 0, 0, 0, 1, 1,   1, 0, 1, 1, 0, 0, 1], true
pub fn decode(word: &mut [bool; N]) -> bool {
    for _ in 0..=4 {
        let failing = failing_lines(word);
        if !failing.contains(&true) {
            return true; // every line is even: a codeword
        }
        // the corner with the most failing lines; ties go to the highest position
        let worst = (0..N).max_by_key(|&c| fail_count(&failing, c)).unwrap();
        if fail_count(&failing, worst) < 3 {
            return false; // no corner has a majority of failing lines
        }
        word[worst] ^= true;
    }
    false // more than 4 flips: too far from the received word
}

/// The same checks on a packed word: position i at bit i of a u16.
pub fn rotl(x: u16, by: usize) -> u16 {
    ((x << by) | (x >> (N - by))) & 0x7fff
}
/// Bit l is set when line l fails.
pub fn failing_lines_packed(word: u16) -> u16 {
    LINE.iter().fold(0, |f, &d| f ^ rotl(word, (N - d) % N))
}
/// Bit c is set when 3 or more of the lines through position c fail.
pub fn majority_packed(failing: u16) -> u16 {
    let [a, b, c, d] = LINE.map(|d| rotl(failing, d));
    (a & b & c) | (a & b & d) | (a & c & d) | (b & c & d)
}
