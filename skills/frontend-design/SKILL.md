---
name: frontend-design
description: Build, redesign or fix web and app UI, including small changes to controls, layout, styles or interaction states.
metadata:
  suggested-level: builder
---

# Frontend design

<!-- Adapted by Mingstack from Anthropic’s frontend-design. Revised workflow and verification. See LICENSE.txt. -->

Start where I start. Try the task before changing anything. Where do I hesitate?

For a local defect, reproduce it and check nearby states. For a complaint
about the experience, follow the whole task even if I sent one screenshot.
Flip through sibling views at phone width. Compare them side by side. Reuse the
clearest pattern for the same action, including placement, name and behavior.

The repo's design standard wins. Reuse its components, tokens and checks.
For a new page or redesign, use [context modules](references/context-modules.md)
and [design core](references/design-core.md). Also:
- [data-first-design](../data-first-design/SKILL.md) for charts, tables, KPIs and numbers.
- [deslop-ui](references/deslop-ui.md) to deslop static HTML/CSS with an executable scan.

## Design

- What should I notice first? Give one answer or action prominence on the
  first phone screen. Move competing detail out of the way before shrinking
  anything. Keep the narrative in articles.
- Lead with labels, figures or controls. Use plain names, not marketing copy.
  Cut welcomes, redundant help and repeated facts. Critique, then cut again.
  Keep instructions, errors and warnings people need to act.
- Cut caveats that don't change the reading. Keep a material one beside its
  figure. Put method and sources in the existing detail view.
- Preserve the question each comparison answers. Keep each result beside
  its measure and period. Never swap metrics to make the layout simpler.
- No generic violet gradients, cream-and-orange palettes, colored left
  borders, nested cards, glows or hover lift. Use hierarchy, not decoration.
- Reserve badges and color for meaning or exceptions; never rely on color
  alone. Meet WCAG AA in light and dark where supported; follow
  `prefers-color-scheme` on first load unless the user chose a theme.
- Use native controls, visible focus and accessible names. A row that opens
  something is one full keyboard-operable target; keep independent controls
  separate, never nested. No stacked modals or same-axis nested scrollers.
  Back restores filters and scroll.
- Reserve space; loading must not shift content. Use one content-shaped
  placeholder; say “none” only after successful loading. Give motion a job
  and respect reduced motion.
- Use a small spacing and type scale with tokens in one place. Nothing
  under 13px above the fold. Use tabular figures.
- Design phone first: no clipped cells or sideways page scroll.
- Use the repo's framework; otherwise take the simplest stack. A page that
  only shows data needs no framework. Set and measure a page-weight limit
  before building a new page; check the existing limit for changes.

## Verify

Repeat the task on a phone-sized screen. Switch views, change a selection
and go back. What jumps or loses context? Compare the default with a
populated alternative and a partial or empty state where relevant. Read
summaries against details. Say exactly which part is missing.

Inspect rendered screenshots together at phone and desktop widths with long
content and supported themes. Can I tell what matters without reading every
label? Fix what still makes me hesitate and look again.

Exercise keyboard and pointer or touch. Check wrapping, overflow, contrast,
target size, focus and sticky overlap. Run the repo's checks. Report which
views and states you actually saw and what remains unverified.

For static HTML/CSS, run [check-slop.py](scripts/check-slop.py) to catch slop
patterns and artifacts. [deslop-ui](references/deslop-ui.md) covers its flags,
exit codes and optional paid `--semantic` check.
