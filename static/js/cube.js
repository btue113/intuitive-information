// Interactive hypercube widgets for the "Error correction on the hypercube" series.
// A post embeds one with the `cube` shortcode: {{< cube widget="face-flip" m="3" >}}.
// Corner c is named by its m-bit binary address; the leftmost character is bit m-1.
(function () {
  "use strict";
  const SVG = "http://www.w3.org/2000/svg";

  // ---------- helpers ----------
  function svg(tag, attrs, parent) {
    const e = document.createElementNS(SVG, tag);
    for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function html(tag, attrs, parent, text) {
    const e = document.createElement(tag);
    for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (text !== undefined) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  const name = (c, m) => c.toString(2).padStart(m, "0");
  const weight = (c) => { let w = 0; for (; c; c &= c - 1) w++; return w; };
  // character position i (0 = leftmost) of the address of c
  const ch = (c, i, m) => (c >> (m - 1 - i)) & 1;

  // ---------- geometry ----------
  // The same drawing as the static figures: for the 3-cube the characters are
  // (depth, vertical, horizontal); the tesseract adds an outer/inner character in front.
  function layout(m) {
    const pos = [];
    for (let c = 0; c < 1 << m; c++) {
      if (m === 2) {
        pos[c] = [260 * ch(c, 1, 2), 260 * ch(c, 0, 2)];
      } else if (m === 3) {
        const d = ch(c, 0, 3), v = ch(c, 1, 3), h = ch(c, 2, 3);
        pos[c] = [300 * h + 150 * d, 260 * v - 110 * d];
      } else if (m === 4) {
        const o = ch(c, 0, 4), d = ch(c, 1, 4), v = ch(c, 2, 4), h = ch(c, 3, 4);
        pos[c] = o
          ? [560 * h + 297.5 * d, 560 * v - 92.3 * d]
          : [190.9 + 285.6 * h + 190.1 * d, 127.6 + 285.6 * v - 73.1 * d];
      } else {
        throw new Error("cube.js draws m = 2, 3 or 4");
      }
    }
    return pos;
  }

  // Draws the cube into `parent`. Corner 0 is drawn as removed when `drop0`.
  // Returns handles so widgets can restyle corners, edges and groups.
  function drawCube(parent, m, opts) {
    opts = opts || {};
    const pos = layout(m);
    const r = m <= 3 ? 24 : 22;
    const xs = pos.map((p) => p[0]), ys = pos.map((p) => p[1]);
    const pad = r + 40;
    const minX = Math.min(...xs) - pad, minY = Math.min(...ys) - pad;
    const w = Math.max(...xs) - minX + pad, h = Math.max(...ys) - minY + pad;
    const root = svg("svg", { viewBox: `${minX} ${minY} ${w} ${h}`, class: `cube m${m}`, role: "img" }, parent);
    if (opts.label) svg("title", {}, root).textContent = opts.label;
    const gGroups = svg("g", { class: "groups" }, root);
    const gEdges = svg("g", { class: "edges" }, root);
    const gNodes = svg("g", { class: "nodes" }, root);
    const cx = xs.reduce((a, b) => a + b) / xs.length, cy = ys.reduce((a, b) => a + b) / ys.length;

    const edges = [];
    for (let c = 0; c < 1 << m; c++) {
      for (let j = 0; j < m; j++) {
        const b = c ^ (1 << j);
        if (b < c) continue;
        const removed = opts.drop0 && c === 0;
        const line = svg("line", {
          x1: pos[c][0], y1: pos[c][1], x2: pos[b][0], y2: pos[b][1],
          class: "edge" + (removed ? " removed" : "") + (m === 4 && j === 3 ? " outer" : ""),
          stroke: "#d63384", "stroke-width": 3,
        }, gEdges);
        edges.push({ a: c, b, line });
      }
    }

    const nodes = [];
    for (let c = 0; c < 1 << m; c++) {
      const [x, y] = pos[c];
      const g = svg("g", { class: "node", transform: `translate(${x},${y})` }, gNodes);
      const removed = opts.drop0 && c === 0;
      const circle = svg("circle", { r, class: removed ? "removed" : "", fill: "none", stroke: "#d63384", "stroke-width": 3 }, g);
      const value = svg("text", { class: "value", "dominant-baseline": "central", "text-anchor": "middle" }, g);
      // corner name, pushed away from the drawing's centre
      const dx = x - cx, dy = y - cy, len = Math.hypot(dx, dy) || 1;
      svg("text", {
        class: "name", x: (dx / len) * (r + 22), y: (dy / len) * (r + 16),
        "dominant-baseline": "central", "text-anchor": "middle",
      }, g).textContent = name(c, m);
      nodes[c] = { g, circle, value, removed };
    }
    return { root, pos, edges, nodes, gGroups, r };
  }

  // ---------- shared code model ----------
  // Corner 0 removed. Corners with 1..p ones are parity, the rest data.
  // The group of corner v is every corner that contains v's 1s.
  function codeModel(m, p, messageStr) {
    const n = 1 << m;
    const data = [];
    for (let c = n - 1; c > 0; c--) if (weight(c) > p) data.push(c);
    data.sort((a, b) => weight(b) - weight(a) || b - a);
    const checks = [];
    for (let w = 1; w <= p; w++) for (let c = n - 1; c > 0; c--) if (weight(c) === w) checks.push(c);
    const groupOf = (v) => { const g = []; for (let c = 1; c < n; c++) if ((c & v) === v) g.push(c); return g; };
    const encode = (bits) => {
      const w = new Array(n).fill(0);
      data.forEach((c, i) => (w[c] = bits[i] || 0));
      for (let wt = p; wt >= 1; wt--)
        for (let v = 1; v < n; v++)
          if (weight(v) === wt) w[v] = groupOf(v).reduce((a, c) => (c === v ? a : a ^ w[c]), 0);
      return w;
    };
    const message = (messageStr || "").split("").map(Number);
    return { n, m, p, data, checks, groupOf, encode, sent: encode(message) };
  }
  // name of a group by its dimension, matching the posts' words
  function groupWord(dim, m) {
    if (dim === m - 1) return { 2: "side", 3: "face", 4: "cube" }[m];
    return { 0: "corner", 1: "edge", 2: "square", 3: "cube" }[dim];
  }
  const DEFAULT_MESSAGE = { "2,1": "1", "3,1": "1010", "3,2": "1", "4,1": "10010010010", "4,2": "10110" };

  // ---------- widget: face-flip (parity groups on the m-cube) ----------
  // data-layers="1,2" adds buttons that switch the number of parity layers p
  function faceFlip(host) {
    const m = +(host.dataset.m || 3);
    const choices = (host.dataset.layers || "").split(",").filter(Boolean).map(Number);
    if (!choices.length) return faceFlipOne(host, m, +(host.dataset.p || 1), host.dataset.message, +(host.dataset.p || 1) > 1);
    const bar = html("div", { class: "cw-controls" }, host);
    html("span", {}, bar, "Parity layers:");
    const inner = html("div", {}, host);
    const segs = choices.map((p) => {
      const b = html("button", { type: "button", class: "seg" }, bar, `p = ${p}`);
      b.addEventListener("click", () => show(p, true));
      return b;
    });
    function show(p, flash) {
      segs.forEach((b, i) => { b.classList.toggle("on", choices[i] === p); b.setAttribute("aria-pressed", choices[i] === p); });
      inner.textContent = "";
      faceFlipOne(inner, m, p, null, true, flash ? p : 0);
    }
    show(+(host.dataset.p || choices[0]));
  }

  function faceFlipOne(host, m, p, message, showLayers, flashLayer) {
    const M = codeModel(m, p, message || DEFAULT_MESSAGE[`${m},${p}`]);
    const { n, checks, sent } = M;
    const syndrome = (w) => { let s = 0; for (let c = 1; c < n; c++) if (w[c]) s ^= c; return s; };
    let word = sent.slice();

    const pic = drawCube(host, m, { drop0: true, label: `${n - 1} corners, ${M.data.length} data bits` });

    // shading: polygons for 2-dimensional groups on the 3-cube; otherwise the group's edges carry the colour
    const groups = checks.map((v) => {
      const members = M.groupOf(v);
      const dim = m - weight(v);
      let poly = null;
      if (m === 3 && dim === 2) {
        const [a, b] = [1, 2, 4].filter((x) => !(x & v));
        poly = svg("polygon", { points: [v, v | a, v | a | b, v | b].map((c) => pic.pos[c].join(",")).join(" "), class: "group", fill: "none" }, pic.gGroups);
      }
      const edges = pic.edges.filter((e) => (e.a & v) === v && (e.b & v) === v);
      return { v, members, poly, edges, word: groupWord(dim, m) };
    });

    const panel = html("div", { class: "cw-panel" }, host);
    const layerEls = [];
    const legend = showLayers ? html("ul", { class: "cw-legend" }, panel) : null;
    for (let w = 1; legend && w <= m; w++) {
      let count = 0; for (let c = 1; c < n; c++) if (weight(c) === w) count++;
      const li = html("li", { tabindex: "0" }, legend);
      const on = () => focusLayer(w), off = () => focusLayer(0);
      li.addEventListener("mouseenter", on); li.addEventListener("mouseleave", off);
      li.addEventListener("focus", on); li.addEventListener("blur", off);
      layerEls[w] = li;
      html("span", { class: "sw " + (w > p ? "data" : w === 1 ? "parity" : "parity2") }, li);
      li.appendChild(document.createTextNode(`Layer ${w} (${count} corner${count > 1 ? "s" : ""} with ${w} one${w > 1 ? "s" : ""}): ` +
        (w > p ? "data" : `parity, each owns ${/^[aeiou]/.test(groupWord(m - w, m)) ? "an" : "a"} ${groupWord(m - w, m)}`)));
    }
    const chips = html("div", { class: "cw-chips" }, panel);
    const chipEls = groups.map((g, i) => {
      const chip = html("button", { type: "button", class: "chip" }, chips);
      chip.addEventListener("mouseenter", () => focusGroup(i));
      chip.addEventListener("mouseleave", () => focusGroup(-1));
      chip.addEventListener("focus", () => focusGroup(i));
      chip.addEventListener("blur", () => focusGroup(-1));
      return chip;
    });
    const overlapNote = html("p", { class: "cw-note" }, panel);
    const readout = html("p", { class: "cw-readout", "aria-live": "polite" }, panel);
    const buttons = html("div", { class: "cw-buttons" }, panel);
    const fixBtn = p === 1 ? html("button", { type: "button" }, buttons, "Correct the pointed corner") : null;
    const resetBtn = html("button", { type: "button" }, buttons, "Reset");

    let focused = -1, focusedLayer = 0;
    function focusGroup(i) { focused = i; render(); }
    function focusLayer(w) { focusedLayer = w; render(); }

    pic.nodes.forEach((node, c) => {
      if (node.removed) return;
      const wt = weight(c);
      node.g.classList.add(wt > p ? "data" : wt === 1 ? "parity" : "parity2", "clickable");
      node.g.setAttribute("tabindex", "0");
      node.g.setAttribute("role", "button");
      const flip = () => { word[c] ^= 1; render(); };
      node.g.addEventListener("click", flip);
      node.g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); flip(); } });
    });
    if (fixBtn) fixBtn.addEventListener("click", () => { const s = syndrome(word); if (s) word[s] ^= 1; render(); });
    resetBtn.addEventListener("click", () => { word = sent.slice(); render(); });

    function render() {
      // a two-1 check's group is the overlap of the two layer-1 groups named by its 1s
      const parents = focused >= 0 && weight(groups[focused].v) === 2 ? [16, 8, 4, 2, 1].filter((b) => b & groups[focused].v) : [];
      const s = syndrome(word);
      const flipped = [];
      for (let c = 1; c < n; c++) if (word[c] !== sent[c]) flipped.push(c);
      const fails = groups.map((g) => g.members.reduce((a, c) => a ^ word[c], 0) === 1);
      const nFail = fails.filter(Boolean).length;
      const failOwners = new Set(groups.filter((g, i) => fails[i]).map((g) => g.v));

      pic.nodes.forEach((node, c) => {
        if (node.removed) return;
        node.value.textContent = word[c];
        node.g.classList.toggle("flipped", word[c] !== sent[c]);
        // with several layers the failing groups overlap too much to paint; mark their owners instead
        node.g.classList.toggle("checkfail", p > 1 && failOwners.has(c));
        node.g.classList.toggle("pointed", p === 1 && s !== 0 && c === s);
        const inGroup = focused < 0 || (c & groups[focused].v) === groups[focused].v;
        const inParent = parents.some((b) => c & b);
        node.g.classList.toggle("dim", (!inGroup && !inParent) || (focusedLayer > 0 && weight(c) !== focusedLayer));
        node.g.classList.toggle("half", !inGroup && inParent);
        node.g.classList.toggle("lit", focusedLayer > 0 && weight(c) === focusedLayer);
        node.g.setAttribute("aria-label", `corner ${name(c, m)}, bit ${word[c]}`);
      });
      pic.edges.forEach((e) => {
        e.line.classList.remove("fail", "focus", "parentA", "parentB");
        // an edge inside exactly one parent cube takes that cube's colour; edges in both are the group itself
        const inside = parents.filter((b) => e.a & e.b & b);
        if (inside.length === 1) e.line.classList.add(parents.indexOf(inside[0]) ? "parentB" : "parentA");
      });
      groups.forEach((g) => { if (g.poly) g.poly.classList.remove("parentA", "parentB"); });
      parents.forEach((b, j) => { const pg = groups.find((g) => g.v === b); if (pg && pg.poly) pg.poly.classList.add(j ? "parentB" : "parentA"); });
      const fg = focused >= 0 ? groups[focused] : null;
      overlapNote.innerHTML = parents.length
        ? `The ${fg.word} of ${name(fg.v, m)} is where the <span class="pa">${groupWord(m - 1, m)} of ${name(parents[0], m)}</span> and the <span class="pb">${groupWord(m - 1, m)} of ${name(parents[1], m)}</span> overlap.`
        : "";
      groups.forEach((g, i) => {
        const paint = fails[i] && (p === 1 || focused === i);
        if (g.poly) { g.poly.classList.toggle("fail", paint); g.poly.classList.toggle("focus", focused === i); }
        g.edges.forEach((e) => { if (paint) e.line.classList.add("fail"); if (focused === i) e.line.classList.add("focus"); });
        const ones = g.members.reduce((a, c) => a + word[c], 0);
        chipEls[i].className = "chip" + (fails[i] ? " fail" : "");
        chipEls[i].textContent = g.members.length === 1
          ? `${name(g.v, m)}: ${ones}`
          : `${g.word} of ${name(g.v, m)}: ${ones} ones, ${fails[i] ? "odd ✗" : "even ✓"}`;
      });

      const list = (cs) => cs.map((c) => name(c, m)).join(", ");
      const word1 = groups[groups.length - 1].word;
      if (!flipped.length) {
        readout.textContent = `Every ${p === 1 ? word1 : "parity group"} is even: the word arrived intact. Click any corner to flip its bit.`;
      } else if (!nFail) {
        readout.textContent = `Every ${p === 1 ? word1 : "parity group"} is even, yet ${flipped.length} bits are wrong (${list(flipped)}). These flips turned one codeword into another, so nothing can see them.`;
      } else if (p > 1) {
        readout.textContent = `${nFail} of ${groups.length} parity groups fail: ${groups.filter((g, i) => fails[i]).map((g) => `${g.word} of ${name(g.v, m)}`).join(", ")}. Their corners have dashed red rings; hover over a failing check to see its group. (${flipped.length} flipped: ${list(flipped)}.)`;
      } else if (flipped.length === 1) {
        readout.textContent = `Failing ${word1}s spell ${name(s, m)}: corner ${name(s, m)} flipped.`;
      } else {
        readout.textContent = `Failing ${word1}s spell ${name(s, m)}, the XOR of the flipped addresses (${flipped.map((c) => name(c, m)).join(" ⊕ ")}). ` +
          (!flipped.includes(s) ? `Corner ${name(s, m)} never flipped: correcting it makes ${flipped.length + 1} bits wrong.` : `Correcting ${name(s, m)} still leaves ${flipped.length - 1} wrong.`);
      }
      if (fixBtn) fixBtn.disabled = !s;
      layerEls.forEach((li, w) => li && li.classList.toggle("on", w === focusedLayer));
    }
    render();
    // after switching p, light up the layer that just changed role for a moment
    if (flashLayer) { focusLayer(flashLayer); setTimeout(() => { if (focusedLayer === flashLayer) focusLayer(0); }, 3000); }
  }

  // ---------- widget: vote (majority voting over parallel copies) ----------
  // Layer by layer, from the data corners with fewest 1s up to 1...1: each data corner v
  // polls every parallel copy of its group, takes the majority as its switch, then the
  // layer's switches are taken out of the word before the next layer votes.
  function vote(host) {
    const m = +(host.dataset.m || 4);
    const p = +(host.dataset.p || 2);
    const M = codeModel(m, p, host.dataset.message || DEFAULT_MESSAGE[`${m},${p}`]);
    const { n, sent } = M;
    const voters = M.data.slice().sort((a, b) => weight(a) - weight(b) || b - a);
    let received = sent.slice();
    (host.dataset.flips || "").split(",").filter(Boolean).forEach((s) => (received[parseInt(s, 2)] ^= 1));
    let selected = voters[0];

    // parallel copies of v's group: every non-zero pattern f on v's coordinates
    function copiesOf(v) {
      const free = ~v & (n - 1), out = [];
      for (let f = v; f; f = (f - 1) & v) {
        const cs = [];
        for (let g = free; ; g = (g - 1) & free) { cs.push(f | g); if (!g) break; }
        out.push(cs);
      }
      return out;
    }
    // the whole decode, kept as a trace so any voter can be shown
    function run() {
      const word = received.slice();
      const trace = {};
      let layerWord = word.slice();
      let wt = weight(voters[0]);
      for (const v of voters) {
        if (weight(v) !== wt) { wt = weight(v); layerWord = word.slice(); }
        const copies = copiesOf(v).map((cs) => ({ cs, says: cs.reduce((a, c) => a ^ word[c], 0) }));
        const ones = copies.filter((c) => c.says).length;
        const result = 2 * ones > copies.length ? 1 : 0;
        trace[v] = { copies, ones, result, shown: null };
        if (result) for (let c = v; c; c = (c - 1) & v) word[c] ^= 1;
        // the values this voter saw: the word after the lighter layers were taken out
        trace[v].shown = layerWord;
      }
      // rebuild the codeword from the switches
      const decoded = new Array(n).fill(0);
      for (const v of voters) if (trace[v].result) for (let c = v; c; c = (c - 1) & v) decoded[c] ^= 1;
      return { trace, decoded };
    }

    const pic = drawCube(host, m, { drop0: true, label: "majority voting on the cube" });
    const gCopies = svg("g", { class: "copies" }, pic.root);
    pic.root.insertBefore(gCopies, pic.root.querySelector(".nodes"));

    const panel = html("div", { class: "cw-panel" }, host);
    const pick = html("div", { class: "cw-chips" }, panel);
    let lastWt = 0;
    const pickBtns = voters.map((v) => {
      if (weight(v) !== lastWt) { lastWt = weight(v); html("span", { class: "cw-note" }, pick, lastWt === weight(voters[0]) ? "first layer:" : "then:"); }
      const b = html("button", { type: "button", class: "seg" }, pick, name(v, m));
      b.addEventListener("click", () => { selected = v; render(); });
      return b;
    });
    const tally = html("p", { class: "cw-readout", "aria-live": "polite" }, panel);
    const result = html("p", { class: "cw-readout" }, panel);
    const buttons = html("div", { class: "cw-buttons" }, panel);
    const resetBtn = html("button", { type: "button" }, buttons, "Undo all flips");
    resetBtn.addEventListener("click", () => { received = sent.slice(); render(); });

    pic.nodes.forEach((node, c) => {
      if (node.removed) return;
      const wt = weight(c);
      node.g.classList.add(wt > p ? "data" : wt === 1 ? "parity" : "parity2", "clickable");
      node.g.setAttribute("tabindex", "0");
      node.g.setAttribute("role", "button");
      const flip = () => { received[c] ^= 1; render(); };
      node.g.addEventListener("click", flip);
      node.g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); flip(); } });
    });

    function render() {
      const { trace, decoded } = run();
      const t = trace[selected];
      const flippedSet = new Set();
      for (let c = 1; c < n; c++) if (received[c] !== sent[c]) flippedSet.add(c);

      pickBtns.forEach((b, i) => {
        const v = voters[i];
        b.classList.toggle("on", v === selected);
        b.textContent = `${name(v, m)} → ${trace[v].result}`;
      });
      pic.nodes.forEach((node, c) => {
        if (node.removed) return;
        node.value.textContent = t.shown[c];
        node.g.classList.toggle("flipped", flippedSet.has(c));
        node.g.classList.remove("says1", "says0");
      });
      gCopies.innerHTML = "";
      t.copies.forEach(({ cs, says }) => {
        const spoiled = cs.some((c) => flippedSet.has(c));
        const cls = `copy says${says}` + (spoiled ? " spoiled" : "");
        if (cs.length === 1) {
          pic.nodes[cs[0]].g.classList.add(`says${says}`);
        } else {
          pic.edges.filter((e) => cs.includes(e.a) && cs.includes(e.b)).forEach((e) =>
            svg("line", { x1: e.line.getAttribute("x1"), y1: e.line.getAttribute("y1"), x2: e.line.getAttribute("x2"), y2: e.line.getAttribute("y2"), class: cls }, gCopies));
        }
      });
      const spoiled = t.copies.filter(({ cs }) => cs.some((c) => flippedSet.has(c))).length;
      const what = t.copies[0].cs.length === 1 ? "single corners" : `parallel ${groupWord(m - weight(selected), m)}s`;
      tally.textContent = `${name(selected, m)} polls ${t.copies.length} ${what}: ${t.ones} say 1, ${t.copies.length - t.ones} say 0, so its answer is ${t.result}. ` +
        `${spoiled} ${spoiled === 1 ? "copy holds" : "copies hold"} a flipped corner.` +
        (weight(selected) > weight(voters[0]) ? " The corners show the word after the first layer's answers were taken out." : "");
      const wrong = [];
      for (let c = 1; c < n; c++) if (decoded[c] !== sent[c]) wrong.push(c);
      const found = [];
      for (let c = 1; c < n; c++) if (decoded[c] !== received[c]) found.push(c);
      result.textContent = wrong.length
        ? `Decoded word differs from the sent one in ${wrong.length} corners: too many flips for this code.`
        : flippedSet.size
          ? `Decoded correctly. Comparing with what arrived names the flipped corners: ${found.map((c) => name(c, m)).join(", ")}.`
          : "Nothing flipped yet. Click corners to flip them, then watch the votes.";
    }
    render();
  }

  // ---------- widget: channel (send bits through a noisy channel) ----------
  // modes: raw (send the data as is), rep3 (each bit three times), ham74 (Hamming (7, 4)).
  const MODES = {
    raw: {
      label: "As is", n: 4,
      encode: (d) => d.slice(),
      decode: (r) => r.slice(),
    },
    rep3: {
      label: "Repeat each bit 3×", n: 12,
      encode: (d) => d.flatMap((b) => [b, b, b]),
      decode: (r) => [0, 1, 2, 3].map((i) => +(r[3 * i] + r[3 * i + 1] + r[3 * i + 2] >= 2)),
      groups: 3,
    },
    ham74: {
      // positions 1..7 are corners 001..111; data on 111, 110, 101, 011
      label: "Hamming (7, 4)", n: 7,
      encode: (d) => {
        const w = new Array(8).fill(0);
        [7, 6, 5, 3].forEach((c, i) => (w[c] = d[i]));
        let s = 0; for (let c = 1; c < 8; c++) if (w[c]) s ^= c;
        [4, 2, 1].forEach((p) => (w[p] = s & p ? 1 : 0));
        return w.slice(1);
      },
      decode: (r) => {
        const w = [0, ...r];
        let s = 0; for (let c = 1; c < 8; c++) if (w[c]) s ^= c;
        if (s) w[s] ^= 1;
        return [7, 6, 5, 3].map((c) => w[c]);
      },
    },
  };

  function channel(host) {
    const modes = (host.dataset.modes || "raw,rep3").split(",").map((s) => s.trim());
    let mode = modes[0];
    let p = +(host.dataset.p || 0.05);
    let message = [1, 0, 1, 1];
    let last = null;

    const top = html("div", { class: "cw-controls" }, host);
    const modeBtns = modes.map((k) => {
      const b = html("button", { type: "button", class: "seg" }, top, MODES[k].label);
      b.addEventListener("click", () => { mode = k; last = null; send(); });
      return b;
    });
    const sliderWrap = html("label", { class: "cw-slider" }, top);
    sliderWrap.append("chance a bit flips: ");
    const slider = html("input", { type: "range", min: "0", max: "0.2", step: "0.01", value: String(p) }, sliderWrap);
    const pOut = html("output", {}, sliderWrap);
    slider.addEventListener("input", () => { p = +slider.value; pOut.textContent = `${Math.round(p * 100)}%`; stats.innerHTML = ""; });
    pOut.textContent = `${Math.round(p * 100)}%`;

    const rows = html("div", { class: "cw-rows" }, host);
    const buttons = html("div", { class: "cw-buttons" }, host);
    const sendBtn = html("button", { type: "button" }, buttons, "Send once");
    const manyBtn = html("button", { type: "button" }, buttons, "Send 100,000 blocks");
    const stats = html("div", { class: "cw-stats", "aria-live": "polite" }, host);
    sendBtn.addEventListener("click", send);
    manyBtn.addEventListener("click", simulate);

    function bitRow(label, bits, cls, onClick, group) {
      const row = html("div", { class: "cw-row" }, rows);
      html("span", { class: "cw-label" }, row, label);
      const cells = html("span", { class: "cw-bits" }, row);
      bits.forEach((b, i) => {
        if (group && i && i % group === 0) html("span", { class: "gap" }, cells);
        const c = html(onClick ? "button" : "span", { class: "bit" + (cls && cls[i] ? " " + cls[i] : "") }, cells, String(b));
        if (onClick) { c.type = "button"; c.addEventListener("click", () => onClick(i)); c.setAttribute("aria-label", `data bit ${i + 1}: ${b}`); }
      });
    }

    function transmit(code) { return code.map((b) => (Math.random() < p ? b ^ 1 : b)); }

    function send() {
      const M = MODES[mode];
      const code = M.encode(message);
      const recv = transmit(code);
      last = { code, recv, dec: M.decode(recv) };
      render();
    }

    function render() {
      const M = MODES[mode];
      modeBtns.forEach((b, i) => b.classList.toggle("on", modes[i] === mode));
      rows.innerHTML = "";
      bitRow("data", message, null, (i) => { message[i] ^= 1; send(); });
      if (!last) return;
      const { code, recv, dec } = last;
      bitRow(`sent (${M.n} bits, rate ${4}/${M.n})`, code, null, null, M.groups);
      bitRow("received", recv, recv.map((b, i) => (b !== code[i] ? "flip" : "")), null, M.groups);
      bitRow("decoded", dec, dec.map((b, i) => (b !== message[i] ? "wrong" : "ok")));
      const flips = recv.filter((b, i) => b !== code[i]).length;
      const ok = dec.every((b, i) => b === message[i]);
      const verdict = html("p", { class: "cw-readout" }, rows);
      verdict.textContent = `${flips} bit${flips === 1 ? "" : "s"} flipped in transit. ` + (ok ? "The data arrived intact." : "The data arrived wrong.");
    }

    function simulate() {
      const N = 100000;
      const out = modes.map((k) => {
        const M = MODES[k];
        let bad = 0;
        for (let t = 0; t < N; t++) {
          const d = [0, 1, 2, 3].map(() => (Math.random() < 0.5 ? 1 : 0));
          const r = M.decode(transmit(M.encode(d)));
          if (r.some((b, i) => b !== d[i])) bad++;
        }
        return { k, M, bad };
      });
      stats.innerHTML = "";
      const t = html("table", {}, stats);
      const hr = html("tr", {}, html("thead", {}, t));
      ["code", "bits sent per 4 data bits", "rate", "blocks arriving wrong"].forEach((h) => html("th", {}, hr, h));
      const tb = html("tbody", {}, t);
      out.forEach(({ M, bad }) => {
        const tr = html("tr", {}, tb);
        html("td", {}, tr, M.label);
        html("td", {}, tr, String(M.n));
        html("td", {}, tr, (4 / M.n).toFixed(2));
        html("td", {}, tr, `${((100 * bad) / N).toFixed(2)}%`);
      });
      html("p", { class: "cw-note" }, stats, `${N.toLocaleString()} random 4-bit blocks per code, each bit flipping with chance ${Math.round(p * 100)}%.`);
    }

    send();
  }


  // ---------- widget: layers (encoding, one parity layer at a time) ----------
  // One row per layer: data on top, then parity layer p down to layer 1. Each parity
  // corner has a line to every other corner of its group, all of them in rows above it.
  function layers(host) {
    const m = +(host.dataset.m || 4);
    const p = +(host.dataset.p || 2);
    const M = codeModel(m, p, host.dataset.message || DEFAULT_MESSAGE[`${m},${p}`]);
    const { sent } = M;
    const rows = [{ label: "data", cs: M.data.slice().sort((a, b) => a - b) }];
    for (let w = p; w >= 1; w--) {
      const cs = M.checks.filter((c) => weight(c) === w).sort((a, b) => a - b);
      rows.push({ label: `parity layer ${w}: ${groupWord(m - w, m)}s`, cs });
    }
    const W = 760, left = 150, gapY = 130, r = 20, top = 50;
    const H = top + gapY * (rows.length - 1) + 50;
    const root = svg("svg", { viewBox: `0 0 ${W} ${H}`, class: "cube layers", role: "img" }, host);
    svg("title", {}, root).textContent = "Encoding layer by layer: each parity corner is linked to the rest of its group";
    const gLines = svg("g", {}, root), gNodes = svg("g", {}, root);
    const pos = {};
    rows.forEach((row, i) => {
      const y = top + i * gapY;
      const t = svg("text", { x: 10, y: y + 5, class: "rowlabel" }, gNodes);
      t.textContent = row.label;
      const step = (W - left - 30) / row.cs.length;
      row.cs.forEach((c, j) => (pos[c] = [left + step * (j + 0.5), y]));
    });
    const links = [];
    M.checks.forEach((v) => M.groupOf(v).forEach((c) => {
      if (c === v) return;
      const [x1, y1] = pos[v], [x2, y2] = pos[c];
      links.push({ v, c, line: svg("line", { x1, y1, x2, y2, class: "link", stroke: "#888" }, gLines) });
    }));
    const nodes = {};
    Object.keys(pos).forEach((k) => {
      const c = +k, wt = weight(c);
      const g = svg("g", { class: (wt > p ? "data" : wt === 1 ? "parity" : "parity2") + " clickable", tabindex: "0", role: "button" }, gNodes);
      svg("circle", { cx: pos[c][0], cy: pos[c][1], r, fill: "none", stroke: "#d63384", "stroke-width": 3 }, g);
      const v = svg("text", { x: pos[c][0], y: pos[c][1] + 7, "text-anchor": "middle", class: "value" }, g);
      v.textContent = sent[c];
      const nm = svg("text", { x: pos[c][0], y: pos[c][1] + (wt > p ? -r - 8 : r + 20), "text-anchor": "middle", class: "name" }, g);
      nm.textContent = name(c, m);
      g.setAttribute("aria-label", `corner ${name(c, m)}, bit ${sent[c]}`);
      const on = () => select(c), off = () => select(0);
      g.addEventListener("mouseenter", on); g.addEventListener("mouseleave", off);
      g.addEventListener("focus", on); g.addEventListener("blur", off);
      g.addEventListener("click", on);
      nodes[c] = g;
    });
    const readout = html("p", { class: "cw-readout", "aria-live": "polite" }, host);
    const list = (cs) => cs.map((c) => `${name(c, m)} = ${sent[c]}`).join(", ");
    function select(c) {
      const isCheck = c && weight(c) <= p;
      const mine = links.filter((l) => (isCheck ? l.v === c : l.c === c));
      const near = new Set(mine.map((l) => (isCheck ? l.c : l.v)).concat(c ? [c] : []));
      links.forEach((l) => {
        const lit = mine.includes(l);
        l.line.classList.toggle("lit", lit);
        l.line.classList.toggle("one", lit && sent[l.c] === 1);
        l.line.classList.toggle("dim", !!c && !lit);
      });
      Object.keys(nodes).forEach((k) => nodes[k].classList.toggle("dim", !!c && !near.has(+k)));
      if (!c) {
        readout.textContent = "Hover over or tap a parity corner to see the corners its group links to.";
      } else if (isCheck) {
        const rest = mine.map((l) => l.c);
        const ones = rest.filter((x) => sent[x]).length;
        readout.textContent = `The ${groupWord(m - weight(c), m)} of ${name(c, m)} links to ${list(rest)}: ${ones} ones, ` +
          `so ${name(c, m)} = ${ones % 2}${ones % 2 ? " to make the count even" : ""}.`;
      } else {
        readout.textContent = `Data corner ${name(c, m)} = ${sent[c]} sits in the groups of ${mine.map((l) => name(l.v, m)).join(", ")}.`;
      }
    }
    select(0);
  }


  // ---------- widget: footprint (a codeword is the XOR of its switches' footprints) ----------
  // data-switches: the corners whose switch is 1; data-flips: the flipped corners of the received word.
  function footprint(host) {
    const m = +(host.dataset.m || 4);
    const p = +(host.dataset.p || 2);
    const M = codeModel(m, p, host.dataset.message || DEFAULT_MESSAGE[`${m},${p}`]);
    const { n, sent } = M;
    const switches = (host.dataset.switches || "").split(",").filter(Boolean).map((x) => parseInt(x, 2));
    const flips = (host.dataset.flips || "").split(",").filter(Boolean).map((x) => parseInt(x, 2));
    const received = sent.slice();
    flips.forEach((c) => (received[c] ^= 1));
    const inside = (c, v) => c && (c & v) === c;
    const colours = ["fpA", "fpB", "fpC"];

    const bar1 = html("div", { class: "cw-controls" }, host);
    html("span", {}, bar1, "Start from:");
    const baseBtns = ["nothing", "the received word"].map((t, i) => {
      const b = html("button", { type: "button", class: "seg" }, bar1, t);
      b.addEventListener("click", () => { fromReceived = i === 1; render(); });
      return b;
    });
    const bar2 = html("div", { class: "cw-controls" }, host);
    html("span", {}, bar2, "Flip the subcube below:");
    const swBtns = switches.map((v, i) => {
      const b = html("button", { type: "button", class: "seg " + colours[i % 3] }, bar2, name(v, m));
      b.addEventListener("click", () => { on[i] = !on[i]; focus = on[i] ? i : on.lastIndexOf(true); render(); });
      b.addEventListener("mouseenter", () => { hover = i; render(); });
      b.addEventListener("mouseleave", () => { hover = -1; render(); });
      return b;
    });
    const pic = drawCube(host, m, { drop0: true, label: "Switch subcubes on the tesseract" });
    const readout = html("p", { class: "cw-readout", "aria-live": "polite" }, host);

    let fromReceived = false, on = switches.map(() => false), focus = -1, hover = -1;
    pic.nodes.forEach((node, c) => { if (!node.removed) node.g.classList.add(weight(c) > p ? "data" : weight(c) === 1 ? "parity" : "parity2"); });

    function render() {
      baseBtns.forEach((b, i) => b.classList.toggle("on", (i === 1) === fromReceived));
      swBtns.forEach((b, i) => { b.classList.toggle("on", on[i]); b.setAttribute("aria-pressed", on[i]); });
      const word = fromReceived ? received.slice() : new Array(n).fill(0);
      switches.forEach((v, i) => { if (on[i]) for (let c = 1; c < n; c++) if (inside(c, v)) word[c] ^= 1; });
      const shown = hover >= 0 ? hover : focus;
      const v = shown >= 0 ? switches[shown] : 0;
      pic.nodes.forEach((node, c) => {
        if (node.removed) return;
        node.value.textContent = word[c];
        node.g.classList.toggle("flipped", fromReceived && flips.includes(c));
        node.g.classList.toggle("dim", v > 0 && !inside(c, v));
        colours.forEach((k, i) => node.g.classList.toggle(k, shown === i && inside(c, v)));
      });
      const free = v ? (~v & (n - 1)) : 0;
      pic.edges.forEach((e) => {
        colours.forEach((k) => e.line.classList.remove(k));
        e.line.classList.remove("fpCopy");
        if (v && inside(e.a, v) && inside(e.b, v)) e.line.classList.add(colours[shown % 3]);
        else if (free && !(free & (free - 1)) && e.a > 0 && (e.a ^ e.b) === free) e.line.classList.add(colours[shown % 3], "fpCopy");
      });

      const picked = switches.filter((_, i) => on[i]).map((x) => name(x, m));
      const ones = []; for (let c = 1; c < n; c++) if (word[c]) ones.push(c);
      const same = (a, b) => a.length === b.length && a.every((x, i) => x === b[i]);
      const sentOnes = []; for (let c = 1; c < n; c++) if (sent[c]) sentOnes.push(c);
      const flipSorted = flips.slice().sort((a, b) => a - b);
      let t;
      if (!fromReceived) {
        if (!picked.length) t = "Pick a switch to flip the subcube below it. Hover over a button to see its corners.";
        else if (same(ones, sentOnes)) t = `Flipping the subcubes below ${picked.join(", ")} gives the encoded codeword, with ${M.data.map((c) => sent[c]).join("")} on the data corners.`;
        else t = `Flipping the subcubes below ${picked.join(", ")}: ${ones.length} corners are 1.`;
      } else {
        if (!picked.length) t = `The received word: the codeword with ${flips.map((c) => name(c, m)).join(", ")} flipped.`;
        else if (same(ones, flipSorted)) t = `Every answer is cancelled. Only the flipped corners are left: ${flipSorted.map((c) => name(c, m)).join(", ")}.`;
        else if (ones.length === n - 1 - flips.length && flips.every((c) => !word[c])) t = `What is left is all 1s, the subcube below ${name(n - 1, m)}, except the ${flips.length} flipped corners, which show 0. This is what ${name(n - 1, m)} votes on.`;
        else t = `Received word with the subcubes below ${picked.join(", ")} flipped: ${ones.length} corners are 1.`;
      }
      readout.textContent = t;
    }
    render();
  }

  const WIDGETS = { "face-flip": faceFlip, vote, channel, layers, footprint };

  function init() {
    document.querySelectorAll(".cw[data-widget]").forEach((host) => {
      const make = WIDGETS[host.dataset.widget];
      if (!make || host.dataset.ready) return;
      host.dataset.ready = "1";
      host.querySelectorAll("noscript").forEach((e) => e.remove());
      const caption = host.querySelector("figcaption");
      make(host);
      if (caption) host.appendChild(caption);
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();

  window.HyperCube = { layout, drawCube, WIDGETS, init };
})();
