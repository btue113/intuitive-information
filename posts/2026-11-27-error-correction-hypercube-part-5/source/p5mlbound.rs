//! Part 5: ML lower bound and the yardsticks for "Oops". Built against ecc-hypercube (path dependency).
//! usage: p5mlbound <r> <m> <dbs comma> <list> <copies> <max_words>
//! Output below; limits from ecc-hypercube scripts/normal_approx.py --wer 1e-3 127,64 255,163:
//!   (127, 64) 2.49 dB, (255, 163) 2.44 dB at WER 1e-3.
use ecc_hypercube::ReedMuller;
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};

struct Rng(u64);
impl Rng {
    fn next(&mut self) -> u64 { self.0 ^= self.0 >> 12; self.0 ^= self.0 << 25; self.0 ^= self.0 >> 27; self.0.wrapping_mul(0x2545_F491_4F6C_DD1D) }
    fn g(&mut self) -> f64 {
        let a = ((self.next() >> 11) as f64 + 0.5) / ((1u64 << 53) as f64);
        let b = ((self.next() >> 11) as f64 + 0.5) / ((1u64 << 53) as f64);
        (-2.0 * a.ln()).sqrt() * (2.0 * std::f64::consts::PI * b).cos()
    }
}

fn cost(cw: &[bool], y: &[f64]) -> f64 { cw.iter().zip(y).filter(|(&c, &l)| l != 0.0 && c != (l > 0.0)).map(|(_, l)| l.abs()).sum() }

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let (r, m): (u32, u32) = (a[1].parse().unwrap(), a[2].parse().unwrap());
    let dbs: Vec<f64> = a[3].split(',').map(|s| s.parse().unwrap()).collect();
    let (list, copies): (usize, usize) = (a[4].parse().unwrap(), a[5].parse().unwrap());
    let max_words: u64 = a[6].parse().unwrap();
    let probe = ReedMuller::new(r, m).unwrap();
    let (n, k) = (probe.block_len() - 1, probe.message_len());
    for &db in &dbs {
        let sigma = (1.0 / (2.0 * (k as f64 / n as f64) * 10f64.powf(db / 10.0))).sqrt();
        let (errs, ml, words) = (AtomicU64::new(0), AtomicU64::new(0), AtomicU64::new(0));
        std::thread::scope(|s| {
            for t in 0..10u64 {
                let (errs, ml, words) = (&errs, &ml, &words);
                s.spawn(move || {
                    let rm = ReedMuller::new(r, m).unwrap();
                    let mut rng = Rng(0xabcdef12345 ^ (t + 1).wrapping_mul(0x9E37_79B9_7F4A_7C15) ^ ((db * 1000.0) as u64).wrapping_mul(0xD1B5_4A32_D192_ED03));
                    let scale = 2.0 / (sigma * sigma);
                    while errs.load(Relaxed) < 100 && words.load(Relaxed) < max_words {
                        let msg: Vec<bool> = (0..k).map(|_| rng.next() & 1 == 1).collect();
                        let cw = rm.encode(&msg).unwrap();
                        let mut y: Vec<f64> = cw.iter().map(|&b| scale * (if b { 1.0 } else { -1.0 } + sigma * rng.g())).collect();
                        *y.last_mut().unwrap() = 0.0;
                        let out = rm.decode_soft_ensemble(&y, list, copies).unwrap();
                        words.fetch_add(1, Relaxed);
                        if out != msg {
                            errs.fetch_add(1, Relaxed);
                            let dec = rm.encode(&out).unwrap();
                            if cost(&dec, &y) <= cost(&cw, &y) { ml.fetch_add(1, Relaxed); }
                        }
                    }
                });
            }
        });
        let (e, l, w) = (errs.load(Relaxed), ml.load(Relaxed), words.load(Relaxed));
        println!("({n},{k}) {db:.2} dB L={list} x{copies}: words {w} errs {e} ml_errs {l}  WER {:.2e}  ML lower bound {:.2e}", e as f64 / w as f64, l as f64 / w as f64);
    }
}
