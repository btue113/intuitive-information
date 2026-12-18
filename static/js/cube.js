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

  // ---------- widget: reads (summing each group on its own re-reads shared corners) ----------
  // 3-cube with p = 1: pick which faces to sum; every corner shows how often it was read.
  function reads(host) {
    const m = 3, n = 8, faces = [4, 2, 1];
    const bar = html("div", { class: "cw-controls" }, host);
    html("span", {}, bar, "Sum the face of:");
    const btns = faces.map((v, i) => {
      const b = html("button", { type: "button", class: "seg" }, bar, name(v, m));
      b.addEventListener("click", () => { on[i] = !on[i]; render(); });
      b.addEventListener("mouseenter", () => { hover = i; render(); });
      b.addEventListener("mouseleave", () => { hover = -1; render(); });
      b.addEventListener("focus", () => { hover = i; render(); });
      b.addEventListener("blur", () => { hover = -1; render(); });
      return b;
    });
    const pic = drawCube(host, m, { drop0: true, label: "Corner reads when each face is summed on its own" });
    const polys = faces.map((v) => {
      const [a, b] = [1, 2, 4].filter((x) => !(x & v));
      return svg("polygon", { points: [v, v | a, v | a | b, v | b].map((c) => pic.pos[c].join(",")).join(" "), class: "group", fill: "none" }, pic.gGroups);
    });
    const readout = html("p", { class: "cw-readout", "aria-live": "polite" }, host);
    pic.nodes.forEach((node, c) => { if (!node.removed) node.g.classList.add(weight(c) > 1 ? "data" : "parity"); });
    let on = faces.map(() => true), hover = -1;

    function render() {
      btns.forEach((b, i) => { b.classList.toggle("on", on[i]); b.setAttribute("aria-pressed", on[i]); });
      const picked = faces.filter((_, i) => on[i]);
      const total = [];
      pic.nodes.forEach((node, c) => {
        if (node.removed) return;
        const k = picked.filter((v) => (c & v) === v).length;
        total[c] = k;
        node.value.textContent = k ? `×${k}` : "";
        node.g.classList.toggle("reread", k > 1);
        node.g.classList.toggle("dim", hover >= 0 && (c & faces[hover]) !== faces[hover]);
        node.g.setAttribute("aria-label", `corner ${name(c, m)}, read ${k} time${k === 1 ? "" : "s"}`);
      });
      polys.forEach((p, i) => { p.classList.toggle("focus", hover === i); p.classList.toggle("summed", on[i] && hover !== i); });
      pic.edges.forEach((e) => {
        const shared = e.a > 0 && picked.filter((v) => (e.a & v) === v && (e.b & v) === v).length > 1;
        e.line.classList.toggle("reread", shared);
      });
      const sum = total.reduce((a, k) => a + (k || 0), 0);
      const again = [];
      for (let c = 1; c < n; c++) if (total[c] > 1) again.push(`${name(c, m)} ×${total[c]}`);
      readout.textContent = !picked.length
        ? "Pick a face to sum its 4 corners."
        : `${sum} reads of 7 corners.` + (again.length ? ` Read more than once: ${again.join(", ")}. Red edges are summed in more than one face.` : "");
    }
    render();
  }

  // ---------- widget: copyreads (copy_parity reads a voter's copies one corner at a time) ----------
  // 3-cube with p = 1; data-flips: flipped corners of the received word.
  function copyreads(host) {
    const m = 3, p = 1;
    const M = codeModel(m, p, host.dataset.message || DEFAULT_MESSAGE["3,1"]);
    const { n } = M;
    const flips = (host.dataset.flips || "").split(",").filter(Boolean).map((x) => parseInt(x, 2));
    const word = M.sent.slice();
    flips.forEach((c) => (word[c] ^= 1));
    const voters = [6, 5, 3];
    // data-mode="mask": read a whole copy at once (one AND and one popcount)
    const perCopy = host.dataset.mode === "mask";

    // the reads in the order Part 2's loops make them
    function readsOf(v) {
      const free = ~v & (n - 1), out = [];
      for (let f = v; f; f = (f - 1) & v) {
        if (perCopy) { out.push({ f, cs: [f, f | free] }); continue; }
        for (let g = free; ; g = (g - 1) & free) { out.push({ f, cs: [f | g] }); if (!g) break; }
      }
      return out;
    }

    const bar = html("div", { class: "cw-controls" }, host);
    html("span", {}, bar, "Voter:");
    const vBtns = voters.map((v) => {
      const b = html("button", { type: "button", class: "seg" }, bar, name(v, m));
      b.addEventListener("click", () => { voter = v; k = 0; render(); });
      return b;
    });
    const pic = drawCube(host, m, { drop0: true, label: "copy_parity reading the copies of one voter" });
    const gCopies = svg("g", {});
    pic.root.insertBefore(gCopies, pic.root.querySelector(".nodes"));
    const row = html("div", { class: "cw-row" }, host);
    html("span", { class: "cw-label" }, row, "word[0..8] in memory");
    const bits = html("div", { class: "cw-bits" }, row);
    const cells = [];
    for (let c = 0; c < n; c++) {
      const cell = html("span", { class: "bit", title: name(c, m) }, bits, c ? String(word[c]) : "·");
      cells.push(cell);
    }
    const idx = html("div", { class: "cw-row" }, host);
    html("span", { class: "cw-label" }, idx, "");
    const names = html("div", { class: "cw-bits cw-idx" }, idx);
    for (let c = 0; c < n; c++) html("span", { class: "bit" }, names, name(c, m));
    const maskCells = [];
    if (perCopy) {
      const mrow = html("div", { class: "cw-row" }, host);
      host.insertBefore(mrow, idx);
      html("span", { class: "cw-label" }, mrow, "mask");
      const mbits = html("div", { class: "cw-bits" }, mrow);
      for (let c = 0; c < n; c++) maskCells.push(html("span", { class: "bit mask" }, mbits, ""));
    }
    const readout = html("p", { class: "cw-readout", "aria-live": "polite" }, host);
    const btns = html("div", { class: "cw-buttons" }, host);
    const stepBtn = html("button", { type: "button" }, btns, perCopy ? "Read the next copy" : "Read the next corner");
    const allBtn = html("button", { type: "button" }, btns, "Read all");
    const resetBtn = html("button", { type: "button" }, btns, "Reset");
    stepBtn.addEventListener("click", () => { k++; render(); });
    allBtn.addEventListener("click", () => { k = readsOf(voter).length; render(); });
    resetBtn.addEventListener("click", () => { k = 0; render(); });
    pic.nodes.forEach((node, c) => { if (!node.removed) node.g.classList.add(weight(c) > p ? "data" : "parity"); });

    let voter = 6, k = 0;
    function render() {
      vBtns.forEach((b, i) => b.classList.toggle("on", voters[i] === voter));
      const list = readsOf(voter), done = list.slice(0, k), cur = k && (perCopy || k < list.length) ? list[k - 1] : null;
      const copies = [...new Set(list.map((r) => r.f))];
      const free = ~voter & (n - 1);
      const xorOf = (f) => word[f] ^ word[f | free];
      const finished = (f) => done.filter((r) => r.f === f).reduce((a, r) => a + r.cs.length, 0) === 2;
      gCopies.replaceChildren();
      copies.forEach((f) => {
        const a = pic.pos[f], b = pic.pos[f | free];
        const cls = "copy" + (finished(f) ? (xorOf(f) ? " says1" : " says0") : "") + (flips.some((c) => c === f || c === (f | free)) ? " spoiled" : "");
        svg("line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1], class: cls, stroke: "#999" }, gCopies);
      });
      pic.nodes.forEach((node, c) => {
        if (node.removed) return;
        node.value.textContent = word[c];
        node.g.classList.toggle("flipped", flips.includes(c));
        node.g.classList.toggle("lit", !!cur && cur.cs.includes(c));
        node.g.classList.toggle("dim", !copies.some((f) => c === f || c === (f | free)));
      });
      cells.forEach((cell, c) => {
        cell.className = "bit" + (c === 0 ? " off" : "") + (flips.includes(c) ? " flip" : "") +
          (cur && cur.cs.includes(c) ? " reading" : done.some((r) => r.cs.includes(c)) ? " read" : "");
      });
      maskCells.forEach((cell, c) => {
        const on = !!cur && cur.cs.includes(c);
        cell.textContent = on ? "1" : "";
        cell.classList.toggle("reading", on);
      });
      stepBtn.disabled = allBtn.disabled = k >= list.length;
      const said = copies.filter(finished).map((f) => xorOf(f));
      const ones = said.filter(Boolean).length;
      if (!k) {
        readout.textContent = `Voter ${name(voter, m)} has ${copies.length} copies of its edge: ${copies.map((f) => `${name(f, m)}–${name(f | free, m)}`).join(", ")}. ${perCopy ? "Each copy is one mask over the word in memory." : "copy_parity reads them one corner at a time."}`;
      } else if (perCopy && k < list.length) {
        const kept = cur.cs.map((c) => word[c]), ones1 = kept.filter(Boolean).length;
        readout.textContent = `Mask = 1s at ${cur.cs.map((c) => name(c, m)).join(", ")}. word & mask keeps ${kept.join(", ")}: ${ones1} one${ones1 === 1 ? "" : "s"}, so copy ${name(cur.f, m)}–${name(cur.f | free, m)} says ${ones1 & 1}. One AND and one popcount. Copy ${k} of ${list.length}.`;
      } else if (perCopy) {
        readout.textContent = `${list.length} copies, one AND and one popcount each, instead of ${2 * list.length} single reads. The copies say ${said.join(", ")}: ${name(voter, m)} votes ${ones * 2 > said.length ? 1 : 0}, ${Math.max(ones, said.length - ones)} to ${Math.min(ones, said.length - ones)}.`;
      } else if (k < list.length) {
        readout.textContent = `copy_parity(word, ${name(voter, m)}, ${name(cur.f, m)}) reads word[${name(cur.cs[0], m)}] = ${word[cur.cs[0]]}. Read ${k} of ${list.length}.`;
      } else {
        readout.textContent = `${list.length} reads, one corner at a time, for one data bit. The copies say ${said.join(", ")}: ${name(voter, m)} votes ${ones * 2 > said.length ? 1 : 0}, ${Math.max(ones, said.length - ones)} to ${Math.min(ones, said.length - ones)}.`;
      }
    }
    render();
  }

  // ---------- widget: pollall (decode polls every copy of every data corner) ----------
  // 3-cube with p = 1: voters 110, 101, 011 poll edges, then 111 polls single corners.
  function pollall(host) {
    const m = 3, p = 1, n = 8;
    const voters = [6, 5, 3, 7];
    // data-mode="plan": each voter polls only the 2^(p+1) - 1 = 3 copies of its layer's plan.
    const planMode = host.dataset.mode === "plan";
    const allCopies = (v) => {
      const free = ~v & (n - 1), out = [];
      for (let f = v; f; f = (f - 1) & v) out.push([f, f | free].filter((c, i, a) => a.indexOf(c) === i));
      return out;
    };
    // The plan for a layer: which of the voter's 1s to clear (bit j = its j-th lowest 1),
    // copies that keep more 1s first, ties as in the crate; the first 2^(p+1) - 1 entries.
    const rev = (c, w) => { let r = 0; for (let i = 0; i < w; i++) if (c >> i & 1) r |= 1 << (w - 1 - i); return r; };
    const planFor = (w) => [...Array((1 << w) - 1).keys()]
      .sort((a, b) => weight(a) - weight(b) || rev(a, w) - rev(b, w)).slice(0, (1 << (p + 1)) - 1);
    const planCopies = (v) => {
      const pos = []; for (let b = 1; b < n; b <<= 1) if (v & b) pos.push(b);
      const free = ~v & (n - 1);
      return planFor(pos.length).map((cmp) => {
        let base = v; pos.forEach((b, j) => { if (cmp >> j & 1) base ^= b; });
        return [base, base | free].filter((c, i, a) => a.indexOf(c) === i);
      });
    };
    const copiesOf = planMode ? planCopies : allCopies;
    const bar = html("div", { class: "cw-controls" }, host);
    html("span", {}, bar, "Voters:");
    const chips = voters.map((v, i) => {
      const b = html("button", { type: "button", class: "seg" }, bar, name(v, m));
      b.addEventListener("click", () => { j = i + 1; render(); });
      return b;
    });
    const pic = drawCube(host, m, { drop0: true, label: planMode ? "Corner reads with one voting plan per layer" : "Corner reads while decode polls every voter" });
    const gCopies = svg("g", {});
    pic.root.insertBefore(gCopies, pic.root.querySelector(".nodes"));
    const readout = html("p", { class: "cw-readout", "aria-live": "polite" }, host);
    const btns = html("div", { class: "cw-buttons" }, host);
    const nextBtn = html("button", { type: "button" }, btns, "Next voter");
    const allBtn = html("button", { type: "button" }, btns, "All voters");
    const resetBtn = html("button", { type: "button" }, btns, "Reset");
    nextBtn.addEventListener("click", () => { j++; render(); });
    allBtn.addEventListener("click", () => { j = voters.length; render(); });
    resetBtn.addEventListener("click", () => { j = 0; render(); });
    pic.nodes.forEach((node, c) => { if (!node.removed) node.g.classList.add(weight(c) > p ? "data" : "parity"); });
    let j = 0;

    function render() {
      chips.forEach((b, i) => { b.classList.toggle("on", i < j); b.classList.toggle("cur", i === j - 1); });
      const count = new Array(n).fill(0);
      voters.slice(0, j).forEach((v) => copiesOf(v).forEach((cp) => cp.forEach((c) => count[c]++)));
      const cur = j ? voters[j - 1] : 0;
      const curCopies = cur ? copiesOf(cur) : [];
      gCopies.replaceChildren();
      curCopies.filter((cp) => cp.length === 2).forEach(([a, b], i) => {
        svg("line", { x1: pic.pos[a][0], y1: pic.pos[a][1], x2: pic.pos[b][0], y2: pic.pos[b][1], class: "copy polled", stroke: "#999" }, gCopies);
        if (planMode) {
          const t = svg("text", { x: (pic.pos[a][0] + pic.pos[b][0]) / 2, y: (pic.pos[a][1] + pic.pos[b][1]) / 2 - 8, class: "sw-head", "text-anchor": "middle" }, gCopies);
          t.textContent = String(i + 1);
        }
      });
      if (planMode) curCopies.forEach((cp, i) => {
        if (cp.length !== 1) return;
        const [x, y] = pic.pos[cp[0]];
        const t = svg("text", { x: x - 30, y: y - 22, class: "sw-head", "text-anchor": "middle" }, gCopies);
        t.textContent = String(i + 1);
      });
      const curCorners = new Set(curCopies.flat());
      pic.nodes.forEach((node, c) => {
        if (node.removed) return;
        node.value.textContent = count[c] ? `×${count[c]}` : "";
        node.g.classList.toggle("polled", curCorners.has(c));
        node.g.setAttribute("aria-label", `corner ${name(c, m)}, read ${count[c]} times`);
      });
      nextBtn.disabled = allBtn.disabled = j >= voters.length;
      const total = count.reduce((a, b) => a + b, 0);
      if (planMode) {
        const names = (cps) => cps.map((cp) => cp.map((c) => name(c, m)).join("–")).join(", ");
        if (!j) {
          readout.textContent = "Each layer shares one plan of 3 copies. 110, 101 and 011 follow 11, 01, 10 at their two 1s: for 110 that is 11*, 01*, 10*. 111 uses 111, 011, 101, the first 3 of its 7 copies.";
        } else {
          const what = curCopies[0].length === 2 ? "edges" : "single corners";
          readout.textContent = `Voter ${name(cur, m)} follows the plan: ${what} ${names(curCopies)}, in that order. ` +
            (j < voters.length ? `${total} reads so far.` : `In all, ${total} reads instead of 25: 111 polls 3 corners, not 7. A voter can also stop once 2 copies agree.`);
        }
      } else if (!j) {
        readout.textContent = "decode polls the data corners layer by layer: 110, 101 and 011 poll 3 edges each, then 111 polls 7 single corners.";
      } else {
        const cps = curCopies.length, reads = curCopies.flat().length;
        const what = cps && curCopies[0].length === 2 ? `${cps} edges` : `${cps} single corners`;
        readout.textContent = `Voter ${name(cur, m)} polls ${what}: ${reads} reads, covering ${curCorners.size} of the 7 corners. ` +
          (j < voters.length ? `${total} reads so far.` : `In all, ${total} reads of 7 corners for 4 data bits: every voter reads nearly the whole cube.`);
      }
    }
    render();
  }

  // ---------- widget: sweep (one pass per axis computes every group) ----------
  // 3-cube with p = 1, starting from the data with every parity corner at 0.
  function sweep(host) {
    const m = 3, p = 1, n = 8;
    const M = codeModel(m, p, host.dataset.message || DEFAULT_MESSAGE["3,1"]);
    const start = new Array(n).fill(0);
    M.data.forEach((c) => (start[c] = M.sent[c]));
    const axisName = ["last", "middle", "first"];

    const pic = drawCube(host, m, { drop0: true, label: "The sweep on the 3-cube, one pass per axis" });
    const defs = svg("defs", {}, pic.root);
    const mk = svg("marker", { id: "sw-arrow", viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 5, markerHeight: 5, orient: "auto-start-reverse" }, defs);
    svg("path", { d: "M0,0 L10,5 L0,10 z", class: "sw-head" }, mk);
    const gArrows = svg("g", {});
    pic.root.insertBefore(gArrows, pic.root.querySelector(".nodes"));
    // data-follow: show which corners have been added into one corner so far
    let follow = host.dataset.follow ? parseInt(host.dataset.follow, 2) : 0;
    const picks = [];
    if (follow) {
      const bar = html("div", { class: "cw-controls" }, host);
      host.insertBefore(bar, pic.root);
      html("span", {}, bar, "Follow corner:");
      for (let c = 1; c < n; c++) {
        const b = html("button", { type: "button", class: "seg" }, bar, name(c, m));
        b.addEventListener("click", () => { follow = c; render(); });
        picks[c] = b;
      }
    }
    const list = html("ol", { class: "cw-steps" }, host);
    const readout = html("p", { class: "cw-readout", "aria-live": "polite" }, host);
    const btns = html("div", { class: "cw-buttons" }, host);
    const nextBtn = html("button", { type: "button" }, btns, "Next pass");
    const resetBtn = html("button", { type: "button" }, btns, "Reset");
    nextBtn.addEventListener("click", () => { k++; render(); });
    resetBtn.addEventListener("click", () => { k = 0; render(); });
    pic.nodes.forEach((node, c) => { if (!node.removed) node.g.classList.add(weight(c) > p ? "data" : "parity"); });
    let k = 0;

    function render() {
      const vals = start.slice(), lines = [];
      for (let j = 0; j < k; j++) {
        const bit = 1 << j, adds = [];
        for (let c = 1; c < n; c++) {
          if (c & bit) continue;
          const before = vals[c], add = vals[c | bit];
          vals[c] ^= add;
          adds.push({ to: c, from: c | bit, text: `${name(c, m)} adds ${name(c | bit, m)}: ${before} ⊕ ${add} = ${vals[c]}` });
        }
        lines.push({ j, adds });
      }
      const cur = k ? lines[k - 1] : null;
      const low = (1 << k) - 1;
      // after k passes, follow holds the corners that match it above bit k and contain its 1s below
      const inSet = (c) => (c & ~low) === (follow & ~low) && (c & follow & low) === (follow & low);
      gArrows.replaceChildren();
      (cur ? cur.adds : []).forEach(({ to, from }) => {
        const [x1, y1] = pic.pos[from], [x2, y2] = pic.pos[to];
        const len = Math.hypot(x2 - x1, y2 - y1), ux = (x2 - x1) / len, uy = (y2 - y1) / len, r = pic.r + 6;
        const mine = follow && to === follow;
        svg("line", { x1: x1 + ux * r, y1: y1 + uy * r, x2: x2 - ux * r, y2: y2 - uy * r, class: "sw-arrow" + (follow && !mine ? " faint" : ""), "marker-end": follow && !mine ? "none" : "url(#sw-arrow)" }, gArrows);
      });
      const targets = new Set((cur ? cur.adds : []).map((a) => a.to));
      pic.nodes.forEach((node, c) => {
        if (node.removed) return;
        node.value.textContent = vals[c];
        node.g.classList.toggle("polled", !follow && targets.has(c));
        node.g.classList.toggle("inset", !!follow && inSet(c));
        node.g.classList.toggle("followed", c === follow);
      });
      picks.forEach((b, c) => b && b.classList.toggle("on", c === follow));
      list.replaceChildren();
      lines.forEach(({ j, adds }) => {
        const li = html("li", { class: j === k - 1 ? "cur" : "" }, list);
        li.textContent = `Pass ${j + 1} (${axisName[j]} bit): ` + adds.map((a) => a.text).join("; ");
      });
      nextBtn.disabled = k >= m;
      if (follow) {
        const set = []; for (let c = 1; c < n; c++) if (inSet(c)) set.push(name(c, m));
        const what = { 1: "itself", 2: "an edge", 4: "a face", 8: "the whole cube" }[set.length] || `${set.length} corners`;
        const done = k >= m;
        const gained = cur && cur.adds.some((a) => a.to === follow);
        readout.textContent = `After ${k} pass${k === 1 ? "" : "es"}, ${name(follow, m)} holds the XOR of ${set.join(", ")}: ${what}.` +
          (cur ? (gained ? ` This pass added everything ${name(follow | (1 << (k - 1)), m)} had gathered.` : ` Its ${axisName[k - 1]} bit is 1, so this pass adds nothing to it.`) : "") +
          (done ? ` That is the group of ${name(follow, m)}.` : "");
      } else if (!k) readout.textContent = `Start from the data ${M.data.map((c) => M.sent[c]).join("")} on ${M.data.map((c) => name(c, m)).join(", ")}, with the parity corners at 0.`;
      else if (k < m) readout.textContent = `Each corner with a 0 in the ${axisName[k - 1]} bit adds its neighbour with a 1 there.`;
      else readout.textContent = `9 additions. The parity corners 100, 010, 001 now hold ${[4, 2, 1].map((c) => vals[c]).join(", ")}: the parity bits Part 1 computes.`;
    }
    render();
  }

  // ---------- widget: fwht (the same sweep with (x + y, x − y): scores every first-order codeword) ----------
  // data-tallies: 8 comma-separated tallies for corners 000..111 (+ leans 0); data-flips: corners
  // that arrived wrong, ringed at the start. Every corner is kept (first order includes 000).
  function fwht(host) {
    const m = 3, n = 8;
    const start = (host.dataset.tallies || "0.4,-0.6,-0.5,1,1,1,1,0.5").split(",").map(Number);
    const flips = (host.dataset.flips || "001,010").split(",").filter(Boolean).map((x) => parseInt(x, 2));
    const axisName = ["last bit, left–right", "middle bit, top–bottom", "first bit, front–back"];
    const r1 = (x) => Math.round(x * 10) / 10;
    const fmt = (x) => { x = r1(x); return x > 0 ? `+${x.toFixed(1)}` : x < 0 ? `−${(-x).toFixed(1)}` : "0.0"; };
    const total = r1(start.reduce((s, x) => s + Math.abs(x), 0));
    const bitOf = (a, inv, x) => (weight(a & x) & 1) ^ inv;
    const word = (a, inv) => { let s = ""; for (let x = 0; x < n; x++) s += bitOf(a, inv, x) + (x === 3 ? " " : ""); return s; };
    // A slot's address digits (first to last) say whether the pattern flips across that axis.
    const digitAxis = ["front–back", "top–bottom", "left–right"];
    const recipe = (a) => {
      const flip = digitAxis.filter((_, i) => ch(a, i, m)), keep = digitAxis.filter((_, i) => !ch(a, i, m));
      if (!flip.length) return "flips across no axis";
      if (!keep.length) return "flips across every axis";
      return `flips across ${flip.join(" and ")}` + (keep.length ? ` and keeps ${keep.join(" and ")}` : "");
    };

    const pic = drawCube(host, m, { label: "The fast Walsh–Hadamard transform on the 3-cube, one pass per axis" });
    pic.root.classList.add("fw");
    // Buttons first, so they stay put while the step list below grows.
    const btns = html("div", { class: "cw-buttons" }, host);
    const nextBtn = html("button", { type: "button" }, btns, "Next pass");
    const resetBtn = html("button", { type: "button" }, btns, "Reset");
    const list = html("ol", { class: "cw-steps" }, host);
    const readout = html("p", { class: "cw-readout", "aria-live": "polite" }, host);
    nextBtn.addEventListener("click", () => { k++; render(); });
    resetBtn.addEventListener("click", () => { k = 0; sel = -1; render(); });
    let k = 0, sel = -1;
    // After the last pass, click a corner (its slot) to see the codeword its number scores.
    pic.nodes.forEach((node, c) => {
      const pick = () => { if (k >= m) { sel = c; render(); } };
      node.g.addEventListener("click", pick);
      node.g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(); } });
    });

    function render() {
      const vals = start.slice(), lines = [];
      for (let j = 0; j < k; j++) {
        const bit = 1 << j, pairs = [];
        for (let c = 0; c < n; c++) {
          if (c & bit) continue;
          const x = vals[c], y = vals[c | bit];
          vals[c] = x + y;
          vals[c | bit] = x - y;
          pairs.push(`${name(c, m)}, ${name(c | bit, m)}: (${fmt(x)}, ${fmt(y)}) → (${fmt(vals[c])}, ${fmt(vals[c | bit])})`);
        }
        lines.push({ j, pairs });
      }
      const done = k >= m;
      const order = [...Array(n).keys()].sort((a, b) => Math.abs(vals[b]) - Math.abs(vals[a]));
      const [best, second] = order;
      pic.edges.forEach((e) => e.line.classList.toggle("foldedge", k > 0 && (e.a ^ e.b) === 1 << (k - 1)));
      pic.nodes.forEach((node, c) => {
        node.value.textContent = fmt(vals[c]);
        node.value.classList.toggle("neg", r1(vals[c]) < 0);
        node.g.classList.toggle("flipped", k === 0 && flips.includes(c));
        node.g.classList.toggle("inset", done && c === best);
        node.g.classList.toggle("polled", done && c === second);
        node.g.classList.toggle("clickable", done);
        node.g.classList.toggle("followed", done && c === sel);
        node.g.classList.toggle("one", done && sel >= 0 && bitOf(sel, vals[sel] < 0 ? 1 : 0, c) === 1);
        if (done) { node.g.setAttribute("tabindex", "0"); node.g.setAttribute("role", "button"); }
        else { node.g.removeAttribute("tabindex"); node.g.removeAttribute("role"); }
      });
      list.replaceChildren();
      lines.forEach(({ j, pairs }) => {
        html("li", { class: j === k - 1 ? "cur" : "" }, list, `Pass ${j + 1} (${axisName[j]}): ` + pairs.join("; "));
      });
      nextBtn.disabled = done;
      const cost = (c) => fmt((total - Math.abs(vals[c])) / 2).replace("+", "");
      const say = (c) => `${fmt(vals[c])} at ${name(c, m)}: the codeword ${word(c, vals[c] < 0 ? 1 : 0)}, cost (${total.toFixed(1)} − ${fmt(Math.abs(vals[c])).replace("+", "")}) / 2 = ${cost(c)}`;
      if (!k) readout.textContent = `The received tallies, all zeros sent: ${flips.map((c) => name(c, m)).join(" and ")} arrived wrong. Press Next pass to combine the corners along one axis.`;
      else if (!done) readout.textContent = `Along the ${axisName[k - 1].split(", ")[1]} edges, each pair (x, y) became (x + y, x − y): the corner with a 0 in the ${axisName[k - 1].split(",")[0]} gets the sum, its neighbour the difference.`;
      else if (sel < 0) readout.textContent = `${k * n} additions and subtractions, and every corner holds one codeword's score. Largest: ${say(best)}. Runner-up: ${say(second)}. Click any corner to see its codeword.`;
      else {
        const v = vals[sel], neg = r1(v) < 0;
        readout.textContent = `Slot ${name(sel, m)}: its address ${recipe(sel)}, so its pattern is ${word(sel, 0)}. ` +
          (neg ? `Its number is ${fmt(v)}, negative, so the codeword is the pattern flipped: ${word(sel, 1)}` : `Its number is ${fmt(v)}, so the codeword is the pattern itself: ${word(sel, 0)}`) +
          ` (filled corners hold a 1), at cost (${total.toFixed(1)} − ${fmt(Math.abs(v)).replace("+", "")}) / 2 = ${cost(sel)}.`;
      }
    }
    render();
  }

  // ---------- widget: subcube (one parity corner's group, inside the full drawing) ----------
  // data-m, data-p, data-message, data-corner: draws the whole cube but shows only group(corner),
  // and compares the parity bit one sweep gives (parity corners above still 0) with the codeword's.
  function subcube(host) {
    const m = +(host.dataset.m || 4), p = +(host.dataset.p || 2);
    const M = codeModel(m, p, host.dataset.message || DEFAULT_MESSAGE[`${m},${p}`]);
    const n = 1 << m;
    const v = parseInt(host.dataset.corner || "0010", 2);
    const inGroup = (c) => c > 0 && (c & v) === v;

    const bar = html("div", { class: "cw-controls" }, host);
    html("span", {}, bar, "Parity corners above " + name(v, m) + ":");
    const modes = ["still 0 (one sweep)", "filled in (codeword)"].map((label, i) => {
      const b = html("button", { type: "button", class: "seg" }, bar, label);
      b.addEventListener("click", () => { filled = i === 1; render(); });
      return b;
    });
    const pic = drawCube(host, m, { drop0: true, label: `The group of ${name(v, m)} in the ${m}-cube` });
    const readout = html("p", { class: "cw-readout", "aria-live": "polite" }, host);
    pic.nodes.forEach((node, c) => {
      if (!inGroup(c)) { node.g.classList.add("hidden"); return; }
      const wt = weight(c);
      node.g.classList.add(wt > p ? "data" : wt === 1 ? "parity" : "parity2");
    });
    pic.edges.forEach((e) => { if (!inGroup(e.a) || !inGroup(e.b)) e.line.classList.add("hidden"); });
    // crop the view to the visible corners
    const shown = pic.pos.filter((_, c) => inGroup(c));
    const xs = shown.map((q) => q[0]), ys = shown.map((q) => q[1]), pad = pic.r + 40;
    const x0 = Math.min(...xs) - pad, y0 = Math.min(...ys) - pad;
    pic.root.setAttribute("viewBox", `${x0} ${y0} ${Math.max(...xs) - x0 + pad} ${Math.max(...ys) - y0 + pad}`);
    pic.root.classList.add("wide");
    let filled = false;

    function render() {
      modes.forEach((b, i) => b.classList.toggle("on", (i === 1) === filled));
      const val = (c) => (c === v ? 0 : weight(c) > p || filled ? M.sent[c] : 0);
      const rest = []; for (let c = 1; c < n; c++) if (inGroup(c) && c !== v) rest.push(c);
      const bit = rest.reduce((a, c) => a ^ val(c), 0);
      pic.nodes.forEach((node, c) => {
        if (!inGroup(c)) return;
        const parityAbove = c !== v && weight(c) <= p;
        node.value.textContent = c === v ? bit : val(c);
        node.g.classList.toggle("pendingp", !filled && parityAbove);
        node.g.classList.toggle("diff", filled && parityAbove && M.sent[c] === 1);
        node.g.classList.toggle("followed", c === v);
      });
      readout.textContent = `${name(v, m)} = ${rest.map((c) => name(c, m)).join(" ⊕ ")} = ${rest.map(val).join(" ⊕ ")} = ${bit}. ` +
        (filled ? "That is the codeword's bit: its group is even."
          : bit === M.sent[v] ? "This happens to match the codeword."
          : `The codeword has ${M.sent[v]} here: the parity corners above ${name(v, m)} were still 0.`);
    }
    render();
  }

  // ---------- widget: fold (one level of the folding decoder on the tesseract) ----------
  // data-message, data-flips: Part 2's tesseract (m = 4, p = 2). Fold the halves 0xyz and 1xyz
  // into u (a repetition code), combine them into c (first order), then rebuild (c xor u, c).
  function fold(host) {
    const m = 4, p = 2, n = 16, h = 8;
    const M = codeModel(m, p, host.dataset.message || DEFAULT_MESSAGE["4,2"]);
    const flips = (host.dataset.flips || "").split(",").filter(Boolean).map((x) => parseInt(x, 2));
    const sent = M.sent.slice();
    sent[0] = sent.reduce((a, b) => a ^ b, 0); // corner 0 as the full code's parity bit
    const rx = sent.slice();
    flips.forEach((c) => (rx[c] ^= 1));
    const tally = rx.map((b, i) => (i === 0 ? 0 : b ? -1 : 1));
    const sgn = (x) => (x > 0) - (x < 0);
    const a = tally.slice(0, h), b = tally.slice(h);
    const fv = a.map((x, i) => sgn(x) * sgn(b[i]) * Math.min(Math.abs(x), Math.abs(b[i])));
    const fsum = fv.reduce((s, x) => s + x, 0);
    const u = new Array(h).fill(fsum < 0 ? 1 : 0);
    const gv = a.map((x, i) => (u[i] ? b[i] - x : b[i] + x));
    let best = null; // first order on the 3-cube: score all 16 codewords
    for (let A = 0; A < 8; A++) for (let B = 0; B < 2; B++) {
      const cw = []; for (let i = 0; i < h; i++) cw.push((weight(A & i) + B) & 1);
      const score = cw.reduce((s, ci, i) => s + (ci ? -gv[i] : gv[i]), 0);
      if (!best || score > best.score) best = { score, cw };
    }
    const c = best.cw;
    const out = c.map((ci, i) => ci ^ u[i]).concat(c);
    const fmt = (x) => (x > 0 ? `+${x}` : x < 0 ? `−${-x}` : "0");

    const pic = drawCube(host, m, { drop0: true, label: "The received tesseract" });
    pic.nodes.forEach((node, cc) => { if (!node.removed) node.g.classList.add(weight(cc) > p ? "data" : weight(cc) === 1 ? "parity" : "parity2"); });
    const pair = html("div", { class: "cw-pair" }, host);
    const half = (title) => {
      const box = html("div", {}, pair);
      const ttl = html("p", { class: "cw-note" }, box, title);
      const q = drawCube(box, 3, { label: title });
      return { q, ttl };
    };
    const U = half("u: inner ⊕ outer, folded"), Cc = half("c: inner and outer, combined");
    const list = html("ol", { class: "cw-steps" }, host);
    const readout = html("p", { class: "cw-readout", "aria-live": "polite" }, host);
    const btns = html("div", { class: "cw-buttons" }, host);
    const nextBtn = html("button", { type: "button" }, btns, "Next step");
    const resetBtn = html("button", { type: "button" }, btns, "Reset");
    nextBtn.addEventListener("click", () => { k++; render(); });
    resetBtn.addEventListener("click", () => { k = 0; render(); });
    let k = 0;
    const STEPS = [
      `Fold: each corner xyz of u gets f(a, b) from 0xyz and 1xyz: ${fv.map(fmt).join(", ")}.`,
      `Decode u. With p = 2 layers the 3-cube is a repetition code, all 8 corners equal: the sum is ${fmt(fsum)}, so every bit of u is ${u[0]}.`,
      `Combine: each corner of c gets ${u[0] ? "b − a" : "b + a"}: ${gv.map(fmt).join(", ")}.`,
      `Decode c. With p − 1 = 1 layer the 3-cube is first order: of its 16 codewords, ${c.join("")} agrees best with the tallies (score +${best.score}: the tallies it agrees with minus the ones it disagrees with).`,
      `Rebuild: outer = c, inner = c ⊕ u.`,
    ];

    function render() {
      pic.edges.forEach((e) => e.line.classList.toggle("foldedge", (k === 1 || k === 3) && (e.a ^ e.b) === 8 && e.a > 0));
      const final = k >= 5;
      pic.nodes.forEach((node, cc) => {
        if (node.removed) return;
        node.value.textContent = final ? out[cc] : fmt(tally[cc]);
        node.g.classList.toggle("flipped", !final && flips.includes(cc));
        node.g.classList.toggle("fixed", final && flips.includes(cc));
      });
      U.q.nodes.forEach((node, i) => { node.value.textContent = k >= 2 ? u[i] : k >= 1 ? fmt(fv[i]) : ""; node.g.classList.toggle("dim", k < 1); });
      Cc.q.nodes.forEach((node, i) => { node.value.textContent = k >= 4 ? c[i] : k >= 3 ? fmt(gv[i]) : ""; node.g.classList.toggle("dim", k < 3); });
      list.replaceChildren();
      STEPS.slice(0, k).forEach((s, i) => html("li", { class: i === k - 1 ? "cur" : "" }, list, s));
      nextBtn.disabled = k >= STEPS.length;
      const right = out.every((bit, i) => i === 0 || bit === sent[i]);
      readout.textContent = !k
        ? `The received tesseract as tallies: 0 → +1, 1 → −1, and the removed corner 0000 is 0. Flipped: ${flips.map((x) => name(x, m)).join(", ")}.`
        : final
          ? `The tesseract is the codeword again${right ? "" : " (not quite)"}: the ${flips.length} flipped corners are corrected, after one fold and two small decodes.`
          : `Step ${k} of ${STEPS.length}.`;
    }
    render();
  }

  // ---------- widget: encode (Part 4's (15, 7) code: clear the data with rotated copies of the seed) ----------
  // data-message: the 7 data bits for positions 8..14. Corners are labelled by ring position:
  // position i holds alpha^i, walked from 0001 by "shift left, XOR in 0011 on overflow".
  function encode(host) {
    const m = 4, N = 15, LINE = [0, 4, 12, 13], SEED = [0, 4, 6, 7, 8];
    const RING = []; for (let x = 1, i = 0; i < N; i++) { RING.push(x); x <<= 1; if (x & 16) x ^= 0b10011; }
    const evenLines = (w) => { let f = 0; for (let l = 0; l < N; l++) f += LINE.reduce((a, d) => a ^ w[(l + d) % N], 0); return f === 0; };
    let data = (host.dataset.message || "1011001").split("").map(Number);

    const pic = drawCube(host, m, { drop0: true, label: "Encoding on the tesseract; corners labelled by ring position" });
    RING.forEach((c, p) => {
      pic.nodes[c].g.classList.add(p >= 8 ? "data" : "parity");
      pic.nodes[c].g.querySelector(".name").textContent = p;
    });
    const rows = html("div", { class: "cw-rows" }, host);
    const idxRow = html("div", { class: "cw-row" }, rows);
    html("span", { class: "cw-label" }, idxRow, "position");
    const idx = html("div", { class: "cw-bits cw-idx" }, idxRow);
    for (let p = 0; p < N; p++) html("span", { class: "bit" }, idx, String(p));
    const bitRow = html("div", { class: "cw-row" }, rows);
    const bitLabel = html("span", { class: "cw-label" }, bitRow, "");
    const cells = html("div", { class: "cw-bits" }, bitRow);
    const bits = [];
    for (let p = 0; p < N; p++) {
      const b = html("button", { type: "button", class: "bit " + (p >= 8 ? "enc-data" : "enc-parity") }, cells);
      if (p >= 8) b.addEventListener("click", () => { if (k === 0) { data[p - 8] ^= 1; build(); render(); } });
      else b.disabled = true;
      bits.push(b);
    }
    // buttons above the text that changes, so they stay put
    const btns = html("div", { class: "cw-buttons" }, host);
    const readout = html("p", { class: "cw-readout", "aria-live": "polite" }, host);
    const list = html("ol", { class: "cw-steps" }, host);
    const backBtn = html("button", { type: "button" }, btns, "Back");
    const nextBtn = html("button", { type: "button" }, btns, "Next step");
    const resetBtn = html("button", { type: "button" }, btns, "Reset");
    backBtn.addEventListener("click", () => { k--; render(); });
    nextBtn.addEventListener("click", () => { k++; render(); });
    resetBtn.addEventListener("click", () => { k = 0; render(); });

    // steps[j] = { word, copy, top, text }; steps[0] is the start, the last is the word sent
    let steps = [], k = 0;
    function build() {
      let w = new Array(8).fill(0).concat(data);
      steps = [{ word: w.slice(), copy: [], top: -1, text: "" }];
      for (let top = N - 1; top >= 8; top--) {
        if (!w[top]) { steps.push({ word: w.slice(), copy: [], top, text: `Position ${top} holds 0: nothing to clear.` }); continue; }
        const copy = SEED.map((s) => s + top - 8);
        copy.forEach((p) => (w[p] ^= 1));
        const on = copy.filter((p) => w[p] && p !== top), off = copy.filter((p) => !w[p] && p !== top);
        steps.push({ word: w.slice(), copy, top, text:
          `Position ${top} holds 1: XOR in the seed rotated up ${top - 8}, on ${copy.join(", ")}. ${top} clears` +
          (off.length ? `, and so ${off.length > 1 ? "do" : "does"} ${off.join(", ")}` : "") +
          (on.length ? `; ${on.join(", ")} ${on.length > 1 ? "turn" : "turns"} on` : "") + "." });
      }
      const sent = w.slice(0, 8).concat(data);
      steps.push({ word: sent, copy: [], top: -1, final: true, text:
        `Data positions are all 0; ${w.slice(0, 8).join("")} is left on 0–7. Send it with the data: every line is ${evenLines(sent) ? "even" : "NOT even"}.` });
    }

    function render() {
      const s = steps[k];
      RING.forEach((c, p) => {
        const node = pic.nodes[c];
        node.value.textContent = s.word[p];
        node.g.classList.toggle("diff", s.copy.includes(p) && p !== s.top);
        node.g.classList.toggle("fixed", p === s.top && s.copy.length > 0);
        node.g.classList.toggle("followed", p === s.top && !s.copy.length);
        node.g.classList.toggle("dim", !s.final && k > 0 && p >= 8 && p > s.top);
      });
      bits.forEach((b, p) => {
        b.textContent = s.word[p];
        b.classList.toggle("seed", s.copy.includes(p));
        b.classList.toggle("reading", p === s.top);
        b.classList.toggle("off", !s.final && k > 0 && p >= 8 && p > s.top);
        if (p >= 8) b.disabled = k !== 0;
      });
      bitLabel.textContent = k === 0 ? "data, parity 0" : s.final ? "word sent" : "after this step";
      list.replaceChildren();
      steps.slice(1, k + 1).forEach((st, i) => html("li", { class: i === k - 1 ? "cur" : "" }, list, st.text));
      backBtn.disabled = k === 0;
      nextBtn.disabled = k >= steps.length - 1;
      readout.textContent = k === 0
        ? `Data ${data.join("")} sits on positions 8–14 (blue); click a data bit to change it. Parity positions 0–7 (yellow) start at 0. The seed has 1s on 0, 4, 6, 7, 8.`
        : s.final ? "This is a codeword: the parity left over plus the data."
          : `Step ${k} of ${steps.length - 1}. Orange: the rotated seed. Green: the position it clears.`;
    }
    build();
    render();
  }

  const WIDGETS = { "face-flip": faceFlip, vote, channel, layers, footprint, reads, copyreads, pollall, sweep, fwht, subcube, fold, encode };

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
