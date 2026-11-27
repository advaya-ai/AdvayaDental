// Advaya AI reel scene: one beat drawn as DOM + SVG. Deterministic: picture depends only on t.
// Each page sets window.SCENE = {...} then loads this module.

const S = window.SCENE;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = (x) => 1 - Math.pow(1 - clamp(x), 3);           // easeOutCubic
const back = (x) => { x = clamp(x); const c = 1.6; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const prog = (t, start, len) => clamp((t - start) / len);

const ICON_SVG = {
  "!": '<path d="M24 12v15" stroke-width="4.5" stroke-linecap="round"/><circle cx="24" cy="35" r="2.8" stroke="none"/>',
  "?": '<path d="M18 18a6 6 0 1 1 8.5 5.5c-1.8.8-2.5 2-2.5 4" stroke-width="4" fill="none" stroke-linecap="round"/><circle cx="24" cy="35" r="2.6" stroke="none"/>',
  "✓": '<path d="M14 25l7 7 13-15" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
  "→": '<path d="M13 24h21M26 16l8 8-8 8" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
  "≡": '<path d="M14 17h20M14 24h20M14 31h13" stroke-width="4" fill="none" stroke-linecap="round"/>',
  "♥": '<path d="M24 36s-11-6.6-11-14a6 6 0 0 1 11-3.3A6 6 0 0 1 35 22c0 7.4-11 14-11 14z" stroke-width="3.5" fill="none" stroke-linejoin="round"/>',
};

// first number in a row value, if it is worth counting: 10 or more, and not a year
function countable(value) {
  const m = /^(.*?)(\d[\d,]*(?:\.\d+)?)(.*)$/.exec(value);
  if (!m) return null;
  const n = parseFloat(m[2].replace(/,/g, ""));
  const isYear = n >= 1900 && n <= 2100 && !/^\s*%/.test(m[3]) && !m[2].includes(",");
  if (!(n >= 10) || isYear) return null;
  const dec = (m[2].split(".")[1] || "").length;
  return { pre: m[1], text: m[2], post: m[3], target: n, dec, comma: m[2].includes(",") };
}

function fmtCount(c, x) {
  const v = c.target * x;
  return v.toLocaleString("en-US", { minimumFractionDigits: c.dec, maximumFractionDigits: c.dec, useGrouping: c.comma });
}

function el(tag, cls, html) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (html !== undefined) e.innerHTML = html;
  return e;
}

function build() {
  const root = el("div", "stage");
  // brand bar
  const top = el("div", "topbar");
  top.append(el("div", "brand", '<span class="dot"></span>ADVAYA AI'), el("div", "topic", S.topic));
  root.append(top);
  const pbar = el("div", "progress"); const pfill = el("div", "fill"); pbar.append(pfill); root.append(pbar);

  // headline: one span per line so each can rise in
  const head = el("h1", "headline" + (S.kind === "hook" ? " hook" : "") + (S.kind === "rehook" ? " rehook" : ""));
  head.id = "headline";
  head.textContent = S.headline;
  root.append(head);

  let card = null; const rows = [];
  if (S.rows.length) {
    card = el("div", "card" + (S.rows.length >= 4 ? " dense" : ""));
    const bar = el("div", "cardbar", '<span class="dots"><i></i><i></i><i></i></span><span class="cardtag">' + S.tag + "</span>");
    card.append(bar);
    S.rows.forEach((r, i) => {
      const [icon, label, value, style] = r;
      const row = el("div", "row " + style);
      const ic = el("div", "icon");
      ic.innerHTML = /^\d+$/.test(icon)
        ? '<span class="num">' + icon + "</span>"
        : '<svg viewBox="0 0 48 48">' + (ICON_SVG[icon] || ICON_SVG["→"]) + "</svg>";
      // stat values count up from 0 when the row lands (idea from the /graph animation skill)
      const cm = countable(value);
      const valueHtml = cm ? cm.pre + '<span class="cnt">' + cm.text + "</span>" + cm.post : value;
      const txt = el("div", "txt", '<div class="label">' + label + '</div><div class="value">' + valueHtml + "</div>");
      row.append(ic, txt);
      card.append(row);
      let conn = null;
      if (i < S.rows.length - 1) {
        conn = el("div", "conn", '<svg viewBox="0 0 820 24" preserveAspectRatio="none"><line x1="0" y1="12" x2="800" y2="12"/><circle cx="806" cy="12" r="8"/></svg>');
        card.append(conn);
      }
      rows.push({ row, conn, count: cm ? { ...cm, span: txt.querySelector(".cnt") } : null });
    });
    root.append(card);
    const foot = el("div", "footer", "<span>" + S.footer[0] + "</span><span>" + S.footer[1] + "</span>");
    root.append(foot);
    card._foot = foot;
  }
  document.body.append(root);

  // split headline into lines after layout (fonts loaded)
  const words = S.headline.split(" ");
  head.textContent = "";
  const spans = words.map((w) => { const s = el("span", "w", w); head.append(s, document.createTextNode(" ")); return s; });
  const lines = [];
  spans.forEach((s) => {
    const top = s.offsetTop;
    let line = lines.find((l) => Math.abs(l.top - top) < 5);
    if (!line) { line = { top, words: [] }; lines.push(line); }
    line.words.push(s.textContent);
  });
  head.textContent = "";
  const lineEls = lines.map((l) => {
    const wrap = el("span", "line");
    const inner = el("span", "inner", l.words.join(" "));
    const mark = el("span", "mark");
    wrap.append(mark, inner);
    head.append(wrap);
    return { wrap, inner, mark };
  });
  if (card) {
    const below = head.offsetTop + head.offsetHeight + 70;
    card.style.top = (S.kind === "hook" ? Math.max(860, below) : Math.max(640, Math.min(below, 760))) + "px";
    card._foot.style.top = (card.offsetTop + card.offsetHeight + 34) + "px";
  }
  return { pfill, lineEls, card, rows };
}

