#![forbid(unsafe_code)]
//! Complete, self-contained Rust code for Part 6.1 (Making the list decoder
//! twice as fast without changing a decision), plus verification tests.
//!
//! Run from the post folder:
//!   rustc -O --edition=2021 source/post.rs -o /tmp/part6_1_check && /tmp/part6_1_check

use std::cmp::{Ordering, Reverse};
use std::collections::BinaryHeap;

const SIGN_BIT: u32 = 0x8000_0000;
const NO_FLIP: u16 = u16::MAX;
const RANGE_TAG: u32 = 0x0080_0000;

// =========================================================================
// Printable fast kernels: branchless min-sum, sign-mask g, and TopK heap
// =========================================================================

/// Weakest-link box-plus on contiguous tally slices (`+` leans 0, `-` leans 1).
#[inline(always)]
fn min_sum_slice(l1: &[f32], l2: &[f32], out: &mut [f32]) {
    let n = out.len().min(l1.len()).min(l2.len());
    for i in 0..n {
        let ua = l1[i].to_bits();
        let ub = l2[i].to_bits();
        let sign = (ua ^ ub) & SIGN_BIT;
        let mag = (ua & 0x7fff_ffff).min(ub & 0x7fff_ffff);
        out[i] = f32::from_bits(mag | sign);
    }
}

/// Right-half tally update `b + (a ^ u)` using IEEE-754 sign masks (`0` or `SIGN_BIT`).
#[inline(always)]
fn combine_g_slice(l1: &[f32], l2: &[f32], u_masks: &[u32], out: &mut [f32]) {
    let n = out.len().min(l1.len()).min(l2.len()).min(u_masks.len());
    for i in 0..n {
        out[i] = l2[i] + f32::from_bits(l1[i].to_bits() ^ u_masks[i]);
    }
}

/// Recombine `u_left ^= c_right` across contiguous sign masks.
#[inline(always)]
fn xor_sums_slice(u_left: &mut [u32], c_right: &[u32]) {
    let n = u_left.len().min(c_right.len());
    for i in 0..n {
        u_left[i] ^= c_right[i];
    }
}

#[inline(always)]
fn extract_signs_slice(llrs: &[f32], out: &mut [u32]) {
    let n = out.len().min(llrs.len());
    for i in 0..n {
        out[i] = llrs[i].to_bits() & SIGN_BIT;
    }
}

/// 8-byte surviving candidate: running cost plus `(parent << 24) | payload`.
#[derive(Clone, Copy, Debug)]
struct Cand {
    metric: f32,
    info: u32,
}

impl Cand {
    #[inline(always)]
    fn new(metric: f32, payload: u32, parent: usize) -> Self {
        let payload = if payload == SIGN_BIT { 0x0080_0000 } else { payload };
        debug_assert!(payload < (1 << 24) && parent < 256);
        Cand {
            metric,
            info: ((parent as u32) << 24) | payload,
        }
    }

    #[inline(always)]
    fn parent(self) -> usize {
        (self.info >> 24) as usize
    }

    #[inline(always)]
    fn payload(self) -> u32 {
        self.info & 0x00FF_FFFF
    }
}

/// Fixed-capacity max-heap holding the `limit` cheapest candidates (`buf[0]` is the worst kept),
/// while recording the exact cheapest metric ever rejected or evicted in `pruned_min`.
#[derive(Debug)]
struct TopK {
    buf: Vec<Cand>,
    limit: usize,
    pruned_min: f32,
}

impl TopK {
    fn new(cap: usize) -> Self {
        Self {
            buf: Vec::with_capacity(cap),
            limit: cap,
            pruned_min: f32::INFINITY,
        }
    }

    #[inline(always)]
    fn clear(&mut self) {
        self.buf.clear();
    }

    #[inline(always)]
    fn cutoff(&self) -> f32 {
        if self.buf.len() == self.limit {
            self.buf[0].metric
        } else {
            f32::INFINITY
        }
    }

    #[inline(always)]
    fn fold_pruned(&mut self, cost: f32) {
        if cost < self.pruned_min {
            self.pruned_min = cost;
        }
    }

    /// Offer one candidate; returns the live cutoff afterwards.
    #[inline(always)]
    fn push(&mut self, metric: f32, payload: u32, parent: usize) -> f32 {
        let limit = self.limit;
        let len = self.buf.len();
        if len < limit {
            self.buf.push(Cand::new(metric, payload, parent));
            let mut i = len;
            while i > 0 {
                let p = (i - 1) >> 1;
                if self.buf[p].metric < self.buf[i].metric {
                    self.buf.swap(p, i);
                    i = p;
                } else {
                    break;
                }
            }
            if len + 1 == limit {
                self.buf[0].metric
            } else {
                f32::INFINITY
            }
        } else {
            let top = self.buf[0].metric;
            if metric < top {
                self.fold_pruned(top);
                self.buf[0] = Cand::new(metric, payload, parent);
                let mut i = 0usize;
                loop {
                    let left = (i << 1) + 1;
                    if left >= limit {
                        break;
                    }
                    let right = left + 1;
                    let largest = if right < limit && self.buf[right].metric > self.buf[left].metric {
                        right
                    } else {
                        left
                    };
                    if self.buf[largest].metric > self.buf[i].metric {
                        self.buf.swap(i, largest);
                        i = largest;
                    } else {
                        break;
                    }
                }
                self.buf[0].metric
            } else {
                self.fold_pruned(metric);
                top
            }
        }
    }
}

// =========================================================================
// Fast Walsh-Hadamard transform and bit-doubling masks
// =========================================================================

#[inline(always)]
fn cmp_nonneg_f32(a: f32, b: f32) -> Ordering {
    (a.to_bits() & 0x7fff_ffff).cmp(&(b.to_bits() & 0x7fff_ffff))
}

