---
name: data-first-design
description: Design data so the evidence carries the argument. Use when making or fixing anything that presents numbers, such as a chart or graph, a metric or KPI card, a comparison or results table, a social card, a dashboard or the graphics in an article, or when asked to visualize or show the data.
metadata:
  suggested-level: builder
---

# Data-first design

Data earns attention when each graphic answers one question and earns the next.
Keep the graphics uncluttered, and write for a reader who has zero prior context.
For the prose of a report or article, use [write-better](../write-better/SKILL.md).

## Write for a zero-context reader

- **Assume the reader knows nothing of the backstory.** In an article, open by
  explaining what happened, what claim is being tested, and why it matters
  before showing the first chart.
- **Plain words over shorthand.** A headline, label or sentence never uses a
  column name, internal identifier or abbreviation without saying what it
  means ("active users who returned within 7 days", not the data series' code).
- **An article is still an article.** Clean graphics do not mean deleting the
  writing. Write real narrative prose around the charts to set up each test,
  explain why it matters, and bridge to the next question. Only cut filler that
  merely repeats numbers the reader can already see on the chart.

## Sequence the graphics

- **One question per graphic.** Write the title as a plain-English takeaway a
  cold reader understands immediately without needing to decode the chart first.
  Two findings, two graphics.
- **Let each graphic earn the next.** Let the reader form a plausible conclusion
  on Chart 1, then test, flip, or unpack it on Chart 2.
- **Keep the two numbers that decide the question, not twenty.** Separate share,
  growth rate, and dollar contribution into distinct views; show starting bases
  whenever a small denominator could distort the reading.

## Choose the form and comparison

- **Baseline first.** Show what the figure is judged against (prior period,
  unconditional average, control, zero) right beside it. Never invent one. If a
  missing baseline changes the reading, say so in a few words at the figure.
- **Form follows the question:** zero-based bars for amounts or rankings;
  equal-height stacks for mix; a waterfall for reconciliation or contribution;
  a line for change over time; a sorted table for exact lookup. Paired charts
  keep the same unit-per-pixel scale while cropping each panel to its own range.
- **Put reasoning on the mark.** Connect the exact endpoints behind a change
  with one bracket or direct label instead of a row of badges. Mark a threshold
  only if crossing it changes the meaning.

## On the graphic face vs. behind the fold

- **Keep the graphic face clean.** On a chart or standalone card, show only the
  title, plain short labels, figures with units, baseline, and material caveats.
  Never paste filter formulas, caveat walls, or paragraphs inside a chart or
  metric card.
- **Keep material qualifications attached.** A caveat that changes the reading
  stays short beside the figure it affects (`2 cases`, `picked in hindsight`,
  `month to date`). Cutting clutter must never hide a real limit.
- **Limit a long article's face to 1–3 high-signal charts or summary tables.**
  Fold reference tables and raw data dumps behind `<details>` or `Data & notes`.
- **Tuck method and arithmetic into `Data & notes`.** Reproducible formulas,
  raw tables, and data sources live in a quiet footnote or `<details>` drawer at
  the bottom, out of the graphics.
- **Refuse AI defaults:** one accent color on the focal figure (rest grey),
  direct labels over legends, honest zero-based scales, no all-caps kickers,
  pill badges, nested cards, or gradients.

## Second pass (mandatory)

Render at desktop and phone widths and read it cold as a stranger with zero
prior context: does the opening make sense without having seen any prior post?
Does the prose read like a real article while each graphic makes its point in
three seconds? Check legibility at phone width (keep axis and data labels at
least ~11–12px CSS; never tiny ~7px labels). Verify every plotted value against
source data, cut any unexplained jargon or chart clutter, and re-render.
