//! Complete, self-contained Rust code for Part 6 (Lists, larger cubes, and the
//! limits of folding), plus verification tests.
//!
//! Run from the post folder:
//!   rustc -O --edition=2021 source/post.rs -o /tmp/part6_check && /tmp/part6_check

// =========================================================================
// Helpers from Part 5 and Part 5.1
// =========================================================================

/// Weakest-link tally for the XOR of two corners:
/// `+` leans 0 (same), `-` leans 1 (opposite).
fn min_sum(a: f32, b: f32) -> f32 {
    let m = a.abs().min(b.abs());
    if (a < 0.0) != (b < 0.0) { -m } else { m }
}

/// Fast Walsh-Hadamard transform (in place):
/// one pass per axis, replacing (x, y) with (x + y, x - y).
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

// =========================================================================
// Printable code for Part 6
// =========================================================================

/// Recursive soft list decoder on the `dim`-cube with `p` parity layers
/// (plus corner 0...0 as layer 0).
/// Tracks `pruned_min`, the cheapest cost among all candidates ever dropped.
/// Returns up to `list_size` cheapest `(total_cost, parent_index, codeword)` tuples.
fn fold_list(
    paths: &[(f32, Vec<f32>)],
    dim: u32,
    p: i32,
    list_size: usize,
    pruned_min: &mut f32,
) -> Vec<(f32, usize, Vec<bool>)> {
    let len = 1usize << dim;

    // 1. All parity: every bit is 0; pay for each negative tally.
    if p >= dim as i32 {
        return paths
            .iter()
            .enumerate()
            .map(|(i, (cost, t))| {
                let pen: f32 = t.iter().map(|&x| (-x).max(0.0)).sum();
                (cost + pen, i, vec![false; len])
            })
            .collect();
    }

    // 2. Repetition (one data corner, including a single free corner at dim = 0):
    //    try all 0s and all 1s; keep the cheapest L.
    if dim == 0 || p == dim as i32 - 1 {
        let mut cands = Vec::with_capacity(2 * paths.len());
        for (i, (cost, t)) in paths.iter().enumerate() {
            let c0: f32 = t.iter().map(|&x| (-x).max(0.0)).sum();
            let c1: f32 = t.iter().map(|&x| x.max(0.0)).sum();
            cands.push((cost + c0, i, false));
            cands.push((cost + c1, i, true));
        }
        cands.sort_by(|a, b| a.0.total_cmp(&b.0));
        if cands.len() > list_size {
            *pruned_min = pruned_min.min(cands[list_size].0);
            cands.truncate(list_size);
        }
        return cands
            .into_iter()
            .map(|(cost, i, bit)| (cost, i, vec![bit; len]))
            .collect();
    }

    // 3. First order (RM(1, dim)): score all 2^(dim+1) codewords at once via Part 5.1's fwht.
    if p == dim as i32 - 2 && dim >= 2 {
        let mut cands = Vec::with_capacity(paths.len() * 2 * len);
        for (i, (cost, t)) in paths.iter().enumerate() {
            let total: f32 = t.iter().map(|x| x.abs()).sum();
            let mut h = t.clone();
            fwht(&mut h);
            for (a, &ha) in h.iter().enumerate() {
                cands.push((cost + (0.5 * (total - ha)).max(0.0), i, a, false));
                cands.push((cost + (0.5 * (total + ha)).max(0.0), i, a, true));
            }
        }
        cands.sort_by(|a, b| a.0.total_cmp(&b.0));
        if cands.len() > list_size {
            *pruned_min = pruned_min.min(cands[list_size].0);
            cands.truncate(list_size);
        }
        return cands
            .into_iter()
            .map(|(cost, i, a, b)| {
                let word = (0..len)
                    .map(|x| ((a & x).count_ones() & 1 != 0) ^ b)
                    .collect();
                (cost, i, word)
            })
            .collect();
    }

    // 4. All data (greedy L = 1 fast path): each corner takes its own sign.
    if p < 0 && list_size == 1 {
        let (cost, t) = &paths[0];
        let weakest = t.iter().map(|x| x.abs()).fold(f32::INFINITY, f32::min);
        *pruned_min = pruned_min.min(cost + weakest);
        return vec![(*cost, 0, t.iter().map(|&x| x < 0.0).collect())];
    }

    // 5. Split in half: inner `0...` and outer `1...`.
    let half = len / 2;
    let u_in: Vec<(f32, Vec<f32>)> = paths
        .iter()
        .map(|(cost, t)| {
            let f = (0..half).map(|x| min_sum(t[x], t[half + x])).collect();
            (*cost, f)
        })
        .collect();
    let u_out = fold_list(&u_in, dim - 1, p, list_size, pruned_min);

    let c_in: Vec<(f32, Vec<f32>)> = u_out
        .iter()
        .map(|(cost, parent, u)| {
            let t = &paths[*parent].1;
            let g = (0..half)
                .map(|x| if u[x] { t[half + x] - t[x] } else { t[half + x] + t[x] })
                .collect();
            (*cost, g)
        })
        .collect();
    let c_out = fold_list(&c_in, dim - 1, p - 1, list_size, pruned_min);

    // Rebuild (c XOR u, c) for each surviving path.
    c_out
        .into_iter()
        .map(|(cost, u_idx, c)| {
            let (_, parent, u) = &u_out[u_idx];
            let mut word = Vec::with_capacity(len);
            word.extend(c.iter().zip(u).map(|(&cb, &ub)| cb ^ ub));
            word.extend_from_slice(&c);
            (cost, *parent, word)
        })
        .collect()
}

