//! usage: gldpc <n> <rate 12|38> <db> <max_words> <max_errs> | gldpc <n> <rate> noise <words>
use ecc_hypercube::{GldpcRate, HypercubeGldpc};
use std::time::Instant;
struct Rng(u64);
impl Rng {
    fn next(&mut self) -> u64 { self.0 ^= self.0 >> 12; self.0 ^= self.0 << 25; self.0 ^= self.0 >> 27; self.0.wrapping_mul(0x2545_F491_4F6C_DD1D) }
    fn g(&mut self) -> f64 {
        let a = ((self.next() >> 11) as f64 + 0.5) / ((1u64 << 53) as f64);
        let b = ((self.next() >> 11) as f64 + 0.5) / ((1u64 << 53) as f64);
        (-2.0 * a.ln()).sqrt() * (2.0 * std::f64::consts::PI * b).cos()
    }
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let n: usize = a[1].parse().unwrap();
    let rate = if a[2] == "12" { GldpcRate::Rate1_2 } else { GldpcRate::Rate3_8 };
    let code = HypercubeGldpc::new(n, rate).unwrap();
    let k = code.message_len();
    let mut scratch = code.scratch();
    let mut rng = Rng(0x9abc_def0_1234_5671);
    if a[3] == "noise" {
        let words: u64 = a[4].parse().unwrap();
        let mut acc = 0;
        for _ in 0..words {
            let y: Vec<f32> = (0..n).map(|_| (2.0 * rng.g()) as f32).collect();
            if code.decode_soft_with_scratch(&y, 50, &mut scratch).unwrap().converged { acc += 1; }
        }
        println!("({n},{k}) noise-only: {acc} of {words} accepted");
        return;
    }
    let db: f64 = a[3].parse().unwrap();
    let (max_words, max_errs): (u64, u64) = (a[4].parse().unwrap(), a[5].parse().unwrap());
    let sigma = (1.0 / (2.0 * (k as f64 / n as f64) * 10f64.powf(db / 10.0))).sqrt();
    let scale = 2.0 / (sigma * sigma);
    let (mut w, mut e, mut undet, mut ns, mut halves) = (0u64, 0u64, 0u64, 0f64, 0u64);
    while w < max_words && e < max_errs {
        let msg: Vec<bool> = (0..k).map(|_| rng.next() & 1 == 1).collect();
        let cw = code.encode(&msg).unwrap();
        let y: Vec<f32> = cw.iter().map(|&b| (scale * (if b { 1.0 } else { -1.0 } + sigma * rng.g())) as f32).collect();
        let t = Instant::now();
        let d = code.decode_soft_with_scratch(&y, 50, &mut scratch).unwrap();
        ns += t.elapsed().as_secs_f64();
        w += 1; halves += d.half_iters as u64;
        if d.message != msg { e += 1; if d.converged { undet += 1; } }
    }
    println!("({n},{k}) {db} dB: WER {:.2e} ({e}/{w}), undetected {undet}, mean half-rounds {:.1}, {:.1} us/word",
        e as f64 / w as f64, halves as f64 / w as f64, 1e6 * ns / w as f64);
}
