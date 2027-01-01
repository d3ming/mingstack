---
name: release
description: Prepare, review or cut a repo release, or write its release page.
metadata:
  suggested-level: deep
---

# Release

One process for every repo. Each repo changes or adds to it in its own release
page, `docs/release.md` unless its root instructions name another file.

## Read the repo's page first

The page says what a release is there, the commands, what runs in production,
the risky areas, what to check in the product, how to undo it, and who gives the
go. Follow it wherever it differs from the steps below. It can add steps, replace
commands or skip a step with a reason. It can tighten the four rules, never
loosen them.

No page? Draft one from [the template](references/release-page.md) using what
the repo really does (its last tags, build files, schedules and deploy path),
and stop before any cut until it is agreed.

## Four rules

1. **One exact commit.** Review, checks and the go all name the same full
   commit. A new commit in the release needs its own review and a fresh run of
   the checks.
2. **Nobody approves their own work.** Each risky area is read by someone who
   did not write it. A fix made during the release is new code: someone other
   than its author reads it.
3. **The go comes from the person the page names.** "Prepare" or "check" is not
   a go. "Cut it" is, even before a commit is chosen: it covers the commit that
   comes through steps 1 to 6 with nothing left blocking. Ask again only when you
   would ship a known problem they would want to weigh, or drop something they
   asked for. The go never covers spending, deleting data or making something
   public unless it says so.
4. **Undo changes code, never saved data.** Records, user data and past results
   stay as they were.

## How far to go

- **Check:** a read-only verdict on a candidate. Change nothing.
- **Prepare:** steps 1 to 6, fixes included, then stop for the go.
- **Cut:** all nine steps. Needs the go.

The default shape is a tag on the main line, with no release branch, release pull
request or release-only checks. A repo whose page says otherwise keeps its own.

## Steps

Keep the state in the draft release notes, somewhere another agent can read and
pick up. A step is done when its evidence is written there.

1. **Pick the commit.** Choose one on the main line whose checks pass, clear of
   scheduled jobs. Read the last release's open action items. Record the last
   release, the candidate and how much changed between them.
2. **Write the notes.** First the link comparing the last release with this one,
   then three to six plain bullets on what changes for the people who use it.
   Then the risky areas, ranked, and what nobody will review, with the reason.
   Include data and settings that changed outside Git.
3. **Review by risky area.** Give each reviewer the files, what the change
   claims and the failures to hunt, but not your opinion. Look first for wrong
   output that looks right, lost data and jobs that can fail unseen. Check the
   product as well as the code: trace real user-facing outputs back to their
   source. Cover everything since the last release. Large ranges go by area, not
   commit by commit, and one reviewer reads the whole range against the notes for
   changes that clash and claims it does not support.
4. **Settle every finding.** Reproduce it, then fix it, revert it, or accept it
   with an owner and a reason. Wrong user-facing outputs, lost data and exposed
   private data always block. Fixes land on the main line, and the release
   moves to a commit that has them. After three rounds that keep finding
   blockers in one area, take that change out.
5. **Prove the commit.** Run the page's full check on the exact commit in a
   clean checkout. Name every skipped check and where it did run. A pass on an
   older commit or a dirty checkout does not count.
6. **Recommend.** One line: cut or hold, and why, then known problems that would
   ship, with the exact commit. Get the go if rule 3 says you still need it.
7. **Cut.** Confirm the commit has not moved, then tag it, or merge it where the
   page says so.
8. **Go live and confirm.** Follow the page. If later commits went live too, read
   them and name them. Show from the live system that it
   runs the released commit, then check what people see. Merged, live and
   working are three separate claims. If it is wrong, undo it the page's way
   first and investigate after. A plain return to the last released code can go
   live before its second reader; anything more cannot.
9. **Hand over.** Give the repo's lead a short retrospective: what went wrong or
   ran long, its cause, and action items with an owner and a checkable result.
   The lead accepts, changes or rejects each one. Put them where the page says,
   so the next release starts by reading them. Nothing went wrong? Say so in one
   line.

Stop and say so when evidence is missing. Never weaken a check, skip a failing
test or describe an unchecked thing as fine to finish a release.

## Running it from another machine

Do every step you can where you are. For the rest, the release page names a
command to run on the live machine. It leaves a verifiable record of the commit
it used (for example, a version endpoint, log line, or deploy receipt). Check
that record; do not assume the command worked.

## Report

What was released (name and commit), what changed, whether it is live and how
you know, what is still wrong, and what was not checked.
