//! Part 5 numbers: punctured RM codes of the series (corner 0 removed: tally 0).
//! usage: p5bench <m> <p> <dbs comma> <max_words> <max_errs> <threads> <decoders comma>
use ecc_hypercube::ReedMuller;
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::time::Instant;

struct Rng(u64);
impl Rng {
    fn next(&mut self) -> u64 {
        self.0 ^= self.0 >> 12;
        self.0 ^= self.0 << 25;
        self.0 ^= self.0 >> 27;
        self.0.wrapping_mul(0x2545_F491_4F6C_DD1D)
    }
    fn g(&mut self) -> f64 {
        let a = ((self.next() >> 11) as f64 + 0.5) / ((1u64 << 53) as f64);
        let b = ((self.next() >> 11) as f64 + 0.5) / ((1u64 << 53) as f64);
        (-2.0 * a.ln()).sqrt() * (2.0 * std::f64::consts::PI * b).cos()
    }
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let m: u32 = a[1].parse().unwrap();
    let p: u32 = a[2].parse().unwrap();
    let dbs: Vec<f64> = a[3].split(',').map(|s| s.parse().unwrap()).collect();
    let max_words: u64 = a[4].parse().unwrap();
    let max_errs: u64 = a[5].parse().unwrap();
    let threads: u64 = a[6].parse().unwrap();
    let decs: Vec<String> = a[7].split(',').map(|s| s.to_string()).collect();
    let r = m - p - 1;
    let probe = ReedMuller::new(r, m).unwrap();
    let (n, k) = (probe.block_len() - 1, probe.message_len());
    for &db in &dbs {
        let sigma = (1.0 / (2.0 * (k as f64 / n as f64) * 10f64.powf(db / 10.0))).sqrt();
        for dec in &decs {
            let (errs, words, ns) = (AtomicU64::new(0), AtomicU64::new(0), AtomicU64::new(0));
            std::thread::scope(|s| {
                for t in 0..threads {
                    let (errs, words, ns) = (&errs, &words, &ns);
                    let dec = dec.as_str();
                    s.spawn(move || {
                        let rm = ReedMuller::new(r, m).unwrap();
                        let mut rng = Rng(
                            0x1234_5678_9abc_def1
                                ^ (t + 1).wrapping_mul(0x9E37_79B9_7F4A_7C15)
                                ^ ((db * 1000.0) as u64).wrapping_mul(0xD1B5_4A32_D192_ED03),
                        );
                        let scale = 2.0 / (sigma * sigma);
                        while errs.load(Relaxed) < max_errs && words.load(Relaxed) < max_words {
                            let msg: Vec<bool> = (0..k).map(|_| rng.next() & 1 == 1).collect();
                            let cw = rm.encode(&msg).unwrap();
                            // crate convention: positive favours 1. Last entry is corner 0: removed.
                            let mut y: Vec<f64> = cw
                                .iter()
                                .map(|&b| scale * (if b { 1.0 } else { -1.0 } + sigma * rng.g()))
                                .collect();
                            *y.last_mut().unwrap() = 0.0;
                            let t0 = Instant::now();
                            let out = match dec {
                                "vote" => {
                                    let h: Vec<bool> = y.iter().map(|&v| v > 0.0).collect();
                                    rm.decode(&h).unwrap()
                                }
                                _ => {
                                    let copies: usize = dec.trim_start_matches("ens").parse().unwrap();
                                    rm.decode_soft_ensemble(&y, 1, copies).unwrap()
                                }
                            };
                            ns.fetch_add(t0.elapsed().as_nanos() as u64, Relaxed);
                            words.fetch_add(1, Relaxed);
                            if out != msg {
                                errs.fetch_add(1, Relaxed);
                            }
                        }
                    });
                }
            });
            let (e, w) = (errs.load(Relaxed), words.load(Relaxed));
            println!(
                "({n},{k}) {db:.1} dB {dec:6} errs {e:6} words {w:9} WER {:.2e} us/word {:.2}",
                e as f64 / w.max(1) as f64,
                ns.load(Relaxed) as f64 / w.max(1) as f64 / 1000.0
            );
        }
    }
}