#[inline(always)]
fn fwht_8(x: &mut [f32; 8]) {
    let (a0, a1) = (x[0] + x[1], x[0] - x[1]);
    let (a2, a3) = (x[2] + x[3], x[2] - x[3]);
    let (b0, b1, b2, b3) = (a0 + a2, a1 + a3, a0 - a2, a1 - a3);
    let (c0, c1) = (x[4] + x[5], x[4] - x[5]);
    let (c2, c3) = (x[6] + x[7], x[6] - x[7]);
    let (d0, d1, d2, d3) = (c0 + c2, c1 + c3, c0 - c2, c1 - c3);
    x[0] = b0 + d0;
    x[1] = b1 + d1;
    x[2] = b2 + d2;
    x[3] = b3 + d3;
    x[4] = b0 - d0;
    x[5] = b1 - d1;
    x[6] = b2 - d2;
    x[7] = b3 - d3;
}

fn fwht_contiguous(buf: &mut [f32]) {
    if buf.len() == 4 {
        let (a0, a1) = (buf[0] + buf[1], buf[0] - buf[1]);
        let (a2, a3) = (buf[2] + buf[3], buf[2] - buf[3]);
        buf[0] = a0 + a2;
        buf[1] = a1 + a3;
        buf[2] = a0 - a2;
        buf[3] = a1 - a3;
        return;
    }
    if buf.len() == 8 {
        let arr: &mut [f32; 8] = buf.try_into().unwrap();
        fwht_8(arr);
        return;
    }
    for c in buf.chunks_exact_mut(8) {
        let arr: &mut [f32; 8] = c.try_into().unwrap();
        fwht_8(arr);
    }
    let mut half = 8usize;
    while half < buf.len() {
        for block in buf.chunks_exact_mut(2 * half) {
            let (lo, hi) = block.split_at_mut(half);
            for (a, b) in lo.chunks_exact_mut(4).zip(hi.chunks_exact_mut(4)) {
                for k in 0..4 {
                    let x = a[k];
                    let y = b[k];
                    a[k] = x + y;
                    b[k] = x - y;
                }
            }
        }
        half *= 2;
    }
}

/// Fill `out[0..len]` with sign masks (`0` or `SIGN_BIT`) for RM(1, d) codeword
/// `c(x) = popcount(a & x) ^ b` via O(len) bit-doubling (zero `count_ones`).
fn fill_first_order_masks(out: &mut [u32], a: usize, b: bool) {
    let m0 = if b { SIGN_BIT } else { 0 };
    out[0] = m0;
    let mut half = 1usize;
    let mut bit = 0u32;
    while half < out.len() {
        let flip = if (a >> bit) & 1 != 0 { SIGN_BIT } else { 0 };
        let (lo, hi) = out[..2 * half].split_at_mut(half);
        for (dst, &src) in hi.iter_mut().zip(lo.iter()) {
            *dst = src ^ flip;
        }
        half *= 2;
        bit += 1;
    }
}

fn sort_mags_small(mags: &mut [(f32, u32)]) {
    if mags.len() <= 32 {
        for i in 1..mags.len() {
            let item = mags[i];
            let key = item.0.to_bits() & 0x7fff_ffff;
            let mut j = i;
            while j > 0 && (mags[j - 1].0.to_bits() & 0x7fff_ffff) > key {
                mags[j] = mags[j - 1];
                j -= 1;
            }
            mags[j] = item;
        }
    } else {
        mags.sort_unstable_by(|a, b| cmp_nonneg_f32(a.0, b.0));
    }
}

fn sort_indices_by_metric(indices: &mut [usize], metrics: &[f32]) {
    if indices.len() <= 32 {
        for i in 1..indices.len() {
            let idx = indices[i];
            let key = metrics[idx].to_bits() & 0x7fff_ffff;
            let mut j = i;
            while j > 0 && (metrics[indices[j - 1]].to_bits() & 0x7fff_ffff) > key {
                indices[j] = indices[j - 1];
                j -= 1;
            }
            indices[j] = idx;
        }
    } else {
        indices.sort_unstable_by(|&a, &b| cmp_nonneg_f32(metrics[a], metrics[b]));
    }
}

// =========================================================================
// Subtree classification and flat lane-major SCL decoder (`L = 1..=256`)
// =========================================================================

#[derive(Clone, Copy, Debug)]
struct FlipSet {
    metric: f64,
    prev: u32,
    rank: u16,
    replaces: bool,
    odd: bool,
}

