---
name: essay-team
description: Runs the essay workflow for a folder containing the question, mark scheme and example essays. Finds and checks sources, writes a plan for approval, drafts the essay, then marks until it reaches 70+.
argument-hint: <folder>
disable-model-invocation: true
---

Run the essay team on the folder `$ARGUMENTS`. Pass the folder path to every agent.

Harvard style (Cite Them Right) for all referencing.

## Step 1: Read
Read the essay question, mark scheme and any example essays in the folder. If the question or mark scheme is missing, stop and tell the student. Don't guess.

## Step 2: Sources
1. Run the `source-finder` agent. It saves `sources.md`.
2. Run the `source-checker` agent. It saves `checked-sources.md`.
Report how many sources were verified and removed. If fewer than 20 are verified, say so and ask whether to run source-finder again.

## Step 3: Plan, then STOP
Write `<folder>/plan.md`: a section-by-section plan matched to the mark scheme. For each section give the heading, target word count, which criterion it earns marks on, the argument or point, and which VERIFIED sources it will use. Use only VERIFIED sources. Make the word counts total the required length.

Show the plan to the student and STOP. Don't run essay-writer until the student approves it. If they ask for changes, update plan.md and ask again.

## Step 4: Draft
After approval, run the `essay-writer` agent. It saves `essay-draft.md`. Report the word count and any [SOURCE NEEDED] gaps. Tell the student to edit the draft and say when they're ready.

## Step 5: Mark
When the student says they've edited the draft, run the `marker` agent on it. Show the mark, grade and where marks were lost. Don't rewrite the essay yourself.

## Step 6: Repeat
Whenever the student says "mark again", run the `marker` agent again on the current draft. The target is at least 90% on EVERY criterion (the top band, 95 or 100 on categorical schemes), not just an overall first. Repeat until every criterion meets it, then say so and stop. If a criterion can't reach it (for example the process mark), say why.
