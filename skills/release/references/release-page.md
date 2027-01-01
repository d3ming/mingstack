# Release page template

Save as `docs/release.md`. Keep it under a page. Write only what is particular to
this repo; the `release` skill already covers the common steps. Delete rows that
do not apply.

```markdown
# Releasing <repo>

The `release` skill gives the common steps. This page wins where they differ, except that
it cannot loosen the skill's four rules.

| | |
| --- | --- |
| **A release is** | <a tag on the main line, a merge into a branch, a published package> |
| **Main line** | <branch>. Merging there <does / does not> already reach users |
| **The go comes from** | <person>, for <what> |
| **Lead who gets action items** | <who>, in <where they are kept> |
| **Avoid** | <times when jobs run> |

## Commands

| Step | Command | Runs on |
| --- | --- | --- |
| Set up a clean machine | | |
| Full check | | |
| Cut | | |
| Go live | | |
| Show what is live | | |
| Undo | | |

## What runs in production

Every checkout, service, schedule and outside job that uses this code, and which
of them need a restart. Which checks count when run on another machine.

## Risky areas

Most dangerous first: the area, its files, and the failure to hunt.

## Check the product

What a person would look at, and which results to trace to their source.

## Never undo

Data, records or public promises that a rollback must leave alone.

## Different here

Steps added, replaced or skipped, each with its reason.
```