#[derive(Debug, Default)]
struct FlipScratch {
    sets: Vec<FlipSet>,
    queue: BinaryHeap<Reverse<(u64, u32)>>,
    ranked: Vec<(f32, u32)>,
    ranges: Vec<(u32, u32)>,
    flips: Vec<u32>,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Subtree {
    Frozen,
    Repetition,
    Spc,
    FirstOrder,
    Free,
    Mixed,
}

fn classify_subtrees(is_unfrozen: &[bool], use_spc_free: bool) -> Vec<Subtree> {
    let n = is_unfrozen.len();
    let mut unfrozen = vec![0usize; 2 * n];
    let mut size = vec![1usize; 2 * n];
    let mut start = vec![0usize; 2 * n];
    let mut last_unfrozen = vec![false; 2 * n];
    for (v, &u) in is_unfrozen.iter().enumerate() {
        unfrozen[n + v] = usize::from(u);
        start[n + v] = v;
        last_unfrozen[n + v] = u;
    }
    for k in (1..n).rev() {
        unfrozen[k] = unfrozen[2 * k] + unfrozen[2 * k + 1];
        size[k] = 2 * size[2 * k];
        start[k] = start[2 * k];
        last_unfrozen[k] = last_unfrozen[2 * k + 1];
    }
    (0..2 * n)
        .map(|k| match unfrozen[k] {
            0 => Subtree::Frozen,
            1 if last_unfrozen[k] => Subtree::Repetition,
            u if use_spc_free && u == size[k] => Subtree::Free,
            u if use_spc_free && size[k] >= 4 && u == size[k] - 1 && !is_unfrozen[start[k]] => {
                Subtree::Spc
            }
            u if size[k] >= 8
                && u == size[k].trailing_zeros() as usize + 1
                && (0..size[k]).all(|x| {
                    is_unfrozen[start[k] + x] == (x.count_ones() >= size[k].trailing_zeros() - 1)
                }) =>
            {
                Subtree::FirstOrder
            }
            // Match Part 6's dim == 2 FirstOrder rule when Spc is disabled.
            u if !use_spc_free
                && size[k] >= 4
                && u == size[k].trailing_zeros() as usize + 1
                && (0..size[k]).all(|x| {
                    is_unfrozen[start[k] + x] == (x.count_ones() >= size[k].trailing_zeros() - 1)
                }) =>
            {
                Subtree::FirstOrder
            }
            _ => Subtree::Mixed,
        })
        .collect()
}

struct SclDecoder {
    dims: u32,
    n: usize,
    cap: usize,
    list_size: usize,
    active: usize,
    metrics: Vec<f32>,
    root_llrs: Vec<f32>,
    llr_bank: Vec<f32>,
    sums: Vec<u32>,
    order: Vec<usize>,
    topk: TopK,
    fwht: Vec<f32>,
    p_order: Vec<usize>,
    p_par: Vec<bool>,
    p_i0: Vec<u32>,
    p_i1: Vec<u32>,
    p_v0: Vec<f32>,
    p_v1: Vec<f32>,
    p_second: Vec<f32>,
    flip: FlipScratch,
    lane_payload: Vec<u32>,
    lane_parent: Vec<usize>,
}

impl SclDecoder {
    fn new(dims: u32, cap: usize) -> Self {
        let n = 1usize << dims;
        Self {
            dims,
            n,
            cap,
            list_size: cap,
            active: 1,
            metrics: vec![0.0; cap],
            root_llrs: vec![0.0; n],
            llr_bank: vec![0.0; cap * (n - 1)],
            sums: vec![0u32; cap * n],
            order: Vec::with_capacity(cap),
            topk: TopK::new(cap),
            fwht: vec![0.0; n],
            p_order: Vec::with_capacity(cap),
            p_par: vec![false; cap],
            p_i0: vec![0; cap],
            p_i1: vec![0; cap],
            p_v0: vec![0.0; cap],
            p_v1: vec![0.0; cap],
            p_second: vec![0.0; cap],
            flip: FlipScratch::default(),
            lane_payload: vec![0u32; cap],
            lane_parent: vec![0usize; cap],
        }
    }

    #[inline(always)]
    fn level_base(&self, dim: u32) -> usize {
        self.cap * ((1usize << dim) - 1)
    }

    #[inline(always)]
    fn llr_slice(&self, dim: u32, path: usize) -> &[f32] {
        if dim == self.dims {
            &self.root_llrs
        } else {
            let len = 1usize << dim;
            let base = self.level_base(dim) + path * len;
            &self.llr_bank[base..base + len]
        }
    }

    fn decode(&mut self, tallies: &[f32], list_size: usize, subtrees: &[Subtree]) {
        self.list_size = list_size.clamp(1, self.cap);
        self.topk.limit = self.list_size;
        self.topk.pruned_min = f32::INFINITY;
        self.active = 1;
        self.metrics[0] = 0.0;
        self.root_llrs.copy_from_slice(tallies);
        self.step(self.dims, 0, 1, subtrees);

        self.order.clear();
        self.order.extend(0..self.active);
        sort_indices_by_metric(&mut self.order, &self.metrics);
    }

    fn step(&mut self, dim: u32, offset: usize, node: usize, subtrees: &[Subtree]) {
        let len = 1usize << dim;
        let n = self.n;
        match subtrees[node] {
            Subtree::Frozen => {
                for p in 0..self.active {
                    let llrs = self.llr_slice(dim, p);
                    let mut cost = 0.0f32;
                    for &l in llrs {
                        cost += (-l).max(0.0);
                    }
                    self.metrics[p] += cost;
                    let base = p * n + offset;
                    self.sums[base..base + len].fill(0);
                }
                return;
            }
            Subtree::Repetition => {
                self.fork_repetition(dim, offset);
                return;
            }
            Subtree::Spc => {
                let _ = self.fork_spc(dim, offset);
                return;
            }
            Subtree::FirstOrder if dim <= 23 => {
                self.fork_first_order(dim, offset);
                return;
            }
            Subtree::Free => {
                self.fork_free(dim, offset);
                return;
            }
            _ => {}
        }

        let half = len / 2;
        let child_dim = dim - 1;
        let child_base = self.level_base(child_dim);

        if dim == self.dims {
            let (l1, l2) = self.root_llrs.split_at(half);
            let child_bank = &mut self.llr_bank[child_base..child_base + self.cap * half];
            for p in 0..self.active {
                min_sum_slice(l1, l2, &mut child_bank[p * half..(p + 1) * half]);
            }
        } else {
            let parent_base = self.level_base(dim);
            let (low, high) = self.llr_bank.split_at_mut(parent_base);
            let child_bank = &mut low[child_base..];
            let parent_bank = &high[..self.cap * len];
            for p in 0..self.active {
                let (l1, l2) = parent_bank[p * len..(p + 1) * len].split_at(half);
                min_sum_slice(l1, l2, &mut child_bank[p * half..(p + 1) * half]);
            }
        }

        self.step(child_dim, offset, 2 * node, subtrees);

        if dim == self.dims {
            let (l1, l2) = self.root_llrs.split_at(half);
            let child_bank = &mut self.llr_bank[child_base..child_base + self.cap * half];
            for p in 0..self.active {
                let sbase = p * n + offset;
                combine_g_slice(
                    l1,
                    l2,
                    &self.sums[sbase..sbase + half],
                    &mut child_bank[p * half..(p + 1) * half],
                );
            }
        } else {
            let parent_base = self.level_base(dim);
            let (low, high) = self.llr_bank.split_at_mut(parent_base);
            let child_bank = &mut low[child_base..];
            let parent_bank = &high[..self.cap * len];
            for p in 0..self.active {
                let (l1, l2) = parent_bank[p * len..(p + 1) * len].split_at(half);
                let sbase = p * n + offset;
                combine_g_slice(
                    l1,
                    l2,
                    &self.sums[sbase..sbase + half],
                    &mut child_bank[p * half..(p + 1) * half],
                );
            }
        }

        self.step(child_dim, offset + half, 2 * node + 1, subtrees);

        for p in 0..self.active {
            let sbase = p * n + offset;
            let (u_left, c_right) = self.sums[sbase..sbase + len].split_at_mut(half);
            xor_sums_slice(u_left, c_right);
        }
    }

