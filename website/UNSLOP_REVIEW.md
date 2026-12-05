# Unslop review

Checked against the Unslop signs list (Damir Sokolovsky, CC BY 4.0, commit 620163e) on 2026-12-02. Screenshots opened: 3 of 3 allowed (desktop home, phone at 250% text, tablet at 200% text; the last two viewed as crops of the full-page captures).

## Direction

- Product: a study page that shows what Table 1 of Ranking Unraveled reported and what converged Elo did on the same Arena triples, with a bench to inspect one bootstrap resample.
- Character: exact, ruled, a little old-fashioned.
- World: a chess club scoresheet; walnut accent from a board's dark squares.

## Signs found and what changed

- Surfaces and color: no gradients, glows or washes found. One accent (walnut) used for the primary action, the selected resample and the filled dot. The compare box had a tinted fill inside a raised card; it now sits between two hairlines so the card has one surface.
- Type: headings use Copperplate, whose lowercase letters are small capitals by design. Tracking set to 0 and weight 400, so they do not read as tracked uppercase labels. Figures are Menlo with tabular numbers in one format (two decimals for shares and points).
- Copy: the saved example caption printed the scale ends, numbers that are not in claims.json; removed. "2.00 point margin" changed to "2 point margin". "Against Full Arena file" changed to "Against the full Arena file". The result file path broke mid-word under auto hyphenation; it is now set in code with wrapping.
- Icons: none used.
- Spacing: one card padding (1rem) and one gap scale; section rhythm 3rem with hairline rules between sections.
- Components: one chart (dot strip), one series, muted grid, mono tick labels, accent only on the selected dot and the interval bar.
- Motion: one user-started step-through, finite at 50 steps, hidden under reduced motion, paused on hidden tabs. No hover scale or load animation.

## Enlarged text

- Phone at 250%: headings in Copperplate were too wide for 310 px and broke a question mark onto its own line. Heading size is now capped by the container width, so the h1 reads in six short lines. Side effect: at 250% on a phone the h1 is smaller than the body text; accepted, because the alternative breaks words.
- Tablet at 200%: reads cleanly, no squeezed columns.

## Left as is

- The converged Elo claim (C2) appears twice: on the first screen as the finding and in our half under its own Arena heading.
- Lighthouse SEO is 60 because the page carries noindex on purpose.