let parts;
const fontsReady = Promise.all([
  document.fonts.load('800 94px "MontX"'),
  document.fonts.load('700 22px "MontB"'),
  document.fonts.load('600 22px "MontS"'),
]).then(() => document.fonts.ready).then(() => { parts = build(); });

window.film = {
  duration: S.duration,
  ready: fontsReady,
  frame(t) {
    const { pfill, lineEls, card, rows } = parts;
    const tg = t;
    // the hook is the cover frame: fully drawn from t = 0
    if (S.kind === "hook") t = t + 2;
    // global progress across the whole reel
    pfill.style.width = (100 * clamp((S.offset + tg) / S.total)) + "%";

    // headline lines rise in, staggered; marker underline sweeps after
    lineEls.forEach((l, i) => {
      const p = ease(prog(t, 0.04 + i * 0.07, 0.38));
      l.inner.style.opacity = p;
      l.inner.style.translate = "0 " + (1 - p) * 38 + "px";
      const m = ease(prog(t, 0.22 + i * 0.07, 0.45));
      l.mark.style.scale = m + " 1";
    });

    if (card) {
      const c = ease(prog(t, 0.18, 0.45));
      card.style.opacity = c;
      card.style.translate = "0 " + (1 - c) * 60 + "px";
      card._foot.style.opacity = ease(prog(t, 0.45, 0.4));
      rows.forEach((r, i) => {
        const at = S.rowAt[i];
        const p = prog(t, at, 0.4);
        r.row.style.opacity = ease(p);
        r.row.style.translate = (1 - ease(p)) * -40 + "px 0";
        r.row.querySelector(".icon").style.scale = String(0.6 + 0.4 * back(prog(t, at + 0.05, 0.45)));
        if (r.count) {
          const k = prog(t, at + 0.08, 0.95);
          r.count.span.textContent = k >= 1 ? r.count.text : fmtCount(r.count, 1 - Math.pow(1 - k, 4));
        }
        if (r.conn) {
          const nextAt = S.rowAt[i + 1];
          const d = ease(prog(t, nextAt - 0.35, 0.4));
          const line = r.conn.querySelector("line");
          line.style.strokeDashoffset = String(800 * (1 - d));
          r.conn.querySelector("circle").style.opacity = d;
        }
      });
    }
    // subtle push-in for the whole stage
    document.querySelector(".stage").style.scale = String(1 + 0.012 * clamp(tg / Math.max(S.duration, 1)));
  },
};