    fn assign_lanes(&mut self, dim: u32, offset: usize) -> usize {
        let new_active = self.topk.buf.len();
        let n = self.n;
        let mut kept = 0u64;
        let mut seen = 0u64;
        for &c in &self.topk.buf {
            let p = c.parent();
            let bit = 1u64 << p;
            if kept & bit == 0 {
                kept |= bit;
                self.metrics[p] = c.metric;
                self.lane_payload[p] = c.payload();
                self.lane_parent[p] = p;
            }
        }
        let mut free = !kept;
        for &c in &self.topk.buf {
            let p = c.parent();
            let bit = 1u64 << p;
            if seen & bit == 0 {
                seen |= bit;
                continue;
            }
            let lane = free.trailing_zeros() as usize;
            free &= free - 1;
            self.metrics[lane] = c.metric;
            self.lane_payload[lane] = c.payload();
            self.lane_parent[lane] = p;
            for d in dim + 1..self.dims {
                if offset & (1 << (d - 1)) == 0 {
                    let dlen = 1usize << d;
                    let base = self.level_base(d);
                    self.llr_bank
                        .copy_within(base + p * dlen..base + (p + 1) * dlen, base + lane * dlen);
                }
            }
            if offset > 0 {
                let src = p * n;
                self.sums.copy_within(src..src + offset, lane * n);
            }
        }
        self.active = new_active;
        new_active
    }

    fn write_spc_free_signs(&mut self, dim: u32, offset: usize, new_active: usize) {
        let len = 1usize << dim;
        let n = self.n;
        let level_base = if dim == self.dims { 0 } else { self.level_base(dim) };
        for k in 0..new_active {
            let parent = self.lane_parent[k];
            let payload = self.lane_payload[k];
            let sbase = k * n + offset;
            let llrs: &[f32] = if dim == self.dims {
                &self.root_llrs[..len]
            } else {
                &self.llr_bank[level_base + parent * len..level_base + (parent + 1) * len]
            };
            let out = &mut self.sums[sbase..sbase + len];
            extract_signs_slice(llrs, out);
            if payload & RANGE_TAG == 0 {
                if payload & 1 != 0 {
                    out[self.p_i0[parent] as usize] ^= SIGN_BIT;
                }
                if payload & 2 != 0 {
                    out[self.p_i1[parent] as usize] ^= SIGN_BIT;
                }
            } else {
                let (start, end) = self.flip.ranges[(payload & !RANGE_TAG) as usize];
                for &vertex in &self.flip.flips[start as usize..end as usize] {
                    out[vertex as usize] ^= SIGN_BIT;
                }
            }
        }
    }

    fn fork_repetition(&mut self, dim: u32, offset: usize) {
        let len = 1usize << dim;
        let n = self.n;
        self.topk.clear();
        for p in 0..self.active {
            let llrs = self.llr_slice(dim, p);
            let (mut c0, mut c1) = (0.0f32, 0.0f32);
            for &l in llrs {
                c0 += (-l).max(0.0);
                c1 += l.max(0.0);
            }
            let m = self.metrics[p];
            self.topk.push(m + c0, 0, p);
            self.topk.push(m + c1, SIGN_BIT, p);
        }
        let new_active = self.assign_lanes(dim, offset);
        for k in 0..new_active {
            let mask = if self.lane_payload[k] == 0 { 0 } else { SIGN_BIT };
            let sbase = k * n + offset;
            self.sums[sbase..sbase + len].fill(mask);
        }
    }

    fn fork_first_order(&mut self, dim: u32, offset: usize) {
        let len = 1usize << dim;
        let n = self.n;
        let list_size = self.list_size;
        self.topk.clear();
        self.p_order.clear();
        self.p_order.extend(0..self.active);
        sort_indices_by_metric(&mut self.p_order, &self.metrics);

        let mut cutoff = f32::INFINITY;
        for idx in 0..self.p_order.len() {
            let p = self.p_order[idx];
            let m = self.metrics[p];
            if m >= cutoff && m >= self.topk.pruned_min {
                break;
            }
            let src: &[f32] = if dim == self.dims {
                &self.root_llrs[..len]
            } else {
                let base = self.cap * ((1usize << dim) - 1) + p * len;
                &self.llr_bank[base..base + len]
            };
            let fw = &mut self.fwht[..len];
            let mut abs_sum = 0.0f32;
            for (dst, &v) in fw.iter_mut().zip(src) {
                *dst = v;
                abs_sum += v.abs();
            }
            fwht_contiguous(fw);

            let mut h_thresh = if cutoff.is_finite() {
                abs_sum - 2.0 * (cutoff - m) - 1e-4 * abs_sum.max(1.0)
            } else {
                f32::NEG_INFINITY
            };
            let mut max_skipped = f32::NEG_INFINITY;
            if len >= list_size {
                let mut min_abs_h = f32::INFINITY;
                for (a, &h) in fw.iter().enumerate() {
                    let ha = h.abs();
                    if ha < min_abs_h {
                        min_abs_h = ha;
                    }
                    if ha >= h_thresh {
                        let c = (0.5 * (abs_sum - ha)).max(0.0);
                        let code = ((a as u32) << 1) | u32::from(h < 0.0);
                        let new_cut = self.topk.push(m + c, code, p);
                        if new_cut < cutoff {
                            cutoff = new_cut;
                            h_thresh = abs_sum - 2.0 * (cutoff - m) - 1e-4 * abs_sum.max(1.0);
                        }
                    } else if ha > max_skipped {
                        max_skipped = ha;
                    }
                }
                let opp_min = m + 0.5 * (abs_sum + min_abs_h);
                self.topk.fold_pruned(opp_min);
            } else {
                for (a, &h) in fw.iter().enumerate() {
                    let a2 = (a as u32) << 1;
                    for (bit, signed_h) in [(0u32, h), (1u32, -h)] {
                        if signed_h >= h_thresh {
                            let c = (0.5 * (abs_sum - signed_h)).max(0.0);
                            let new_cut = self.topk.push(m + c, a2 | bit, p);
                            if new_cut < cutoff {
                                cutoff = new_cut;
                                h_thresh = abs_sum - 2.0 * (cutoff - m) - 1e-4 * abs_sum.max(1.0);
                            }
                        } else if signed_h > max_skipped {
                            max_skipped = signed_h;
                        }
                    }
                }
            }
            if max_skipped > f32::NEG_INFINITY {
                let skip_cost = m + (0.5 * (abs_sum - max_skipped)).max(0.0);
                self.topk.fold_pruned(skip_cost);
            }
        }

        let new_active = self.assign_lanes(dim, offset);
        for k in 0..new_active {
            let code = self.lane_payload[k];
            let a = (code >> 1) as usize;
            let b = (code & 1) != 0;
            let sbase = k * n + offset;
            fill_first_order_masks(&mut self.sums[sbase..sbase + len], a, b);
        }
    }

