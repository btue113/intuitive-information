#[path = "../post.rs"]
mod post;
use post::*;
fn main() {
    let cw = encode(&[true, false, true, true, false, false, true]);
    let (mut ok, mut wrong, mut refuse) = (0, 0, 0);
    for a in 0..N { for b in a + 1..N { for c in b + 1..N {
        let mut w = cw; w[a] ^= true; w[b] ^= true; w[c] ^= true;
        let conv = decode(&mut w);
        if !conv { refuse += 1 } else if w == cw { ok += 1 } else { wrong += 1 }
    }}}
    println!("THREE ok={ok} wrong={wrong} refuse={refuse}");
    let mut w = cw; for p in [3, 6, 10] { w[p] ^= true; }
    let mut order = vec![];
    loop { let f = failing_lines(&w); if !f.contains(&true) { break; } let c = (0..N).max_by_key(|&c| fail_count(&f, c)).unwrap(); order.push(c); w[c] ^= true; }
    println!("ORDER {:?} fixed={}", order, w == cw);
}
