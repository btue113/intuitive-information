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

  // ---------- widget: face-flip (Hamming code on the m-cube) ----------
  // Corner 0 removed, parity on the corners with a single 1, data on the rest.
  // Check i owns every corner whose address has a 1 in position i.
  function faceFlip(host) {
    const m = +(host.dataset.m || 3);
    const n = 1 << m;
    const checks = [...Array(m).keys()].map((i) => 1 << (m - 1 - i)); // parity corner of check i
    const data = [];
    for (let c = n - 1; c > 0; c--) if (weight(c) >= 2) data.push(c);
    data.sort((a, b) => weight(b) - weight(a) || b - a);
    const message = (host.dataset.message || { 2: "1", 3: "1010", 4: "10010010010" }[m]).split("").map(Number);

    const syndrome = (w) => { let s = 0; for (let c = 1; c < n; c++) if (w[c]) s ^= c; return s; };
    const sent = new Array(n).fill(0);
    data.forEach((c, i) => (sent[c] = message[i] || 0));
    const s0 = syndrome(sent);
    checks.forEach((p) => (sent[p] = s0 & p ? 1 : 0));
    let word = sent.slice();

    const pic = drawCube(host, m, { drop0: true, label: `Hamming (${n - 1}, ${data.length}) on the ${m}-cube` });
    const groupName = { 2: "side", 3: "face", 4: "cube" }[m];

    // group shading: quads on the 3-cube; on the tesseract the group's edges carry the colour
    const groups = checks.map((p) => {
      const members = [];
      for (let c = 1; c < n; c++) if (c & p) members.push(c);
      let poly = null;
      if (m === 3) {
        const [a, b] = [0, 1, 2].map((i) => 1 << i).filter((x) => x !== p);
        const quad = [p, p | a, p | a | b, p | b];
        poly = svg("polygon", { points: quad.map((c) => pic.pos[c].join(",")).join(" "), class: "group", fill: "none" }, pic.gGroups);
      }
      const edges = pic.edges.filter((e) => e.a & p && e.b & p);
      return { p, members, poly, edges };
    });

    const panel = html("div", { class: "cw-panel" }, host);
    const chips = html("div", { class: "cw-chips" }, panel);
    const chipEls = groups.map((g, i) => {
      const chip = html("button", { type: "button", class: "chip" }, chips);
      chip.addEventListener("mouseenter", () => focusGroup(i));
      chip.addEventListener("mouseleave", () => focusGroup(-1));
      chip.addEventListener("focus", () => focusGroup(i));
      chip.addEventListener("blur", () => focusGroup(-1));
      return chip;
    });
    const readout = html("p", { class: "cw-readout", "aria-live": "polite" }, panel);
    const buttons = html("div", { class: "cw-buttons" }, panel);
    const fixBtn = html("button", { type: "button" }, buttons, "Correct the pointed corner");
    const resetBtn = html("button", { type: "button" }, buttons, "Reset");

    let focused = -1;
    function focusGroup(i) { focused = i; render(); }

    pic.nodes.forEach((node, c) => {
      if (node.removed) return;
      node.g.classList.add(checks.includes(c) ? "parity" : "data", "clickable");
      node.g.setAttribute("tabindex", "0");
      node.g.setAttribute("role", "button");
      const flip = () => { word[c] ^= 1; render(); };
      node.g.addEventListener("click", flip);
      node.g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); flip(); } });
    });
    fixBtn.addEventListener("click", () => { const s = syndrome(word); if (s) word[s] ^= 1; render(); });
    resetBtn.addEventListener("click", () => { word = sent.slice(); render(); });

    function render() {
      const s = syndrome(word);
      const flipped = [];
      for (let c = 1; c < n; c++) if (word[c] !== sent[c]) flipped.push(c);

      pic.nodes.forEach((node, c) => {
        if (node.removed) return;
        node.value.textContent = word[c];
        node.g.classList.toggle("flipped", word[c] !== sent[c]);
        node.g.classList.toggle("pointed", s !== 0 && c === s);
        node.g.classList.toggle("dim", focused >= 0 && !(c & groups[focused].p));
        node.g.setAttribute("aria-label", `corner ${name(c, m)}, bit ${word[c]}`);
      });
      pic.edges.forEach((e) => e.line.classList.remove("fail", "focus"));
      groups.forEach((g, i) => {
        const fail = !!(s & g.p);
        if (g.poly) {
          g.poly.classList.toggle("fail", fail);
          g.poly.classList.toggle("focus", focused === i);
        }
        g.edges.forEach((e) => {
          if (fail) e.line.classList.add("fail");
          if (focused === i) e.line.classList.add("focus");
        });
        const ones = g.members.reduce((a, c) => a + word[c], 0);
        chipEls[i].className = "chip" + (fail ? " fail" : "");
        chipEls[i].textContent = `${groupName} of ${name(g.p, m)}: ${ones} ones, ${fail ? "odd ✗" : "even ✓"}`;
      });

      const pattern = name(s, m);
      if (!flipped.length && !s) {
        readout.textContent = `Every ${groupName} is even: the word arrived intact. Click any corner to flip its bit.`;
      } else if (!s) {
        readout.textContent = `Every ${groupName} is even, yet ${flipped.length} bits are wrong (${flipped.map((c) => name(c, m)).join(", ")}). These flips turned one codeword into another, so nothing can see them.`;
      } else if (flipped.length === 1) {
        readout.textContent = `Failing ${groupName}s spell ${pattern}: corner ${pattern} flipped.`;
      } else {
        const innocent = !flipped.includes(s);
        readout.textContent = `Failing ${groupName}s spell ${pattern}, the XOR of the flipped addresses (${flipped.map((c) => name(c, m)).join(" ⊕ ")}). ` +
          (innocent ? `Corner ${pattern} never flipped: correcting it makes ${flipped.length + 1} bits wrong.` : `Correcting ${pattern} still leaves ${flipped.length - 1} wrong.`);
      }
      fixBtn.disabled = !s;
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

  const WIDGETS = { "face-flip": faceFlip, channel };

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
