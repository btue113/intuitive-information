//! Complete, self-contained Rust code for Part 5.1 (Soft scores and the fast
//! Walsh-Hadamard transform), plus exhaustive verification tests.
//!
//! Run from the post folder:
//!   rustc -O --edition=2021 source/post.rs -o /tmp/fwht_check && /tmp/fwht_check

// =========================================================================
// Printable code for Part 5.1
// =========================================================================

/// Fast Walsh-Hadamard transform (in place).
/// One pass per axis of the cube: replaces each pair (x, y) with (x + y, x - y).
/// After m passes, buf[a] is the agreement score of flip-recipe `a`.
fn fwht(buf: &mut [f32]) {
    let mut half = 1;
    while half < buf.len() {
        for block in buf.chunks_exact_mut(2 * half) {
            let (lo, hi) = block.split_at_mut(half);
            for (x, y) in lo.iter_mut().zip(hi.iter_mut()) {
                (*x, *y) = (*x + *y, *x - *y);
            }
        }
        half *= 2;
    }
}

/// Build the codeword for flip-recipe `a`, optionally flipped (`invert = true`).
/// Corner `x` is 1 when `x` crosses an odd number of `a`'s flipped axes.
fn pattern(len: usize, a: usize, invert: bool) -> Vec<bool> {
    (0..len)
        .map(|x| ((a & x).count_ones() & 1 != 0) ^ invert)
        .collect()
}

/// Exact maximum-likelihood decoder for any first-order Reed-Muller code RM(1, m)
/// — including (4, 3), (8, 4), (16, 5), and Mariner 9's (32, 6).
/// Drops straight into Part 5's `Subtree::FirstOrder` arm.
/// Returns `(closest_codeword, disagreement_cost)`.
fn decode_first_order(tallies: &[f32]) -> (Vec<bool>, f32) {
    let total: f32 = tallies.iter().map(|t| t.abs()).sum();
    let mut h = tallies.to_vec();
    fwht(&mut h);

    // Largest |h[a]| = highest agreement score = lowest disagreement cost.
    let (best_a, &best_h) = h
        .iter()
        .enumerate()
        .max_by(|a, b| a.1.abs().total_cmp(&b.1.abs()))
        .unwrap();

    let invert = best_h < 0.0;
    let cost = (0.5 * (total - best_h.abs())).max(0.0);
    (pattern(tallies.len(), best_a, invert), cost)
}

/// Return the `k` cheapest `(cost, codeword)` candidates of RM(1, m) at once.
/// Part 6's list decoder plugs directly into this step whenever a cube folds down
/// to a first-order subcube.
fn top_k_first_order(tallies: &[f32], k: usize) -> Vec<(f32, Vec<bool>)> {
    let total: f32 = tallies.iter().map(|t| t.abs()).sum();
    let mut h = tallies.to_vec();
    fwht(&mut h);

    let mut cands = Vec::with_capacity(2 * tallies.len());
    for (a, &ha) in h.iter().enumerate() {
        cands.push(((0.5 * (total - ha)).max(0.0), a, false));
        cands.push(((0.5 * (total + ha)).max(0.0), a, true));
    }
    cands.sort_by(|x, y| x.0.total_cmp(&y.0));
    cands.truncate(k);
    cands
        .into_iter()
        .map(|(cost, a, inv)| (cost, pattern(tallies.len(), a, inv)))
        .collect()
}

// =========================================================================
// Verification tests
// =========================================================================

fn superset_xor(values: &mut [bool]) {
    let mut half = 1;
    while half < values.len() {
        for block in values.chunks_exact_mut(2 * half) {
            let (lo, hi) = block.split_at_mut(half);
            for (a, b) in lo.iter_mut().zip(hi.iter()) {
                *a ^= *b;
            }
        }
        half *= 2;
    }
}

fn disagreement_cost(word: &[bool], scores: &[f32]) -> f32 {
    word.iter()
        .zip(scores)
        .filter(|&(&b, &s)| b != (s < 0.0))
        .map(|(_, &s)| s.abs())
        .sum()
}