    fn expand_parent_flipsets(
        &mut self,
        p: usize,
        m: f32,
        mut cutoff: f32,
        require_even_parity: bool,
        hard_odd: bool,
    ) -> f32 {
        let FlipScratch { sets, queue, ranked, ranges, flips } = &mut self.flip;
        let topk = &mut self.topk;
        let reach = ranked.len();
        sets.clear();
        queue.clear();

        let m64 = f64::from(m) + 0.0;
        sets.push(FlipSet {
            metric: m64,
            prev: 0,
            rank: NO_FLIP,
            replaces: false,
            odd: false,
        });
        queue.push(Reverse((m64.to_bits(), 0)));

        while let Some(Reverse((_, index))) = queue.pop() {
            let set = sets[index as usize];
            let c = set.metric as f32;
            let matches = !require_even_parity || set.odd == hard_odd;
            let is_stage1 = if require_even_parity {
                set.rank == NO_FLIP || set.rank <= 1
            } else {
                set.rank == NO_FLIP || set.rank == 0
            };

            if matches && !is_stage1 {
                if c >= cutoff {
                    topk.fold_pruned(c);
                    break;
                }
                let start = flips.len() as u32;
                let (mut walk, mut replaced) = (set, false);
                while walk.rank != NO_FLIP {
                    if !replaced {
                        flips.push(ranked[usize::from(walk.rank)].1);
                    }
                    replaced = walk.replaces;
                    walk = sets[walk.prev as usize];
                }
                let s_idx = ranges.len() as u32;
                ranges.push((start, flips.len() as u32));
                cutoff = topk.push(c, RANGE_TAG | s_idx, p);
            } else if c >= cutoff && c >= topk.pruned_min {
                break;
            }

            let next = if set.rank == NO_FLIP { 0 } else { usize::from(set.rank) + 1 };
            if next < reach {
                let step = f64::from(ranked[next].0);
                let mut push = |metric: f64, replaces: bool, odd: bool| {
                    let val = metric + 0.0;
                    let idx = sets.len() as u32;
                    queue.push(Reverse((val.to_bits(), idx)));
                    sets.push(FlipSet {
                        metric: val,
                        prev: index,
                        rank: next as u16,
                        replaces,
                        odd,
                    });
                };
                push(set.metric + step, false, !set.odd);
                if set.rank != NO_FLIP {
                    let last = f64::from(ranked[next - 1].0);
                    push(set.metric + (step - last), true, set.odd);
                }
            }
        }
        cutoff
    }

    /// Exact Single Parity Check subtree `RM(d - 1, d)` via two-stage cutoff pruning
    /// + per-parent `FlipSet` best-first fallback. Returns number of Stage-2 parents.
    fn fork_spc(&mut self, dim: u32, offset: usize) -> usize {
        let len = 1usize << dim;
        let level_base = if dim == self.dims { 0 } else { self.level_base(dim) };
        self.topk.clear();

        // Pass 1: register scan for parity and weakest two corners; push 1st & 2nd children.
        for p in 0..self.active {
            let m = self.metrics[p];
            let llrs: &[f32] = if dim == self.dims {
                &self.root_llrs[..len]
            } else {
                &self.llr_bank[level_base + p * len..level_base + (p + 1) * len]
            };
            let mut par = (llrs[0].to_bits() ^ llrs[1].to_bits()) & SIGN_BIT;
            let (mut v0, mut i0, mut v1, mut i1) = {
                let a0 = llrs[0].abs();
                let a1 = llrs[1].abs();
                if a0 <= a1 { (a0, 0u32, a1, 1u32) } else { (a1, 1u32, a0, 0u32) }
            };
            for x in 2..len {
                let l = llrs[x];
                par ^= l.to_bits() & SIGN_BIT;
                let a = l.abs();
                if a < v0 {
                    v1 = v0;
                    i1 = i0;
                    v0 = a;
                    i0 = x as u32;
                } else if a < v1 {
                    v1 = a;
                    i1 = x as u32;
                }
            }
            let odd = par != 0;
            self.p_par[p] = odd;
            self.p_i0[p] = i0;
            self.p_i1[p] = i1;
            self.p_v0[p] = v0;
            self.p_v1[p] = v1;

            let (base_c, base_mask, sec_c, sec_mask) = if odd {
                (m + v0, 1u32, m + v1, 2u32)
            } else {
                (m, 0u32, m + v0 + v1, 3u32)
            };
            self.p_second[p] = sec_c;
            self.topk.push(base_c, base_mask, p);
            self.topk.push(sec_c, sec_mask, p);
        }

        let mut cutoff = self.topk.cutoff();
        let k_max = self.list_size.saturating_sub(1);
        self.flip.ranges.clear();
        self.flip.flips.clear();
        let mut expanded_parents = 0usize;

        // Pass 2: expand 3rd+ children ONLY for parents with `second <= cutoff`.
        for p in 0..self.active {
            if self.p_second[p] > cutoff
                || (self.p_second[p] == cutoff && self.topk.pruned_min <= cutoff)
            {
                continue;
            }
            let m = self.metrics[p];
            let odd = self.p_par[p];
            let v0 = self.p_v0[p];
            let v1 = self.p_v1[p];
            let i0 = self.p_i0[p] as usize;
            let i1 = self.p_i1[p] as usize;
            let llrs: &[f32] = if dim == self.dims {
                &self.root_llrs[..len]
            } else {
                &self.llr_bank[level_base + p * len..level_base + (p + 1) * len]
            };

            let budget = if cutoff.is_finite() {
                (cutoff - m).max(0.0) * (1.0 + 1e-5) + 1e-6
            } else {
                f32::INFINITY
            };
            let bit_limit = if odd { budget } else { budget - v0 };

            self.flip.ranked.clear();
            self.flip.ranked.push((v0, i0 as u32));
            self.flip.ranked.push((v1, i1 as u32));
            let mut outside_min = f32::INFINITY;
            for (x, &l) in llrs.iter().enumerate() {
                if x == i0 || x == i1 {
                    continue;
                }
                let a = l.abs();
                if k_max > 0 && a <= bit_limit {
                    self.flip.ranked.push((a, x as u32));
                } else if a < outside_min {
                    outside_min = a;
                }
            }

            if self.flip.ranked.len() == 2 {
                self.topk.fold_pruned(m + if odd { outside_min } else { v0 + outside_min });
                continue;
            }

            expanded_parents += 1;
            if self.flip.ranked.len() - 2 > k_max {
                let extras = &mut self.flip.ranked[2..];
                extras.select_nth_unstable_by(k_max - 1, |a, b| cmp_nonneg_f32(a.0, b.0));
                for &(val, _) in &extras[k_max..] {
                    if val < outside_min {
                        outside_min = val;
                    }
                }
                self.flip.ranked.truncate(2 + k_max);
            }
            sort_mags_small(&mut self.flip.ranked[2..]);
            let out_cost = m + if odd { outside_min } else { v0 + outside_min };
            cutoff = self.expand_parent_flipsets(p, m, cutoff, true, odd);
            self.topk.fold_pruned(out_cost);
        }

        let new_active = self.assign_lanes(dim, offset);
        self.write_spc_free_signs(dim, offset, new_active);
        expanded_parents
    }

