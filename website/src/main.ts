import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

type Ranker = "bradley_terry" | "converged_elo" | "paper_elo";
interface Replicate { replicate: number; triples: number; failed: boolean; bradley_terry: number; converged_elo: number; paper_elo: number }
interface Site extends StudyData {
  source: { result: string; result_sha256: string; validation_checks_passed: number; validation_checks: number; rerun_matched: boolean };
  full_data: { triples: number; preserved: Record<Ranker, number>; share: Record<Ranker, number> };
  primary: { point: number; ci95: [number, number]; margin: number; verdict: string };
  replicates: Replicate[];
  battles: number;
  settings: { epochs: number; k0: number; average_last: number; paper_elo_k: number; paper_elo_orders: number };
  table1_arena_reported: { bradley_terry: number; elo: number };
}

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const PREFS = "study-105-prefs";
const RANKERS: { key: Ranker; name: string; note: string }[] = [
  { key: "bradley_terry", name: "Bradley-Terry", note: "control" },
  { key: "converged_elo", name: "Converged Elo", note: "our extension" },
  { key: "paper_elo", name: "Paper Elo setting", note: "K and order averaging from the authors' code" },
];

const esc = (s: string) => s.replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]!);
const pct = (x: number) => (100 * x).toFixed(2) + "%";
const pts = (x: number) => (x >= 0 ? "+" : "") + (100 * x).toFixed(2);
const int = (n: number) => n.toLocaleString("en-US");

function claim(data: Site, id: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return `<p class="claim" data-claim="${id}">${esc(c.text)} <span class="cid">${id}</span></p>`;
}

function rows(r: Pick<Replicate, Ranker>, lo: number, hi: number, label: string): string {
  const x = (v: number) => (100 * (v - lo)) / (hi - lo);
  const ref = x(r.bradley_terry);
  return `<div class="rows" role="img" aria-label="${esc(label)}">${RANKERS.map((k) => `
    <div class="row">
      <span class="row-name">${k.name}</span>
      <span class="rail" aria-hidden="true"><span class="ref" style="left:${ref}%"></span><span class="peg${k.key === "bradley_terry" ? " peg-ref" : ""}" style="left:${x(r[k.key])}%"></span></span>
      <span class="fig">${pct(r[k.key])}</span>
    </div>`).join("")}
  </div>`;
}

