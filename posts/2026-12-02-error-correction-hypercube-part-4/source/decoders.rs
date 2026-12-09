//! Random flips against four decoders of the same EG(2, 2^s) code, to show which step of the
//! crate's decoder brings which gain. Build and run from the post folder:
//!   rustc -O source/decoders.rs -o /tmp/decoders && /tmp/decoders > source/decoders.csv
//!
//! one_step: the 1960s decoder. Count once, flip every corner with a majority of failing lines.
//! repeat:   the same pass again and again, until no corner has a majority.
//! peel:     flip only the corner with the most failing lines, count again, repeat.
//! crate:    what EgCyclic does: threshold passes over the whole word, then peeling from the
//!           received word, then the cap of 1.25 q flips. `crate_wrong` counts wrong codewords.
//! The all-zero codeword is sent; the code is linear, so the result does not depend on that.

struct Code { n: usize, q: usize, line: Vec<usize> }

/// The base line {1 + c * alpha : c in GF(q)} in GF(q^2), as ring positions, like EgCyclic::new.
fn code(s: u32, poly: usize) -> Code {
    let (m, q) = (2 * s, 1usize << s);
    let n = (1usize << m) - 1;
    let (mut els, mut log, mut x) = (vec![0; n], vec![0; n + 1], 1usize);
    for i in 0..n {
        els[i] = x;
        log[x] = i;
        x <<= 1;
        if x >> m != 0 { x ^= poly; }
    }
    let mut line: Vec<usize> = (0..q)
        .map(|i| if i == 0 { 0 } else { log[1 ^ els[((i - 1) * (q + 1) + 1) % n]] })
        .collect();
    line.sort_unstable();
    let mut gaps: Vec<usize> = Vec::new();
    for &a in &line { for &b in &line { if a != b { gaps.push((a + n - b) % n); } } }
    gaps.sort_unstable();
    assert!(gaps.windows(2).all(|g| g[0] != g[1]), "two lines must share at most one corner");
    Code { n, q, line }
}

struct State<'a> { c: &'a Code, word: Vec<u8>, syn: Vec<u8>, cnt: Vec<i16>, failing: usize }

impl<'a> State<'a> {
    fn new(c: &'a Code, word: &[u8]) -> Self {
        let mut st = State { c, word: vec![0; c.n], syn: vec![0; c.n], cnt: vec![0; c.n], failing: 0 };
        for p in 0..c.n { if word[p] == 1 { st.flip(p); } }
        st
    }
    fn flip(&mut self, p: usize) {
        let (n, c) = (self.c.n, self.c);
        self.word[p] ^= 1;
        for &d in &c.line {
            let l = (p + n - d) % n;
            self.syn[l] ^= 1;
            let up = self.syn[l] == 1;
            if up { self.failing += 1 } else { self.failing -= 1 }
            for &d2 in &c.line { self.cnt[(l + d2) % n] += if up { 1 } else { -1 }; }
        }
    }
    /// Flips every corner with at least `th` failing lines. Returns true if any corner flipped.
    fn pass(&mut self, th: i16) -> bool {
        let hit: Vec<usize> = (0..self.c.n).filter(|&p| self.cnt[p] >= th).collect();
        for &p in &hit { self.flip(p); }
        !hit.is_empty()
    }
    fn peel(&mut self) {
        let majority = (self.c.q / 2 + 1) as i16;
        loop {
            let worst = (0..self.c.n).max_by_key(|&p| self.cnt[p]).unwrap();
            if self.cnt[worst] < majority { return; }
            self.flip(worst);
        }
    }
    fn is_sent(&self) -> bool { self.word.iter().all(|&b| b == 0) }
}

/// 0 = the sent codeword, 1 = a wrong codeword, 2 = reported failure.
fn crate_decoder(c: &Code, e: &[u8]) -> u8 {
    let (q, weight) = (c.q, e.iter().filter(|&&b| b == 1).count());
    let (cap, t_min) = (5 * q / 4 - 1, q / 2 + 1);
    let raw = [(3 * q / 4).max(t_min), (5 * q / 8).max(t_min), (9 * q / 16).max(t_min), (t_min + 1).min(q), t_min];
    let flips = |st: &State| st.word.iter().zip(e).filter(|(a, b)| a != b).count();
    let mut st = State::new(c, e);
    let mut last = usize::MAX;
    for &th in &raw {
        if th >= last { continue; }
        last = th;
        if st.pass(th as i16) && st.failing == 0 {
            if flips(&st) <= cap { return if st.is_sent() { 0 } else { 1 }; }
            break;
        }
    }
    let mut st = State::new(c, e);
    st.peel();
    let _ = weight;
    if st.failing == 0 && flips(&st) <= cap { if st.is_sent() { 0 } else { 1 } } else { 2 }
}

fn main() {
    let mut seed = 0x9e3779b97f4a7c15u64;
    let mut rand = move || { seed ^= seed << 13; seed ^= seed >> 7; seed ^= seed << 17; seed };
    println!("n,flips,trials,one_step,repeat,peel,crate,crate_wrong");
    for (s, poly, weights, trials) in [(4u32, 0x11dusize, 8..=16usize, 20_000usize), (5, 0x409, 16..=32, 5_000)] {
        let c = code(s, poly);
        let majority = (c.q / 2 + 1) as i16;
        for w in weights {
            let mut ok = [0usize; 5];
            for _ in 0..trials {
                let mut order: Vec<usize> = (0..c.n).collect();
                let mut e = vec![0u8; c.n];
                for i in 0..w {
                    let j = i + (rand() as usize) % (c.n - i);
                    order.swap(i, j);
                    e[order[i]] = 1;
                }
                let mut a = State::new(&c, &e);
                a.pass(majority);
                ok[0] += a.is_sent() as usize;
                let mut b = State::new(&c, &e);
                for _ in 0..50 { if !b.pass(majority) { break; } }
                ok[1] += b.is_sent() as usize;
                let mut p = State::new(&c, &e);
                p.peel();
                ok[2] += p.is_sent() as usize;
                match crate_decoder(&c, &e) { 0 => ok[3] += 1, 1 => ok[4] += 1, _ => {} }
            }
            println!("{},{},{},{},{},{},{},{}", c.n, w, trials, ok[0], ok[1], ok[2], ok[3], ok[4]);
        }
    }
}