    fn fork_free(&mut self, dim: u32, offset: usize) {
        let len = 1usize << dim;
        let level_base = if dim == self.dims { 0 } else { self.level_base(dim) };
        self.topk.clear();

        for p in 0..self.active {
            let m = self.metrics[p];
            let llrs: &[f32] = if dim == self.dims {
                &self.root_llrs[..len]
            } else {
                &self.llr_bank[level_base + p * len..level_base + (p + 1) * len]
            };
            let mut v0 = llrs[0].abs();
            let mut i0 = 0u32;
            for x in 1..len {
                let a = llrs[x].abs();
                if a < v0 {
                    v0 = a;
                    i0 = x as u32;
                }
            }
            self.p_i0[p] = i0;
            self.p_v0[p] = v0;
            self.p_second[p] = m + v0;
            self.topk.push(m, 0, p);
            self.topk.push(m + v0, 1, p);
        }

        let mut cutoff = self.topk.cutoff();
        let k_max = self.list_size.saturating_sub(1);
        self.flip.ranges.clear();
        self.flip.flips.clear();

        for p in 0..self.active {
            if self.p_second[p] > cutoff
                || (self.p_second[p] == cutoff && self.topk.pruned_min <= cutoff)
            {
                continue;
            }
            let m = self.metrics[p];
            let v0 = self.p_v0[p];
            let i0 = self.p_i0[p] as usize;
            let llrs: &[f32] = if dim == self.dims {
                &self.root_llrs[..len]
            } else {
                &self.llr_bank[level_base + p * len..level_base + (p + 1) * len]
            };
            let budget = if cutoff.is_finite() {
                (cutoff - m).max(0.0) * (1.0 + 1e-5) + 1e-6
            } else {
                f32::INFINITY
            };

            self.flip.ranked.clear();
            self.flip.ranked.push((v0, i0 as u32));
            let mut outside_min = f32::INFINITY;
            for (x, &l) in llrs.iter().enumerate() {
                if x == i0 {
                    continue;
                }
                let a = l.abs();
                if k_max > 0 && a <= budget {
                    self.flip.ranked.push((a, x as u32));
                } else if a < outside_min {
                    outside_min = a;
                }
            }
            if self.flip.ranked.len() == 1 {
                self.topk.fold_pruned(m + outside_min);
                continue;
            }
            if self.flip.ranked.len() - 1 > k_max {
                let extras = &mut self.flip.ranked[1..];
                extras.select_nth_unstable_by(k_max - 1, |a, b| cmp_nonneg_f32(a.0, b.0));
                for &(val, _) in &extras[k_max..] {
                    if val < outside_min {
                        outside_min = val;
                    }
                }
                self.flip.ranked.truncate(1 + k_max);
            }
            sort_mags_small(&mut self.flip.ranked[1..]);
            cutoff = self.expand_parent_flipsets(p, m, cutoff, false, false);
            self.topk.fold_pruned(m + outside_min);
        }

        let new_active = self.assign_lanes(dim, offset);
        self.write_spc_free_signs(dim, offset, new_active);
    }