/// Taipale-Pursley proof: returns true when no codeword can cost less than `word`.
fn is_ml_certified(word: &[bool], tallies: &[f32], min_distance: usize) -> bool {
    let mut cost = 0.0f32;
    let mut disagrees = 0usize;
    let mut agreeing = Vec::with_capacity(tallies.len());
    for (&bit, &t) in word.iter().zip(tallies) {
        if bit != (t < 0.0) {
            cost += t.abs();
            disagrees += 1;
        } else {
            agreeing.push(t.abs());
        }
    }
    if disagrees >= min_distance {
        return false;
    }
    agreeing.sort_by(f32::total_cmp);
    cost < agreeing[..min_distance - disagrees].iter().sum::<f32>()
}

/// Random invertible m x m bit matrix + shift, as a corner permutation `perm[x] = Ax ^ b`.
fn random_affine_tilt(m: u32, seed: &mut u64) -> Vec<usize> {
    let n = 1usize << m;
    let mut next = || {
        *seed = seed.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = *seed;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        (z ^ (z >> 31)) as usize & (n - 1)
    };
    let cols = loop {
        let cols: Vec<usize> = (0..m).map(|_| next()).collect();
        let mut basis = [0usize; 32];
        let ok = cols.iter().all(|&col| {
            let mut c = col;
            while c != 0 {
                let bit = c.trailing_zeros() as usize;
                if basis[bit] == 0 {
                    basis[bit] = c;
                    return true;
                }
                c ^= basis[bit];
            }
            false
        });
        if ok {
            break cols;
        }
    };
    let mut perm = vec![0usize; n];
    perm[0] = next(); // shift b
    for x in 1..n {
        perm[x] = perm[x & (x - 1)] ^ cols[x.trailing_zeros() as usize];
    }
    perm
}

