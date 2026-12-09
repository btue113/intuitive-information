mod post;
use ecc_hypercube::EgCyclic;
use post::*;
fn rng(s: &mut u64) -> u64 { *s ^= *s << 13; *s ^= *s >> 7; *s ^= *s << 17; *s }
fn main() {
    let eg = EgCyclic::new(2).unwrap();
    assert_eq!((eg.codeword_len(), eg.message_len(), eg.votes_per_bit(), eg.guaranteed_flips()), (15, 7, 4, 2));
    let mut tie_note = 0;
    for m in 0u32..128 {
        let data: [bool; 7] = std::array::from_fn(|i| m >> i & 1 == 1);
        let cw = encode(&data);
        assert_eq!(cw.to_vec(), eg.encode(&data).unwrap(), "encode matches crate");
        assert!(!failing_lines(&cw).contains(&true));
        let packed: u16 = (0..N).fold(0, |w, i| w | (cw[i] as u16) << i);
        assert_eq!(failing_lines_packed(packed), 0);
        for a in 0..N { for b in a..N {
            let mut rx = cw; rx[a] ^= true; if b != a { rx[b] ^= true; }
            let f = failing_lines(&rx);
            let fp = failing_lines_packed((0..N).fold(0, |w, i| w | (rx[i] as u16) << i));
            for l in 0..N { assert_eq!(f[l], fp >> l & 1 == 1); }
            let maj = majority_packed(fp);
            let want: u16 = (1 << a) | (1 << b);
            assert_eq!(maj, want, "one parallel pass finds exactly the flips");
            let mut w = rx; assert!(decode(&mut w)); assert_eq!(w, cw);
            let d = eg.decode(&rx).unwrap(); assert!(d.converged); assert_eq!(d.codeword, cw.to_vec());
            tie_note += 1;
        }}
    }
    println!("post code: all 128 codewords x all 1- and 2-flip patterns ok ({tie_note} cases); encode equals crate");
    // example in doc comments
    let data = [true,false,true,true,false,false,true];
    let cw = encode(&data); println!("codeword {:?}", cw.map(|b| b as u8));
    let mut rx = cw; rx[3]^=true; rx[10]^=true; println!("rx {:?}", rx.map(|b| b as u8));
    let f = failing_lines(&rx); println!("counts {:?}", (0..N).map(|c| fail_count(&f,c)).collect::<Vec<_>>());
    let mut rx3 = cw; for p in [3,6,10] { rx3[p]^=true; } let mut w=rx3; println!("3 flips (3,6,10): {} same={}", decode(&mut w), w==cw);
    // beyond-guarantee curve from the crate decoder
    let mut s = 0x1234_5678_9abc_def1u64;
    for (sz, lo, hi, trials) in [(3u32, 1usize, 12usize, 20000usize), (4, 1, 26, 20000), (5, 10, 50, 5000)] {
        let eg = EgCyclic::new(sz).unwrap();
        let (n, k) = (eg.codeword_len(), eg.message_len());
        for t in lo..=hi {
            let (mut ok, mut wrong, mut refuse) = (0, 0, 0);
            for _ in 0..trials {
                let msg: Vec<bool> = (0..k).map(|_| rng(&mut s) & 1 == 1).collect();
                let cw = eg.encode(&msg).unwrap();
                let mut rx = cw.clone();
                let mut placed = 0;
                while placed < t { let p = (rng(&mut s) % n as u64) as usize; if rx[p] == cw[p] { rx[p] ^= true; placed += 1; } }
                let d = eg.decode(&rx).unwrap();
                if !d.converged { refuse += 1 } else if d.codeword == cw { ok += 1 } else { wrong += 1 }
            }
            println!("CURVE,{n},{k},{t},{trials},{ok},{wrong},{refuse}");
        }
    }
}
