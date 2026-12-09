// P(decode fails | w random flips) for Part 3's voting decoder (CubeCode::decode),
// on the all-zero codeword. Prints CSV: m,p,n,k,w,fails,trials
use ecc_hypercube::CubeCode;
struct Rng(u64);
impl Rng { fn next(&mut self) -> u64 { self.0 ^= self.0 >> 12; self.0 ^= self.0 << 25; self.0 ^= self.0 >> 27; self.0.wrapping_mul(0x2545_F491_4F6C_DD1D) } }
fn main() {
    let threads = 10;
    println!("m,p,n,k,w,fails,trials");
    for m in 3u32..=10 {
        for p in 1..=m - 2 {
            let code = CubeCode::new(m, p).unwrap();
            let (n, k) = (code.codeword_len(), code.data_len());
            let t = (1usize << p) - 1;
            let trials: usize = if m <= 8 { 20000 } else { 4000 };
            let mut w = t + 1;
            let mut high = 0;
            while w <= n && high < 2 {
                let fails: usize = std::thread::scope(|s| {
                    (0..threads).map(|th| { let code = &code; s.spawn(move || {
                        let mut rng = Rng(0x9E37_79B9_7F4A_7C15 ^ ((m as u64) << 40) ^ ((p as u64) << 32) ^ ((w as u64) << 8) ^ th as u64);
                        let mut f = 0; let mut idx: Vec<usize> = (0..n).collect();
                        for _ in 0..trials / threads {
                            let mut rx = vec![false; n];
                            for i in 0..w { let j = i + (rng.next() % (n - i) as u64) as usize; idx.swap(i, j); rx[idx[i]] = true; }
                            if code.decode(&rx).unwrap().iter().any(|&b| b) { f += 1; }
                        }
                        f })}).collect::<Vec<_>>().into_iter().map(|h| h.join().unwrap()).sum()
                });
                println!("{m},{p},{n},{k},{w},{fails},{}", trials / threads * threads);
                if fails as f64 >= 0.999 * trials as f64 { high += 1; }
                w += 1;
            }
            eprintln!("done m={m} p={p} n={n} k={k}");
        }
    }
}