    fn ranked_results(&self) -> (Vec<(f32, Vec<bool>)>, f32) {
        let n = self.n;
        let out = self
            .order
            .iter()
            .map(|&lane| {
                let word = self.sums[lane * n..(lane + 1) * n]
                    .iter()
                    .map(|&s| s != 0)
                    .collect();
                (self.metrics[lane], word)
            })
            .collect();
        (out, self.topk.pruned_min)
    }
}

// =========================================================================
// Reference Part 6 recursive `fold_list` + test helpers
// =========================================================================

fn min_sum_scalar(a: f32, b: f32) -> f32 {
    let m = a.abs().min(b.abs());
    if (a < 0.0) != (b < 0.0) { -m } else { m }
}

fn fold_list_part6(
    paths: &[(f32, Vec<f32>)],
    dim: u32,
    p: i32,
    list_size: usize,
    pruned_min: &mut f32,
) -> Vec<(f32, usize, Vec<bool>)> {
    let len = 1usize << dim;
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
    if p == dim as i32 - 2 && dim >= 2 {
        let mut cands = Vec::with_capacity(paths.len() * 2 * len);
        for (i, (cost, t)) in paths.iter().enumerate() {
            let total: f32 = t.iter().map(|x| x.abs()).sum();
            let mut h = t.clone();
            fwht_contiguous(&mut h);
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
    if p < 0 && list_size == 1 {
        let (cost, t) = &paths[0];
        let weakest = t.iter().map(|x| x.abs()).fold(f32::INFINITY, f32::min);
        *pruned_min = pruned_min.min(cost + weakest);
        return vec![(*cost, 0, t.iter().map(|&x| x < 0.0).collect())];
    }
    let half = len / 2;
    let u_in: Vec<(f32, Vec<f32>)> = paths
        .iter()
        .map(|(cost, t)| {
            let f = (0..half).map(|x| min_sum_scalar(t[x], t[half + x])).collect();
            (*cost, f)
        })
        .collect();
    let u_out = fold_list_part6(&u_in, dim - 1, p, list_size, pruned_min);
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
    let c_out = fold_list_part6(&c_in, dim - 1, p - 1, list_size, pruned_min);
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

fn rm_unfrozen(m: u32, r: u32) -> Vec<bool> {
    (0..(1usize << m))
        .map(|x| x.count_ones() >= m - r)
        .collect()
}

fn count_leaves(subtrees: &[Subtree], node: usize) -> (usize, usize, usize) {
    match subtrees[node] {
        Subtree::FirstOrder => (1, 1, 0),
        Subtree::Spc => (1, 0, 1),
        Subtree::Frozen | Subtree::Repetition | Subtree::Free => (1, 0, 0),
        Subtree::Mixed => {
            let (t1, f1, s1) = count_leaves(subtrees, 2 * node);
            let (t2, f2, s2) = count_leaves(subtrees, 2 * node + 1);
            (t1 + t2, f1 + f2, s1 + s2)
        }
    }
}

fn disagreement_cost(word: &[bool], tallies: &[f32]) -> f32 {
    word.iter()
        .zip(tallies)
        .map(|(&b, &t)| if b != (t < 0.0) { t.abs() } else { 0.0 })
        .sum()
}

struct Rng(u64);
impl Rng {
    fn next_f32(&mut self) -> f32 {
        self.0 = self.0.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = self.0;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        z ^= z >> 31;
        // Uniform in [-2.5, +4.0] skewed slightly positive so all-zeros is near true codeword.
        ((z & 0xFFFF) as f32 / 65535.0) * 6.5 - 2.5
    }
}

fn main() {
    // 1. Leaf count collapse verification.
    let codes = [
        ("RM(2,4)", 4, 2, 6, 2, 1, 1),
        ("RM(3,7)", 7, 3, 34, 10, 6, 4),
        ("RM(3,8)", 8, 3, 43, 15, 10, 5),
        ("RM(4,8)", 8, 4, 108, 20, 10, 10),
        ("RM(4,9)", 9, 4, 151, 35, 20, 15),
    ];
    for &(name, m, r, exp_old, exp_new, exp_fo, exp_spc) in &codes {
        let u = rm_unfrozen(m, r);
        let st_old = classify_subtrees(&u, false);
        let st_new = classify_subtrees(&u, true);
        let (tot_old, _, _) = count_leaves(&st_old, 1);
        let (tot_new, fo_new, spc_new) = count_leaves(&st_new, 1);
        assert_eq!(tot_old, exp_old, "{name} old leaves mismatch");
        assert_eq!(tot_new, exp_new, "{name} new leaves mismatch");
        assert_eq!(fo_new, exp_fo, "{name} FirstOrder leaves mismatch");
        assert_eq!(spc_new, exp_spc, "{name} Spc leaves mismatch");
        assert_eq!(fo_new + spc_new, tot_new, "{name} has stray 1-bit leaves");
    }
    println!("[ok] leaf count collapse verified for RM(2,4)..RM(4,9)");

    // 2. Worked 4-parent Spc(8) L = 4 example vs exhaustive enumeration of all 4 * 128 = 512 children.
    let parent_metrics = [0.2f32, 0.6, 1.0, 1.3];
    let parent_tallies: [[f32; 8]; 4] = [
        [1.8, -0.3, 0.5, 1.2, 2.0, 0.7, 1.5, 2.4], // P0: odd, v0=0.3, v1=0.5 -> 0.5, 0.7, 0.9
        [2.0, 0.4, 0.6, 1.5, 1.8, 2.2, 1.1, 1.9],  // P1: even, v0=0.4, v1=0.6 -> 0.6, 1.6
        [1.5, 0.5, 0.8, 2.1, 1.9, 1.4, 2.5, 1.7],  // P2: even, v0=0.5, v1=0.8 -> 1.0, 2.3
        [-0.4, 0.7, 1.8, 2.2, 1.6, 1.9, 2.4, 1.1], // P3: odd, v0=0.4, v1=0.7 -> 1.7, 2.0
    ];
    let mut scl4 = SclDecoder::new(4, 4);
    scl4.list_size = 4;
    scl4.topk.limit = 4;
    scl4.topk.pruned_min = f32::INFINITY;
    scl4.active = 4;
    let base3 = scl4.level_base(3);
    for p in 0..4 {
        scl4.metrics[p] = parent_metrics[p];
        scl4.llr_bank[base3 + p * 8..base3 + (p + 1) * 8].copy_from_slice(&parent_tallies[p]);
    }
    let expanded = scl4.fork_spc(3, 0);
    assert_eq!(expanded, 1, "only Parent 0 should enter Pass 2");
    scl4.order.clear();
    scl4.order.extend(0..scl4.active);
    sort_indices_by_metric(&mut scl4.order, &scl4.metrics);
    let costs: Vec<f32> = scl4.order.iter().map(|&l| scl4.metrics[l]).collect();
    let expected_top4 = [0.5f32, 0.6, 0.7, 0.9];
    for (&got, &exp) in costs.iter().zip(&expected_top4) {
        assert!((got - exp).abs() < 1e-6, "got {got}, expected {exp}");
    }
    assert!((scl4.topk.pruned_min - 1.0).abs() < 1e-6, "pruned_min={}", scl4.topk.pruned_min);

    // Exhaustively rank all 4 * 128 valid even-parity children.
    let mut all_valid = Vec::new();
    for p in 0..4 {
        for pat in 0u32..256 {
            if pat.count_ones() % 2 != 0 {
                continue;
            }
            let word: Vec<bool> = (0..8).map(|i| (pat >> i) & 1 != 0).collect();
            let c = parent_metrics[p] + disagreement_cost(&word, &parent_tallies[p]);
            all_valid.push((c, p, word));
        }
    }
    all_valid.sort_by(|a, b| a.0.total_cmp(&b.0));
    for r in 0..4 {
        assert!((costs[r] - all_valid[r].0).abs() < 1e-5);
        let lane = scl4.order[r];
        let got_word: Vec<bool> = scl4.sums[lane * 16..lane * 16 + 8]
            .iter()
            .map(|&s| s != 0)
            .collect();
        assert_eq!(got_word, all_valid[r].2, "rank {r} word mismatch");
    }
    assert!((scl4.topk.pruned_min - all_valid[4].0).abs() < 1e-5);
    println!("[ok] worked 4-parent Spc(8) L=4 example matches brute force over 512 children");

    // 3. 500 random noisy blocks across RM(2,4) and RM(3,7) for L = 1, 2, 4, 8, 16.
    let mut rng = Rng(0x2026_1204_0601_u64);
    let mut checked = 0usize;
    for &(m, r, blocks_per_l) in &[(4u32, 2u32, 50usize), (7u32, 3u32, 50usize)] {
        let n = 1usize << m;
        let p_layers = m as i32 - r as i32 - 1;
        let subtrees = classify_subtrees(&rm_unfrozen(m, r), true);
        for &l in &[1usize, 2, 4, 8, 16] {
            let mut scl = SclDecoder::new(m, l.next_power_of_two());
            for _ in 0..blocks_per_l {
                let tallies: Vec<f32> = (0..n).map(|_| rng.next_f32()).collect();
                scl.decode(&tallies, l, &subtrees);
                let (fast_res, fast_pruned) = scl.ranked_results();

                let mut ref_pruned = f32::INFINITY;
                let ref_res = fold_list_part6(&[(0.0, tallies.clone())], m, p_layers, l, &mut ref_pruned);

                assert_eq!(fast_res.len(), ref_res.len());
                for rank in 0..fast_res.len() {
                    let (fc, ref fw) = fast_res[rank];
                    let rc = ref_res[rank].0;
                    assert!(
                        (fc - rc).abs() < 1e-4,
                        "m={m} L={l} rank={rank}: fast_cost={fc} vs ref_cost={rc}"
                    );
                    let exact_c = disagreement_cost(fw, &tallies);
                    assert!(
                        (fc - exact_c).abs() < 1e-4,
                        "m={m} L={l} rank={rank}: fast_cost={fc} vs exact_cost={exact_c}"
                    );
                }
                assert_eq!(
                    fast_res[0].1, ref_res[0].2,
                    "m={m} L={l} winner mismatch"
                );
                if fast_pruned.is_finite() || ref_pruned.is_finite() {
                    assert!(
                        (fast_pruned - ref_pruned).abs() < 1e-4,
                        "m={m} L={l} pruned_min mismatch: {fast_pruned} vs {ref_pruned}"
                    );
                }
                checked += 1;
            }
        }
    }
    println!("[ok] {checked} noisy blocks across RM(2,4) & RM(3,7) at L=1..=16 matched Part 6 exact costs, winners, and pruned_min");

    // 4. Exact dyadic 1/64 checks on Spc & Free up to L = 32 (zero epsilon).
    fn dyadic_tallies(n: usize, state: &mut u64) -> Vec<f32> {
        (0..n)
            .map(|_| {
                *state ^= *state << 13;
                *state ^= *state >> 7;
                *state ^= *state << 17;
                ((*state % 511) as f32 - 255.0) / 64.0
            })
            .collect()
    }
    let mut d_state = 0x9E37_79B9_7F4A_7C15u64;
    let mut d_checked = 0usize;
    for &(r, m) in &[(1u32, 2u32), (2, 3), (3, 4), (2, 2), (3, 3)] {
        let n = 1usize << m;
        let subtrees = classify_subtrees(&rm_unfrozen(m, r), true);
        let p_layers = m as i32 - r as i32 - 1;
        for _ in 0..30 {
            let tallies = dyadic_tallies(n, &mut d_state);
            for &l in &[1usize, 2, 3, 4, 8, 16, 32] {
                let mut scl = SclDecoder::new(m, l.next_power_of_two());
                scl.decode(&tallies, l, &subtrees);
                let (fast_res, fast_pruned) = scl.ranked_results();
                let mut ref_pruned = f32::INFINITY;
                let ref_res = fold_list_part6(&[(0.0, tallies.clone())], m, p_layers, l, &mut ref_pruned);
                assert_eq!(fast_res.len(), ref_res.len());
                for rank in 0..fast_res.len() {
                    assert_eq!(fast_res[rank].0, ref_res[rank].0, "dyadic RM({r},{m}) L={l} rank={rank}");
                    assert_eq!(disagreement_cost(&fast_res[rank].1, &tallies), fast_res[rank].0);
                }
                assert_eq!(fast_pruned, ref_pruned, "dyadic RM({r},{m}) L={l} pruned_min");
                d_checked += 1;
            }
        }
    }
    println!("[ok] {d_checked} dyadic 1/64 Spc & Free checks up to L=32 matched brute force to 0 ULP");
}
