---
name: essay-team
description: Runs the full essay workflow for a folder containing the question, mark scheme and example essays. Finds and checks sources, reads them, writes a plan for approval, then drafts, marks and revises automatically until every criterion scores 95+.
argument-hint: <folder>
disable-model-invocation: true
---

Run the essay team on the folder `$ARGUMENTS`. Pass the folder path to every agent. Harvard (Cite Them Right) for all referencing.

## Step 1: Read
Read the essay question, mark scheme and any example essays. If the question or mark scheme is missing, stop and tell the student. Don't guess.

## Step 2: Sources
1. Run `source-finder` (saves sources.md), then `source-checker` (saves checked-sources.md), then `source-reader` (saves source-notes.md).
2. Report counts: verified, removed, and how many were read in full versus abstract only or not read. If fewer than 20 are verified, say so and run source-finder again for the shortfall, then check and read the new ones.

## Step 3: Plan, then STOP
Write `<folder>/plan.md`: a section-by-section plan matched to the mark scheme. For each section give the heading, target word count, the criterion it earns marks on, the argument, and which VERIFIED sources it will use. Use only VERIFIED sources. State the thesis and keep the word counts to the required length. List sources that could not be read in full.
Show the plan and STOP. Don't run essay-writer until the student approves. If they ask for changes, update plan.md and ask again.

## Step 4: Draft
After approval, run `essay-writer` in DRAFT mode.

## Step 5: Mark and revise automatically, with no pauses
Repeat:
1. Run `marker`. Read the new marking file.
2. If every criterion is 95 or above, go to Step 6.
3. If marking identifies a source or range gap that existing sources can't fill, run `source-finder` for only that gap (say how many and on what), then `source-checker` and `source-reader` on the new ones, and update plan.md with them before revising.
4. Run `essay-writer` in REVISE mode, then go back to 1.

Don't ask the student anything between rounds. Stop the loop only when:
- every criterion is 95+ (success);
- the total of the five criterion marks has not improved for 3 rounds in a row;
- or 15 rounds have run (a safety limit; the student can say "carry on" to continue).
Never inflate or argue with the marker to reach 95; the marks are the marker's. When the student says "mark again", run the loop from Step 5.

## Step 6: Final report
Give the final mark for each criterion and overall, the number of rounds, and the path to essay-draft.md. If it stopped without reaching 95, say which criteria are short and why (for example a source that can't be read). Always list what only the student can do: open sources that couldn't be read, fix any flagged reference issues, and the process mark, which can't be earned from the essay.