/// Automorphism-ensemble list decoder: decode up to `copies` tilted cubes and keep
/// the cheapest codeword, stopping early as soon as ML is proved.
fn decode_ensemble(tallies: &[f32], p: i32, list_size: usize, copies: usize) -> (Vec<bool>, bool) {
    let n = tallies.len();
    let m = n.trailing_zeros();
    let min_distance = 1usize << (p + 1);
    let mut seed = 0x9E37_79B9_7F4A_7C15u64;
    let mut best_cost = f32::INFINITY;
    let mut best_word = vec![false; n];
    let mut pruned_bound = 0.0f32;
    let mut distance_cert = false;

    for copy in 0..copies {
        let perm: Vec<usize> = if copy == 0 {
            (0..n).collect()
        } else {
            random_affine_tilt(m, &mut seed)
        };
        let tilted: Vec<f32> = perm.iter().map(|&idx| tallies[idx]).collect();
        let mut pruned_min = f32::INFINITY;
        let (cost, _, word) =
            fold_list(&[(0.0, tilted)], m, p, list_size, &mut pruned_min).remove(0);
        pruned_bound = pruned_bound.max(pruned_min);
        if cost < best_cost - 1e-5 {
            best_cost = cost;
            for (&bit, &idx) in word.iter().zip(&perm) {
                best_word[idx] = bit;
            }
            distance_cert = is_ml_certified(&best_word, tallies, min_distance);
        }
        if distance_cert || best_cost <= pruned_bound + 1e-5 {
            return (best_word, true);
        }
    }
    (best_word, false)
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

fn encode_full(m: u32, p: u32, rng: &mut u64) -> Vec<bool> {
    let n = 1usize << m;
    let mut v = vec![false; n];
    for x in 0..n {
        if x.count_ones() > p {
            *rng = rng.wrapping_mul(6364136223846793005).wrapping_add(1);
            v[x] = (*rng >> 63) != 0;
        }
    }
    superset_xor(&mut v);
    for x in 0..n {
        if x.count_ones() <= p {
            v[x] = false;
        }
    }
    superset_xor(&mut v);
    v
}

fn is_valid_codeword(word: &[bool], p: u32) -> bool {
    let mut sw = word.to_vec();
    superset_xor(&mut sw);
    (0..word.len()).all(|x| x.count_ones() > p || !sw[x])
}

fn disagreement_cost(word: &[bool], tallies: &[f32]) -> f32 {
    word.iter()
        .zip(tallies)
        .filter(|&(&b, &t)| b != (t < 0.0))
        .map(|(_, &t)| t.abs())
        .sum()
}

/// One forced split of (8, 4) into u=(2,1) and c=(2,0), matching Section 2.
fn forced_split(tallies: &[f32], p: i32, list_size: usize) -> Vec<(f32, Vec<bool>)> {
    let n = tallies.len();
    let m = n.trailing_zeros();
    let half = n / 2;
    let f: Vec<f32> = (0..half).map(|x| min_sum(tallies[x], tallies[half + x])).collect();
    let mut pm = f32::INFINITY;
    let u_out = fold_list(&[(0.0, f)], m - 1, p, list_size, &mut pm);
    let c_in: Vec<(f32, Vec<f32>)> = u_out
        .iter()
        .map(|(cost, _, u)| {
            let g = (0..half)
                .map(|x| if u[x] { tallies[half + x] - tallies[x] } else { tallies[half + x] + tallies[x] })
                .collect();
            (*cost, g)
        })
        .collect();
    let c_out = fold_list(&c_in, m - 1, p - 1, list_size, &mut pm);
    c_out
        .into_iter()
        .map(|(cost, u_idx, c)| {
            let (_, _, u) = &u_out[u_idx];
            let mut word = Vec::with_capacity(n);
            word.extend(c.iter().zip(u).map(|(&cb, &ub)| cb ^ ub));
            word.extend_from_slice(&c);
            (cost, word)
        })
        .collect()
}

fn main() {
    // Test 1: Section 2 worked example on (8, 4), L = 1 fails, L = 2 wins
    let ex = [0.4f32, -0.6, -0.5, 1.0, 1.0, 1.0, 1.0, 0.5];
    let res_l1 = forced_split(&ex, 1, 1);
    assert_eq!(res_l1[0].1, vec![true, true, true, true, false, false, false, false]);
    assert!((res_l1[0].0 - 1.4).abs() < 1e-5);
    let res_l2 = forced_split(&ex, 1, 2);
    assert_eq!(res_l2[0].1, vec![false; 8]);
    assert!((res_l2[0].0 - 1.1).abs() < 1e-5);
    assert!((res_l2[1].0 - 1.4).abs() < 1e-5);
    println!("Test 1 ((8,4) close call, L=1 cost {:.1} vs L=2 cost {:.1}): OK", res_l1[0].0, res_l2[0].0);

    // Test 2: Exact cost identity, codeword validity, brute-force ML cert on RM(2, 4)
    let mut rng = 0xCAFE_BABE_1234_5678u64;
    for &(m, p, list_size, copies) in &[(4u32, 1u32, 4usize, 4usize), (5, 2, 4, 4), (7, 3, 4, 8)] {
        for _ in 0..100 {
            let cw = encode_full(m, p, &mut rng);
            assert!(is_valid_codeword(&cw, p));
            let tallies: Vec<f32> = cw
                .iter()
                .map(|&b| {
                    rng = rng.wrapping_mul(6364136223846793005).wrapping_add(1);
                    let u = ((rng >> 40) as f32 / (1u32 << 24) as f32) * 2.0 - 1.0;
                    (if b { -1.0 } else { 1.0 }) + 0.9 * u
                })
                .collect();
            let mut pm = f32::INFINITY;
            let out = fold_list(&[(0.0, tallies.clone())], m, p as i32, list_size, &mut pm);
            for (cost, _, word) in &out {
                assert!(is_valid_codeword(word, p), "invalid codeword");
                let exact = disagreement_cost(word, &tallies);
                assert!((cost - exact).abs() < 1e-3, "cost mismatch: {cost} vs {exact}");
            }
            let (ens_word, cert) = decode_ensemble(&tallies, p as i32, list_size, copies);
            assert!(is_valid_codeword(&ens_word, p));
            assert!(disagreement_cost(&ens_word, &tallies) <= out[0].0 + 1e-4);
            if cert && m == 4 && p == 1 {
                let best_c = disagreement_cost(&ens_word, &tallies);
                for msg in 0..2048usize {
                    let mut v = vec![false; 16];
                    let mut bit = 0;
                    for x in 0..16usize {
                        if x.count_ones() > 1 {
                            v[x] = (msg >> bit) & 1 == 1;
                            bit += 1;
                        }
                    }
                    superset_xor(&mut v);
                    for x in 0..16usize {
                        if x.count_ones() <= 1 {
                            v[x] = false;
                        }
                    }
                    superset_xor(&mut v);
                    assert!(best_c <= disagreement_cost(&v, &tallies) + 1e-4, "false ML cert!");
                }
            }
        }
    }
    println!("Test 2 (exact cost identity, codeword validity, brute-force ML cert on RM(2,4)): OK");

    // Test 3: Sanity check on (128, 64) at 3.5 dB AWGN with decode_ensemble(3, 4, 8)
    let mut errs = 0usize;
    let mut certs = 0usize;
    let trials = 2000usize;
    let sigma = (1.0f64 / (2.0 * 0.5 * 10f64.powf(3.5 / 10.0))).sqrt();
    let next_gauss = |r: &mut u64| -> f32 {
        *r = r.wrapping_mul(6364136223846793005).wrapping_add(1);
        let a = ((*r >> 11) as f64 + 0.5) / ((1u64 << 53) as f64);
        *r = r.wrapping_mul(6364136223846793005).wrapping_add(1);
        let b = ((*r >> 11) as f64 + 0.5) / ((1u64 << 53) as f64);
        ((-2.0 * a.ln()).sqrt() * (2.0 * std::f64::consts::PI * b).cos()) as f32
    };
    for _ in 0..trials {
        let cw = encode_full(7, 3, &mut rng);
        let tallies: Vec<f32> = cw
            .iter()
            .map(|&b| (if b { -1.0 } else { 1.0 }) + sigma as f32 * next_gauss(&mut rng))
            .collect();
        let (dec, cert) = decode_ensemble(&tallies, 3, 4, 8);
        if cert {
            certs += 1;
        }
        if dec != cw {
            errs += 1;
        }
    }
    println!(
        "Test 3 (printable decode_ensemble on (128,64) at 3.5 dB, 8x4): {errs}/{trials} errors, {certs}/{trials} ML-certified"
    );
}