function render(data: Site): void {
  const fd = data.full_data;
  const reps = data.replicates;
  const all = reps.flatMap((r) => [r.bradley_terry, r.converged_elo, r.paper_elo]).concat(Object.values(fd.share));
  const lo = Math.floor(100 * Math.min(...all)) / 100;
  const hi = Math.ceil(100 * Math.max(...all)) / 100;
  const prefs = readPrefs(PREFS, { replicate: 0, compare: "full" as string });
  let current = reps.some((r) => r.replicate === prefs.replicate) ? prefs.replicate : 0;
  let compare = prefs.compare === "full" || reps.some((r) => String(r.replicate) === prefs.compare) ? prefs.compare : "full";
  const saved = reps[0];

  app.innerHTML = `
  <section class="opening stack-grid" aria-labelledby="q">
    <div class="opening-text">
      <p class="eyebrow">Table 1 of Ranking Unraveled, Chatbot Arena battles</p>
      <h1 id="q">How closely does multi-pass Elo match Bradley–Terry?</h1>
      <p class="lede">The paper counts how many transitive triples of models a ranking keeps in order. On Chatbot Arena, Table 1 reports that Bradley-Terry keeps ${pct(data.table1_arena_reported.bradley_terry)} and Elo ${pct(data.table1_arena_reported.elo)}, and the authors tie the gap to Elo's dependence on the order of the games.</p>
      <p>We ran Elo with a shrinking step size over repeated shuffled passes and evaluated it on the same ${int(fd.triples)} triples.</p>
      ${claim(data, "C2")}
      ${claim(data, "C4")}
      <p><a class="action" href="#bench">Open the resample bench</a></p>
    </div>
    <figure class="saved card">
      <figcaption><span class="fig-title">Saved example: resample ${saved.replicate} of the Arena battles</span><span class="muted">${int(saved.triples)} transitive triples in this resample, share each ranker keeps</span></figcaption>
      ${rows(saved, lo, hi, `Resample ${saved.replicate}: Bradley-Terry ${pct(saved.bradley_terry)}, converged Elo ${pct(saved.converged_elo)}, paper Elo setting ${pct(saved.paper_elo)}`)}
      <p class="muted small">The vertical line is the Bradley-Terry share.</p>
    </figure>
  </section>

  <section class="halves stack-grid" aria-label="The paper and our study">
    <article class="half">
      <h2>The paper: Table 1, Chatbot Arena and SLAM</h2>
      <p>Ranking Unraveled compares ways to rank language models from head-to-head battles, where a person or judge picks the better of two answers. One test in Table 1 is transitivity: take three models where A beats B, B beats C and A beats C, each by a majority of decisive games. A ranking keeps the triple if it puts A above B above C. The score is the share of such triples kept.</p>
      <h3>Our rebuild of Table 1 on SLAM</h3>
      ${claim(data, "C8")}
      <h3>Our rebuild of Table 1 on Chatbot Arena, Bradley-Terry</h3>
      <p>Our Bradley-Terry fit on the full Arena file kept ${int(fd.preserved.bradley_terry)} of ${int(fd.triples)} triples, ${pct(fd.share.bradley_terry)}, the same share as Table 1. The paper's Elo column on Arena is covered in our half, because our rebuild of it gives a different number.</p>
    </article>
    <article class="half">
      <h2>Our study: Elo run to convergence on the full Arena file</h2>
      ${claim(data, "C1")}
      ${claim(data, "C2")}
      ${claim(data, "C3")}
      ${claim(data, "C5")}
      ${claim(data, "C6")}
      <h3>Our study: the paper's Elo setting on Arena</h3>
      ${claim(data, "C7")}
      <p>We read this as a difference in setup, not an error in the paper: the paper does not pin down its exact Arena Elo procedure (order handling, averaging or K), and the same rule matched the SLAM column.</p>
      ${claim(data, "C9")}
      <h3>Our study: clean rerun of the Arena run</h3>
      ${claim(data, "C10")}
    </article>
  </section>

  <section id="bench" class="bench" aria-labelledby="bench-h" tabindex="-1">
    <h2 id="bench-h">Resample bench: ${reps.length} bootstrap resamples of the Arena battles</h2>
    <p class="measure">Each resample draws the ${int(data.battles)} battles with replacement, recounts the transitive triples and refits all three rankers. Pick one, read its evidence, compare it and export the record. Values come from <code class="wrap">${esc(data.source.result)}</code>; the validator recomputed every resample's triple count and Bradley-Terry share, and the Elo shares rest on the exact clean rerun.</p>
    <div class="bench-grid">
      <div class="picker">
        <h3 id="pick-h">Resamples</h3>
        <div class="scroll-region list-region" role="region" aria-labelledby="pick-h" tabindex="0">
          <ul class="rep-list">${reps.map((r) => `<li><button type="button" class="rep" data-rep="${r.replicate}" aria-pressed="false">Resample ${r.replicate} <span class="fig">${pts(r.converged_elo - r.bradley_terry)}</span></button></li>`).join("")}</ul>
        </div>
        <div class="play">
          <button type="button" id="play">Step through all</button>
          <button type="button" id="pause">Pause</button>
          <button type="button" id="reset">Back to the first</button>
          <p class="muted small">Playback <span id="playstate">paused</span></p>
        </div>
      </div>
      <div class="sheet card" aria-live="polite">
        <h3 id="sheet-title"></h3>
        <div id="sheet-rows"></div>
        <dl class="pair-list" id="sheet-facts"></dl>
        <label class="compare-label" for="compare">Compare with</label>
        <select id="compare">
          <option value="full">Full Arena file, no resampling</option>
          ${reps.map((r) => `<option value="${r.replicate}">Resample ${r.replicate}</option>`).join("")}
        </select>
        <div id="compare-out" class="compare-out"></div>
        <button type="button" id="export" class="action">Export this record</button>
        <p class="muted small">The file carries the data hash and claim ids. Check it with <code>python3 website/tools/check_export.py &lt;file&gt;</code>.</p>
      </div>
    </div>
  </section>

  <section class="chart-section" aria-labelledby="chart-h">
    <h2 id="chart-h">Converged Elo minus Bradley-Terry across ${reps.length} Arena resamples</h2>
    <p class="measure">Each dot is one resample's difference D in percentage points. The dashed lines are the ${(100 * data.primary.margin).toFixed(0)} point equivalence margin either side of zero; the bar is the bootstrap 95% interval, ${pts(data.primary.ci95[0])} to ${pts(data.primary.ci95[1])}. The filled dot is the resample open in the bench.</p>
    <div class="scroll-region" role="region" aria-label="Difference chart" tabindex="0"><svg id="strip" viewBox="0 0 720 170" role="img" aria-labelledby="strip-title"><title id="strip-title">Dot strip of D for ${reps.length} resamples, all inside the margin</title></svg></div>
    <p class="phone-resample" id="phone-resample"></p>
  </section>

  <section class="details" aria-label="Methods, limits and sources">
    <details><summary>Methods</summary>
      <p>Triples: every ordered set of three models where each "beats" is a strict majority of decisive games; ties are dropped and unplayed pairs are not wins. A ranker keeps a triple when its scores are strictly in that order.</p>
      <p>Bradley-Terry: maximum likelihood by the MM update, ties as half a win each way. Converged Elo: ${data.settings.epochs} shuffled passes with K = ${data.settings.k0} / (1 + pass), the last ${data.settings.average_last} passes averaged. Paper Elo setting: K = ${data.settings.paper_elo_k}, final ratings averaged over ${data.settings.paper_elo_orders} shuffled orders. Uncertainty: ${reps.length} bootstrap resamples of battles.</p>
      <p>The hypothesis, margin, precision floor and analysis were sealed before the Arena file was scored.</p>
    </details>
    <details><summary>Limits</summary>
      ${claim(data, "C4")}
      <p>One dataset carries the primary endpoint and one converged Elo schedule was tried. The Elo ratings are stochastic and were not stored, so the validator did not recount their triples; the counts rest on the discordant-count identity and the exact rerun. Our Bradley-Terry is the MM fit, not the authors' logistic regression. The battle bootstrap does not cover the choice of models in the file. Glicko and Markov were not rebuilt.</p>
      ${claim(data, "C11")}
    </details>
    <details><summary>Evidence</summary>
      <p>Validator: ${data.source.validation_checks_passed} of ${data.source.validation_checks} checks pass, from the raw Arena file, with no producer code imported. Clean rerun matched: ${data.source.rerun_matched ? "yes" : "no"}.</p>
      <p>Result file sha256: <code class="wrap">${esc(data.source.result_sha256)}</code></p>
      <p>Data file sha256: <code class="wrap">${esc(data.data_sha256)}</code></p>
    </details>
    <details><summary>Sources and licenses</summary>
      <p>Paper: Roland Daynauth, Christopher Clarke, Krisztian Flautner, Lingjia Tang and Jason Mars, Ranking Unraveled: Recipes for LLM Rankings in Head-to-Head AI Combat, <a href="https://arxiv.org/abs/2411.14483v2">arXiv 2411.14483v2</a>.</p>
      <p>Battle data: the Chatbot Arena and SLAM files shipped in the authors' repository, <a href="https://github.com/daynauth/elo_paper">github.com/daynauth/elo_paper</a>. That repository has no license, so none of its code is copied here; the rankers and the triple count are our own code. The data terms of the upstream releases have not been checked, so this site shows only aggregate counts and shares.</p>
      <p>Design review used the Unslop signs list by Damir Sokolovsky, CC BY 4.0.</p>
    </details>
  </section>`;

  const sheetTitle = app.querySelector<HTMLElement>("#sheet-title")!;
  const sheetRows = app.querySelector<HTMLElement>("#sheet-rows")!;
  const facts = app.querySelector<HTMLElement>("#sheet-facts")!;
  const compareSel = app.querySelector<HTMLSelectElement>("#compare")!;
  const compareOut = app.querySelector<HTMLElement>("#compare-out")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const svg = app.querySelector<SVGSVGElement>("#strip")!;
  const byId = (n: number) => reps.find((r) => r.replicate === n)!;
  const other = (): Pick<Replicate, Ranker> & { label: string; triples: number } =>
    compare === "full" ? { ...fd.share, label: "the full Arena file", triples: fd.triples } : { ...byId(Number(compare)), label: `resample ${compare}` };

  const W = 720, L = 60, R = 700;
  const dmin = -data.primary.margin * 1.25, dmax = data.primary.margin * 1.25;
  const sx = (d: number) => L + ((d - dmin) / (dmax - dmin)) * (R - L);
  const ticks = [-2, -1, 0, 1, 2];
  svg.insertAdjacentHTML("beforeend", `
    <line class="axis" x1="${L}" x2="${R}" y1="110" y2="110"/>
    ${ticks.map((t) => `<line class="tick" x1="${sx(t / 100)}" x2="${sx(t / 100)}" y1="110" y2="116"/><text class="tick-label" x="${sx(t / 100)}" y="134" text-anchor="middle">${t > 0 ? "+" : ""}${t}</text>`).join("")}
    <line class="margin" x1="${sx(-data.primary.margin)}" x2="${sx(-data.primary.margin)}" y1="16" y2="110"/>
    <line class="margin" x1="${sx(data.primary.margin)}" x2="${sx(data.primary.margin)}" y1="16" y2="110"/>
    <rect class="ci" x="${sx(data.primary.ci95[0])}" y="92" width="${sx(data.primary.ci95[1]) - sx(data.primary.ci95[0])}" height="6"/>
    <line class="zero" x1="${sx(0)}" x2="${sx(0)}" y1="16" y2="110"/>
    <text class="tick-label strip-axis-title" x="${W - 20}" y="158" text-anchor="end">D, percentage points</text>
    ${reps.map((r, i) => `<circle class="dot" data-dot="${r.replicate}" cx="${sx(r.converged_elo - r.bradley_terry)}" cy="${24 + (i % 6) * 11}" r="4.5"/>`).join("")}`);

  function show(n: number): void {
    current = n;
    const r = byId(n);
    const o = other();
    sheetTitle.textContent = `Resample ${n}`;
    app.querySelector("#phone-resample")!.textContent = `Selected resample ${n}: ${pts(r.converged_elo - r.bradley_terry)} percentage points`;
    sheetRows.innerHTML = rows(r, lo, hi, `Resample ${n}: Bradley-Terry ${pct(r.bradley_terry)}, converged Elo ${pct(r.converged_elo)}, paper Elo setting ${pct(r.paper_elo)}`);
    facts.innerHTML = `
      <dt>Transitive triples</dt><dd class="fig">${int(r.triples)}</dd>
      <dt>D, converged Elo minus Bradley-Terry</dt><dd class="fig">${pts(r.converged_elo - r.bradley_terry)} points</dd>
      <dt>Bradley-Terry minus paper Elo setting</dt><dd class="fig">${pts(r.bradley_terry - r.paper_elo)} points</dd>
      <dt>Fit failed</dt><dd>${r.failed ? "yes" : "no"}</dd>`;
    compareOut.innerHTML = `<p class="small">Against ${esc(o.label)} (${int(o.triples)} triples), share change in points:</p>
      <dl class="pair-list">${RANKERS.map((k) => `<dt>${k.name}</dt><dd class="fig">${pts(r[k.key] - o[k.key])}</dd>`).join("")}</dl>`;
    app.querySelectorAll<HTMLButtonElement>(".rep").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.rep) === n)));
    svg.querySelectorAll("circle").forEach((c) => c.classList.toggle("on", Number(c.getAttribute("data-dot")) === n));
    writePrefs(PREFS, { replicate: current, compare });
  }

  app.querySelectorAll<HTMLButtonElement>(".rep").forEach((b) => b.addEventListener("click", () => show(Number(b.dataset.rep))));
  compareSel.value = compare;
  compareSel.addEventListener("change", () => { compare = compareSel.value; show(current); });
  const playback = new Playback(reps.length, 400, (i) => show(reps[i].replicate), (s) => { playState.textContent = s; });
  playBtn.hidden = reducedMotion.matches;
  playBtn.addEventListener("click", () => { playback.jump(reps.findIndex((r) => r.replicate === current)); playback.play(); });
  app.querySelector("#pause")!.addEventListener("click", () => playback.pause());
  app.querySelector("#reset")!.addEventListener("click", () => playback.reset());
  app.querySelector("#export")!.addEventListener("click", () => {
    const r = byId(current);
    const o = other();
    downloadJson(`arena-resample-${current}.json`, {
      kind: "arena resample record",
      source: data.source.result,
      replicate: r,
      compare_with: compare === "full" ? { full_data: true, share: fd.share, triples: fd.triples } : { replicate: byId(Number(compare)) },
      d_converged_minus_bt: r.converged_elo - r.bradley_terry,
      change_vs_compare: Object.fromEntries(RANKERS.map((k) => [k.key, r[k.key] - o[k.key]])),
    }, data, ["C3", "C9"]);
  });
  show(current);
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Site;
    if (!Array.isArray(data.replicates) || !data.full_data || !data.primary) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    app.hidden = true;
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
