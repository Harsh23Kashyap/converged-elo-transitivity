(function(){const r=document.createElement("link").relList;if(r&&r.supports&&r.supports("modulepreload"))return;for(const a of document.querySelectorAll('link[rel="modulepreload"]'))n(a);new MutationObserver(a=>{for(const o of a)if(o.type==="childList")for(const i of o.addedNodes)i.tagName==="LINK"&&i.rel==="modulepreload"&&n(i)}).observe(document,{childList:!0,subtree:!0});function s(a){const o={};return a.integrity&&(o.integrity=a.integrity),a.referrerPolicy&&(o.referrerPolicy=a.referrerPolicy),a.crossOrigin==="use-credentials"?o.credentials="include":a.crossOrigin==="anonymous"?o.credentials="omit":o.credentials="same-origin",o}function n(a){if(a.ep)return;a.ep=!0;const o=s(a);fetch(a.href,o)}})();async function z(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const r=await e.json();if(r.schema!==1||!Array.isArray(r.claims))throw new Error("unexpected data shape");return r}function W(e,r,s,n){const a={schema:1,package_version:s.package_version,data_sha256:s.data_sha256,claim_ids:n,exported_at:new Date().toISOString(),...r},o=new Blob([JSON.stringify(a,null,1)],{type:"application/json"}),i=document.createElement("a");i.href=URL.createObjectURL(o),i.download=e,i.click(),URL.revokeObjectURL(i.href)}const q=window.matchMedia("(prefers-reduced-motion: reduce)");class V{constructor(r,s,n,a){this.steps=r,this.intervalMs=s,this.onStep=n,this.onState=a,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(q.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(r){this.step=Math.max(0,Math.min(r,this.steps-1)),this.onStep(this.step)}stop(r){window.clearInterval(this.timer),this.timer=void 0,this.onState(r)}}function G(e,r){try{const s=localStorage.getItem(e);if(!s)return r;const n=JSON.parse(s);return typeof n=="object"&&n!==null?{...r,...n}:r}catch{return r}}function X(e,r){try{localStorage.setItem(e,JSON.stringify(r))}catch{}}const y=document.querySelector("#status"),j=document.querySelector("#error"),c=document.querySelector("#app"),R="study-105-prefs",T=[{key:"bradley_terry",name:"Bradley-Terry",note:"control"},{key:"converged_elo",name:"Converged Elo",note:"our extension"},{key:"paper_elo",name:"Paper Elo setting",note:"K and order averaging from the authors' code"}],w=e=>e.replace(/[&<>"]/g,r=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[r]),h=e=>(100*e).toFixed(2)+"%",$=e=>(e>=0?"+":"")+(100*e).toFixed(2),v=e=>e.toLocaleString("en-US");function d(e,r){const s=e.claims.find(n=>n.id===r);if(!s)throw new Error(`claim ${r} missing`);return`<p class="claim" data-claim="${r}">${w(s.text)} <span class="cid">${r}</span></p>`}function B(e,r,s,n){const a=i=>100*(i-r)/(s-r),o=a(e.bradley_terry);return`<div class="rows" role="img" aria-label="${w(n)}">${T.map(i=>`
    <div class="row">
      <span class="row-name">${i.name}</span>
      <span class="rail" aria-hidden="true"><span class="ref" style="left:${o}%"></span><span class="peg${i.key==="bradley_terry"?" peg-ref":""}" style="left:${a(e[i.key])}%"></span></span>
      <span class="fig">${h(e[i.key])}</span>
    </div>`).join("")}
  </div>`}function Y(e){const r=e.full_data,s=e.replicates,n=s.flatMap(t=>[t.bradley_terry,t.converged_elo,t.paper_elo]).concat(Object.values(r.share)),a=Math.floor(100*Math.min(...n))/100,o=Math.ceil(100*Math.max(...n))/100,i=G(R,{replicate:0,compare:"full"});let f=s.some(t=>t.replicate===i.replicate)?i.replicate:0,m=i.compare==="full"||s.some(t=>String(t.replicate)===i.compare)?i.compare:"full";const g=s[0];c.innerHTML=`
  <section class="opening stack-grid" aria-labelledby="q">
    <div class="opening-text">
      <p class="eyebrow">Table 1 of Ranking Unraveled, Chatbot Arena battles</p>
      <h1 id="q">Does Elo catch up with Bradley-Terry once match order stops mattering?</h1>
      <p class="lede">The paper counts how many transitive triples of models a ranking keeps in order. On Chatbot Arena, Table 1 reports that Bradley-Terry keeps ${h(e.table1_arena_reported.bradley_terry)} and Elo ${h(e.table1_arena_reported.elo)}, and the authors tie the gap to Elo's dependence on the order of the games.</p>
      <p>We ran Elo with a shrinking step over many shuffled passes, so that order no longer matters, on the same ${v(r.triples)} triples.</p>
      ${d(e,"C2")}
      ${d(e,"C4")}
      <p><a class="action" href="#bench">Open the resample bench</a></p>
    </div>
    <figure class="saved card">
      <figcaption><span class="fig-title">Saved example: resample ${g.replicate} of the Arena battles</span><span class="muted">${v(g.triples)} transitive triples in this resample, share each ranker keeps</span></figcaption>
      ${B(g,a,o,`Resample ${g.replicate}: Bradley-Terry ${h(g.bradley_terry)}, converged Elo ${h(g.converged_elo)}, paper Elo setting ${h(g.paper_elo)}`)}
      <p class="muted small">The vertical line is the Bradley-Terry share.</p>
    </figure>
  </section>

  <section class="halves stack-grid" aria-label="The paper and our study">
    <article class="half">
      <h2>The paper: Table 1, Chatbot Arena and SLAM</h2>
      <p>Ranking Unraveled compares ways to rank language models from head-to-head battles, where a person or judge picks the better of two answers. One test in Table 1 is transitivity: take three models where A beats B, B beats C and A beats C, each by a majority of decisive games. A ranking keeps the triple if it puts A above B above C. The score is the share of such triples kept.</p>
      <h3>Our rebuild of Table 1 on SLAM</h3>
      ${d(e,"C8")}
      <h3>Our rebuild of Table 1 on Chatbot Arena, Bradley-Terry</h3>
      <p>Our Bradley-Terry fit on the full Arena file kept ${v(r.preserved.bradley_terry)} of ${v(r.triples)} triples, ${h(r.share.bradley_terry)}, the same share as Table 1. The paper's Elo column on Arena is covered in our half, because our rebuild of it gives a different number.</p>
    </article>
    <article class="half">
      <h2>Our study: Elo run to convergence on the full Arena file</h2>
      ${d(e,"C1")}
      ${d(e,"C2")}
      ${d(e,"C3")}
      ${d(e,"C5")}
      ${d(e,"C6")}
      <h3>Our study: the paper's Elo setting on Arena</h3>
      ${d(e,"C7")}
      <p>We read this as a difference in setup, not an error in the paper: the paper does not pin down its exact Arena Elo procedure (order handling, averaging or K), and the same rule matched the SLAM column.</p>
      ${d(e,"C9")}
      <h3>Our study: clean rerun of the Arena run</h3>
      ${d(e,"C10")}
    </article>
  </section>

  <section id="bench" class="bench" aria-labelledby="bench-h" tabindex="-1">
    <h2 id="bench-h">Resample bench: ${s.length} bootstrap resamples of the Arena battles</h2>
    <p class="measure">Each resample draws the ${v(e.battles)} battles with replacement, recounts the transitive triples and refits all three rankers. Pick one, read its evidence, compare it and export the record. Values come from <code class="wrap">${w(e.source.result)}</code>; the validator recomputed every resample's triple count and Bradley-Terry share, and the Elo shares rest on the exact clean rerun.</p>
    <div class="bench-grid">
      <div class="picker">
        <h3 id="pick-h">Resamples</h3>
        <div class="scroll-region list-region" role="region" aria-labelledby="pick-h" tabindex="0">
          <ul class="rep-list">${s.map(t=>`<li><button type="button" class="rep" data-rep="${t.replicate}" aria-pressed="false">Resample ${t.replicate} <span class="fig">${$(t.converged_elo-t.bradley_terry)}</span></button></li>`).join("")}</ul>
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
          ${s.map(t=>`<option value="${t.replicate}">Resample ${t.replicate}</option>`).join("")}
        </select>
        <div id="compare-out" class="compare-out"></div>
        <button type="button" id="export" class="action">Export this record</button>
        <p class="muted small">The file carries the data hash and claim ids. Check it with <code>python3 website/tools/check_export.py &lt;file&gt;</code>.</p>
      </div>
    </div>
  </section>

  <section class="chart-section" aria-labelledby="chart-h">
    <h2 id="chart-h">Converged Elo minus Bradley-Terry across ${s.length} Arena resamples</h2>
    <p class="measure">Each dot is one resample's difference D in percentage points. The dashed lines are the ${(100*e.primary.margin).toFixed(0)} point equivalence margin either side of zero; the bar is the bootstrap 95% interval, ${$(e.primary.ci95[0])} to ${$(e.primary.ci95[1])}. The filled dot is the resample open in the bench.</p>
    <div class="scroll-region" role="region" aria-label="Difference chart" tabindex="0"><svg id="strip" viewBox="0 0 720 150" role="img" aria-labelledby="strip-title"><title id="strip-title">Dot strip of D for ${s.length} resamples, all inside the margin</title></svg></div>
  </section>

  <section class="details" aria-label="Methods, limits and sources">
    <details><summary>Methods</summary>
      <p>Triples: every ordered set of three models where each "beats" is a strict majority of decisive games; ties are dropped and unplayed pairs are not wins. A ranker keeps a triple when its scores are strictly in that order.</p>
      <p>Bradley-Terry: maximum likelihood by the MM update, ties as half a win each way. Converged Elo: ${e.settings.epochs} shuffled passes with K = ${e.settings.k0} / (1 + pass), the last ${e.settings.average_last} passes averaged. Paper Elo setting: K = ${e.settings.paper_elo_k}, final ratings averaged over ${e.settings.paper_elo_orders} shuffled orders. Uncertainty: ${s.length} bootstrap resamples of battles.</p>
      <p>The hypothesis, margin, precision floor and analysis were sealed before the Arena file was scored.</p>
    </details>
    <details><summary>Limits</summary>
      ${d(e,"C4")}
      <p>One dataset carries the primary endpoint and one converged Elo schedule was tried. The Elo ratings are stochastic and were not stored, so the validator did not recount their triples; the counts rest on the discordant-count identity and the exact rerun. Our Bradley-Terry is the MM fit, not the authors' logistic regression. The battle bootstrap does not cover the choice of models in the file. Glicko and Markov were not rebuilt.</p>
      ${d(e,"C11")}
    </details>
    <details><summary>Evidence</summary>
      <p>Validator: ${e.source.validation_checks_passed} of ${e.source.validation_checks} checks pass, from the raw Arena file, with no producer code imported. Clean rerun matched: ${e.source.rerun_matched?"yes":"no"}.</p>
      <p>Result file sha256: <code class="wrap">${w(e.source.result_sha256)}</code></p>
      <p>Data file sha256: <code class="wrap">${w(e.data_sha256)}</code></p>
    </details>
    <details><summary>Sources and licenses</summary>
      <p>Paper: Roland Daynauth, Christopher Clarke, Krisztian Flautner, Lingjia Tang and Jason Mars, Ranking Unraveled: Recipes for LLM Rankings in Head-to-Head AI Combat, <a href="https://arxiv.org/abs/2411.14483v2">arXiv 2411.14483v2</a>.</p>
      <p>Battle data: the Chatbot Arena and SLAM files shipped in the authors' repository, <a href="https://github.com/daynauth/elo_paper">github.com/daynauth/elo_paper</a>. That repository has no license, so none of its code is copied here; the rankers and the triple count are our own code. The data terms of the upstream releases have not been checked, so this site shows only aggregate counts and shares.</p>
      <p>Design review used the Unslop signs list by Damir Sokolovsky, CC BY 4.0.</p>
    </details>
  </section>`;const D=c.querySelector("#sheet-title"),N=c.querySelector("#sheet-rows"),U=c.querySelector("#sheet-facts"),S=c.querySelector("#compare"),I=c.querySelector("#compare-out"),F=c.querySelector("#playstate"),A=c.querySelector("#play"),C=c.querySelector("#strip"),_=t=>s.find(l=>l.replicate===t),L=()=>m==="full"?{...r.share,label:"the full Arena file",triples:r.triples}:{..._(Number(m)),label:`resample ${m}`},H=720,E=60,M=700,O=-e.primary.margin*1.25,K=e.primary.margin*1.25,p=t=>E+(t-O)/(K-O)*(M-E),J=[-2,-1,0,1,2];C.insertAdjacentHTML("beforeend",`
    <line class="axis" x1="${E}" x2="${M}" y1="110" y2="110"/>
    ${J.map(t=>`<line class="tick" x1="${p(t/100)}" x2="${p(t/100)}" y1="110" y2="116"/><text class="tick-label" x="${p(t/100)}" y="134" text-anchor="middle">${t>0?"+":""}${t}</text>`).join("")}
    <line class="margin" x1="${p(-e.primary.margin)}" x2="${p(-e.primary.margin)}" y1="16" y2="110"/>
    <line class="margin" x1="${p(e.primary.margin)}" x2="${p(e.primary.margin)}" y1="16" y2="110"/>
    <rect class="ci" x="${p(e.primary.ci95[0])}" y="92" width="${p(e.primary.ci95[1])-p(e.primary.ci95[0])}" height="6"/>
    <line class="zero" x1="${p(0)}" x2="${p(0)}" y1="16" y2="110"/>
    <text class="tick-label" x="${H-20}" y="148" text-anchor="end">D, percentage points</text>
    ${s.map((t,l)=>`<circle class="dot" data-dot="${t.replicate}" cx="${p(t.converged_elo-t.bradley_terry)}" cy="${24+l%6*11}" r="4.5"/>`).join("")}`);function k(t){f=t;const l=_(t),b=L();D.textContent=`Resample ${t}`,N.innerHTML=B(l,a,o,`Resample ${t}: Bradley-Terry ${h(l.bradley_terry)}, converged Elo ${h(l.converged_elo)}, paper Elo setting ${h(l.paper_elo)}`),U.innerHTML=`
      <dt>Transitive triples</dt><dd class="fig">${v(l.triples)}</dd>
      <dt>D, converged Elo minus Bradley-Terry</dt><dd class="fig">${$(l.converged_elo-l.bradley_terry)} points</dd>
      <dt>Bradley-Terry minus paper Elo setting</dt><dd class="fig">${$(l.bradley_terry-l.paper_elo)} points</dd>
      <dt>Fit failed</dt><dd>${l.failed?"yes":"no"}</dd>`,I.innerHTML=`<p class="small">Against ${w(b.label)} (${v(b.triples)} triples), share change in points:</p>
      <dl class="pair-list">${T.map(u=>`<dt>${u.name}</dt><dd class="fig">${$(l[u.key]-b[u.key])}</dd>`).join("")}</dl>`,c.querySelectorAll(".rep").forEach(u=>u.setAttribute("aria-pressed",String(Number(u.dataset.rep)===t))),C.querySelectorAll("circle").forEach(u=>u.classList.toggle("on",Number(u.getAttribute("data-dot"))===t)),X(R,{replicate:f,compare:m})}c.querySelectorAll(".rep").forEach(t=>t.addEventListener("click",()=>k(Number(t.dataset.rep)))),S.value=m,S.addEventListener("change",()=>{m=S.value,k(f)});const x=new V(s.length,400,t=>k(s[t].replicate),t=>{F.textContent=t});A.hidden=q.matches,A.addEventListener("click",()=>{x.jump(s.findIndex(t=>t.replicate===f)),x.play()}),c.querySelector("#pause").addEventListener("click",()=>x.pause()),c.querySelector("#reset").addEventListener("click",()=>x.reset()),c.querySelector("#export").addEventListener("click",()=>{const t=_(f),l=L();W(`arena-resample-${f}.json`,{kind:"arena resample record",source:e.source.result,replicate:t,compare_with:m==="full"?{full_data:!0,share:r.share,triples:r.triples}:{replicate:_(Number(m))},d_converged_minus_bt:t.converged_elo-t.bradley_terry,change_vs_compare:Object.fromEntries(T.map(b=>[b.key,t[b.key]-l[b.key]]))},e,["C3","C9"])}),k(f)}async function P(){y.hidden=!1,y.setAttribute("aria-busy","true"),y.textContent="Loading saved results",j.hidden=!0;try{const e=await z();if(!Array.isArray(e.replicates)||!e.full_data||!e.primary)throw new Error("unexpected data shape");Y(e),c.hidden=!1,c.setAttribute("data-ready",""),y.setAttribute("aria-busy","false"),y.textContent="Saved results loaded",y.hidden=!0}catch{c.hidden=!0,y.setAttribute("aria-busy","false"),y.textContent="",j.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{P()});P();