fn main() {
    // 1. Verify the square example: [+1.2, -0.4, +0.8, +0.6]
    let sq = [1.2f32, -0.4, 0.8, 0.6];
    let mut h_sq = sq.to_vec();
    fwht(&mut h_sq);
    let exp_sq = [2.2f32, 1.8, -0.6, 1.4];
    for (a, b) in h_sq.iter().zip(&exp_sq) {
        assert!((a - b).abs() < 1e-5, "square fwht {h_sq:?} != {exp_sq:?}");
    }
    let (w_sq, pen_sq) = decode_first_order(&sq);
    assert_eq!(w_sq, vec![false, false, false, false]);
    assert!((pen_sq - 0.4).abs() < 1e-5);
    println!("Test 1 (2-cube square worked example): OK, H = {h_sq:?}, penalty = {pen_sq:.1}");

    // 2. Verify the 3-cube example: [+0.4, -0.6, -0.5, +1.0, +1.0, +1.0, +1.0, +0.5]
    let cube = [0.4f32, -0.6, -0.5, 1.0, 1.0, 1.0, 1.0, 0.5];
    let mut h_cube = cube.to_vec();
    fwht(&mut h_cube);
    let exp_cube = [3.8f32, 0.0, -0.2, 2.0, -3.2, -1.0, -1.2, 3.0];
    for (a, b) in h_cube.iter().zip(&exp_cube) {
        assert!((a - b).abs() < 1e-5, "cube fwht {h_cube:?} != {exp_cube:?}");
    }
    let top3 = top_k_first_order(&cube, 3);
    assert_eq!(top3[0].1, vec![false; 8]);
    assert!((top3[0].0 - 1.1).abs() < 1e-5);
    assert_eq!(top3[1].1, vec![true, true, true, true, false, false, false, false]);
    assert!((top3[1].0 - 1.4).abs() < 1e-5);
    assert_eq!(top3[2].1, vec![false, true, true, false, true, false, false, true]);
    assert!((top3[2].0 - 1.5).abs() < 1e-5);
    println!("Test 2 (3-cube worked example, top 3 = 1.1, 1.4, 1.5): OK");

    // 3. Verify every RM(1, m) pattern passes all Part 2 parity checks (weight <= m - 2)
    for m in 2u32..=6 {
        let n = 1usize << m;
        let p = m - 2;
        for a in 0..n {
            for inv in [false, true] {
                let mut w = pattern(n, a, inv);
                superset_xor(&mut w);
                for x in 0..n {
                    if x.count_ones() <= p {
                        assert!(!w[x], "m={m} a={a} inv={inv} failed parity check at {x:b}");
                    }
                }
            }
        }
    }
    println!("Test 3 (every recipe pattern is a valid RM(1, m) codeword for m = 2..=6): OK");

    // 4. Exhaustive check of decode_first_order & top_k_first_order against brute force
    let mut rng = 0x9E37_79B9_7F4A_7C15u64;
    for m in 2u32..=5 {
        let n = 1usize << m;
        for _ in 0..200 {
            let scores: Vec<f32> = (0..n)
                .map(|_| {
                    rng = rng.wrapping_mul(6364136223846793005).wrapping_add(1);
                    ((rng >> 40) as f32 / (1u32 << 24) as f32) * 4.0 - 2.0
                })
                .collect();
            let mut brute: Vec<(f32, Vec<bool>)> = Vec::with_capacity(2 * n);
            for a in 0..n {
                for inv in [false, true] {
                    let w = pattern(n, a, inv);
                    brute.push((disagreement_cost(&w, &scores), w));
                }
            }
            brute.sort_by(|x, y| x.0.total_cmp(&y.0));
            let (got_w, got_pen) = decode_first_order(&scores);
            assert!((got_pen - brute[0].0).abs() < 1e-3);
            assert!((disagreement_cost(&got_w, &scores) - brute[0].0).abs() < 1e-3);

            let top = top_k_first_order(&scores, 2 * n);
            for (g, b) in top.iter().zip(&brute) {
                assert!((g.0 - b.0).abs() < 1e-3, "rank mismatch at m={m}: {} vs {}", g.0, b.0);
                assert!((disagreement_cost(&g.1, &scores) - g.0).abs() < 1e-3);
            }
        }
    }
    println!("Test 4 (exact match vs brute force on 800 random blocks across m = 2..=5): OK");
}
