# UI spec: converged Elo on Chatbot Arena

Written before any site code.

## Audience and job

A ranking or evaluation researcher who knows Elo and Bradley-Terry, reading on a laptop or a phone. In under a minute they should learn what Table 1 of Ranking Unraveled reported, what we asked, and what we measured. In a few more minutes they should be able to pick one bootstrap resample of the Arena battles, see how the three rankers scored on it, compare it with the full file or another resample, and export that record with its provenance.

## Direction from the research object

The object is a round-robin tournament: 57 models, a quarter of a million head-to-head games, and a ranking that either keeps or breaks the order of each transitive triple. Elo comes from chess. The page borrows the tournament scoresheet: cream paper, walnut ink for the one accent, a crosstable feel with ruled rows and tabular figures, a heading face with the engraved capitals of a printed tournament bulletin.

- Character: exact, ruled, a little old-fashioned.
- World: a chess club scoresheet and the walnut of a board's dark squares.
- One bright element: the three-ranker score rows (signature, below). Everything else stays quiet.

## Type pairing

- Headings: Copperplate, falling back to Palatino. Weight 400, sentence-case text in a face that is capitals by design; only h1 and h2 use it.
- Text and labels: Palatino, Book Antiqua, Georgia, serif.
- Figures, counts and resample ids: Menlo, SF Mono, monospace, with `font-variant-numeric: tabular-nums`.

## Palette with contrast

Light: page #f7f2e7, raised surface #fffaf0, text #2a211b, muted text #5c5048, hairline #d8ccba, rail #8a7a68, accent #5d4037 (walnut), accent wash #efe4d6.
Dark: page #1c1714, raised #26201b, text #f1e8dc, muted #c4b6a6, hairline #4a3f36, rail #8f7f6e, accent #d7b899 (light walnut).

Every text and line pair is declared in palette.json and checked: body text at least 4.5:1, rails and focus rings at least 3:1.

## Spacing

4px base. Steps 4, 8, 12, 16, 24, 32, 48, 64. Inside a group 8 to 12, between groups 24 to 32, between sections 48 to 64. Measure capped at 68ch for prose.

## Layout archetype

Tournament scoresheet split. First screen: question, what the paper showed, our finding with its control, beside one saved resample's three score rows and one action ("Open the resample bench"). Then the paper half beside our half, each under a heading that names its own setting (Table 1 Arena and SLAM; our Arena run). Then the bench: resample list, evidence sheet, compare picker, export. Then one chart. Then closed disclosures for methods, limits, evidence, sources and licenses. Uses `.stack-grid` and `.pair-list` from base.css so 200% and 250% text stack instead of squeezing.

## Signature visualisation

Three-ranker score rows: for the chosen resample, one walnut rail per ranker (Bradley-Terry, converged Elo, paper Elo) with a peg at its preserved-triple share. The Bradley-Terry peg is drawn as the fixed reference line through all three rows, so the eye reads the gap of each Elo variant to it. Shares and counts are printed beside the rail in mono; the rail is decoration of a number that is always shown as text.

## The one measured chart

A dot strip of D (converged Elo share minus Bradley-Terry share) for all 50 resamples, with the 2 point margin drawn as two hairlines and the 95% interval as a walnut bar. The selected resample is the one filled dot. Axis labels in mono, muted grid, no second series.

## Control states

Buttons and list items: 44px minimum target, hairline border, walnut text. Hover: accent wash surface. Pressed and selected: `aria-pressed` or `aria-current` with walnut fill and cream text. Focus: 3px walnut outline with 2px offset, visible in both schemes. Disabled is not used.

## Motion

One user-started step-through over the 50 resamples (Play, Pause, Reset): finite, 50 steps at 400 ms, pauses when the tab is hidden, and under reduced motion the Play control is hidden and the strip is static. No load animation, no hover scale.

## Copy tone

Plain declarative sentences with denominators. Claim text is shown verbatim from claims.json. No exclamation marks, no hype, no uppercase tracked labels. The differing paper Elo result sits in our half and is framed as a difference in Elo setup.

## References used

1. FIDE-style tournament crosstables: ruled rows, tabular figures, the reference row idea for the score rows.
2. The paper's own Table 1 layout: rankers as rows and datasets as columns, kept for the paper half so the reader can map our numbers back.
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): one accent used once or twice per screen, hairlines instead of borders, sentence case labels.
4. Edward Tufte's dot plots: the 50-resample strip as dots on a common scale, no bars.
