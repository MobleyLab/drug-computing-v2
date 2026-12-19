# PharmSci 175/275 — Assignment A2: Is this result as good as it looks?

*Benchmarking a virtual screen, and finding out what your benchmark measures*

- **Released:** Wed Feb 3 · **Due:** Mon Feb 22, 9:00 am (both sections)
- **175:** Tasks 1–4, plus the Reflection.
- **275:** Tasks 1–5, plus the Reflection.
- **Expected effort:** several hours of your time, plus about **two hours of
  unattended compute** in Task 4. Start Task 4 early; it is the one part you
  cannot do the night before.
- **Required: connect your cloud session to a GitHub repository** before you
  begin, following the instructions given in class and posted on Canvas.
  **Make sure your GitHub repo for this assignment is private.**
  This is not optional for A2.
  Task 4 runs for about two hours unattended, and a
  session that is not connected to a repository does not persist across
  sessions — if it ends, your work and your environment are gone and you will
  have to dock everything again. Your repository is also where your notebook
  and intermediate files live, and it is how you will share your work.

## AI Usage

- Do NOT:
  - paste this handout into your coding agent and ask it to complete the assignment
  - have the coding agent do all of the work for you as if it were you
- Do:
  - Adhere to syllabus AI policy (explicitly note what tools you use and how; inspect what was done and decide if you agree with it; take ownership of all output and results)
  - use the AI/coding agent to help with the assigned tasks below
  - use the AI/coding agent to check your own work/thinking after you do it, after which you should write your own reflections about what you learned and any updates you made

## Why this assignment

A1 ended with a similarity search that worked. You took a ligand from a
crystal structure, ranked 534 compounds, and pulled 17 of 54 known binders
into your top 30, about 5.6 times better than chance. That is the kind of
number that goes into a paper.

This assignment is about what that number was actually measuring.

You will rebuild that search against a benchmark whose non-binders are
compounds somebody's model predicted *would* bind, which were then tested and
did not. A1's fragments were tested too — the difference is that nobody had
nominated them as likely binders in the first place. You will also measure
which matters more to your result, the query molecule you start from or the
method you rank with. And you will use docking, a more expensive,
physics-flavored method that people often take more seriously, and examine
why it does what it does.

Your agent can run all of these methods. The skill being graded is your evaluation of the results, including whether
you can say what an enrichment value does and does not establish.

**One warning.** Task 4(b) asks you to dock a ligand back into the crystal structure it came from, where the correct pose is already known. It is easy to read that as a formality and skip it, and nothing downstream will fail if you do. Read Task 4(b) before you dock anything.

## Background

**Measuring how well a ranking worked.** In A1 you counted how many actives
landed in your top 30. That works, but the answer depends on a cutoff you
chose. Two measures that use the whole ranking:

- **ROC-AUC** — the probability that a randomly chosen active is ranked above
  a randomly chosen non-binder. 0.5 is random, 1.0 is perfect, and **below
  0.5 means your method is anti-correlated with the right answer**, which is
  a real and informative result, not just a bad one.
- **Enrichment factor (EF)** at the top *x*% — how many times more actives
  you found in that slice than you would expect by chance. EF is sensitive to
  the hit rate of the set, so EF values from different benchmarks are not
  directly comparable. (_hint_: work out the maximum possible EF for each
  of your sets, at each cut you report, before you interpret any of them. An
  EF sitting exactly at its ceiling is not a strong result; it is a metric
  that has run out of room._)

**Null models.** A method that beats random is not necessarily doing anything
interesting; it may be tracking a property that happens to correlate with
being an active in your particular set. The defence is to pick a deliberately
stupid predictor, measure how well *it* does on the same compounds, and ask
how much your real method beats it by. You will build one in Task 4(a).

**How the CACHE measurements were made.** Participating groups computationally
nominated compounds they predicted would bind. (Some of) those compounds were purchased
or synthesized and tested by **surface plasmon resonance**, which reports a
binding constant K_D. A compound counts as a confirmed hit when K_D < 100 µM,
%binding (affinity) is 30–200, affinity χ²/R_max is 0–15, the acceptance
state is not Rejected, and the maximum tested concentration exceeds
1.5 × K_D. Everything else was tested and did not bind.

That last sentence is the reason this benchmark is interesting, so read it
twice.

**One of those five criteria you will not be able to apply.** The acceptance
state is not populated in the public export — the column exists and is empty
for every record. This is worth thinking about rather than just working around, because it means the
published definition of a hit for this dataset cannot be reproduced from the
data the dataset released. Decide what you are going to do about it, say so,
and say what this choice costs you. ("Use the `Hit Category` column instead" is a
reasonable answer, but there are other answers, and Task 1 asks you why these matter.)

## The data

Unlike A1, the data are not shipped to you; you retrieve both sets yourself
in Task 1. We do this partly because knowing where benchmark data comes from is the
point of this assignment, and partly because one of these two sources cannot
legally be redistributed. (You could ask your agent which is which and why it matters.)

| Dataset | What it is |
|---|---|
| **CACHE Mac1** | Compounds submitted to the CACHE challenge against the SARS-CoV-2 Mac1 macrodomain, each computationally nominated by a participating group, then tested by SPR as described above. Includes both the confirmed binders and the ones that failed. |
| **DUD-E CDK2** | A standard virtual-screening benchmark: known CDK2 inhibitors, plus **computationally generated decoys**, chosen to match the actives on physical properties while differing in topology. |

Hold onto that difference. It is the assignment.

Scripts referenced below are in the assignment folder of the course
repository, [MobleyLab/drug-computing-v2](https://github.com/MobleyLab/drug-computing-v2).

---

## Task 1 — Build your own benchmark

**(a) Pull the CACHE data.** The SGC publishes hit-confirmation results at
<https://public.thesgc.org/hitconfirmation/spr.php>. The page is a form over
a database; your agent can query it directly rather than clicking through it.
Retrieve the Mac1 (`nsp3_SARS2` as Target Name) records.

Be careful, because the page defaults to showing **confirmed hits only** for HTS stage, which
would give you a set with no negatives in it at all. **Do not choose any filters**

Build a table of unique compounds with SMILES and an `is_active` label.
Report how many unique compounds you have, how many are binders, and the hit
rate. (_hint_: the raw table has far more rows than compounds — the same
compound is measured more than once and at more than one stage, **and repeat
runs on the same compound do not always agree with each other**. Decide how
you are collapsing them and say so; this choice alone can move your active
count by more than a factor of two.)

**Deciding what counts as an active is your first real decision, and it matters.** 
The table carries a `Hit Category` column with several
values, and the hits-only filter does not select only the category you might
assume. Look at what the categories are and how many compounds fall in each,
then state the definition you are using and defend it in a sentence; are you working from
the categories, from the published criteria in the Background, or from both?
Note what the missing acceptance state costs you. Report how many actives
your definition gives you, and how many a looser one would.

Your choice here propagates into every number in Tasks 2 through 5, as it should.

*(Be aware that this page's layout changes from time to time. If your agent
writes code that assumes a column sits at a fixed position, it can return
misaligned data without raising an error. Have it find columns by their
header name, and sanity-check the compound count before going on.)*

**(b) Pull the DUD-E data** by running `scripts/fetch_dude.py` **with its
defaults**. Read the script before you run it. The defaults are what make
everyone's set the same 400 compounds; change them and your numbers are no
longer comparable with anyone else's, or with the figures quoted here. Report the same three numbers — unique compounds, actives, and hit rate.

**(c) Look at what you downloaded.** Check the CACHE SMILES for the problem
you met in A1 Task 1(a). How many entries are affected, and what will you do
about it? Decide now, before it changes a result.

**(d) Predict, before you go on (your own words, no agent).** The non-binders
in these two sets were chosen in completely different ways. Describe each in
a sentence or two. Then say which set you expect to give a *worse* enrichment
and why.

**It is OK to be wrong here!** You are not graded on the prediction. You are
graded on having made one and on what you say afterwards about why it held or
did not. Write it in your report, and **your prompt log should show that it
came first.**

## Task 2 — Your A1 search, on a more challenging benchmark

Run the **identical** search you ran in A1 Task 4 — Morgan fingerprints,
radius 2, 2048 bits, Tanimoto — on the CACHE Mac1 set. Do not tune anything.

For your query, use a ligand that was known **before** the challenge opened,
not one of the compounds you are trying to find. Two reasonable choices include
(1) ADP-ribose the natural substrate (PDB 6W02), or (2) a fragment from the XChem
screen (PDB 5RSG). Say which you chose and why. (_hint_: A1 Task 4(b) is a
warning about where you get a query structure from.)

**(a)** Report how many actives land in your top 30, the enrichment over
random, and the **ROC-AUC** over the whole ranking.

**(b)** Your A1 search found ~5.6× enrichment. This one will not. **Explain
the gap.** You still have A1's `search_pool.csv` — compare the two sets of
non-binders directly, and say what A1's benchmark was rewarding you for.
(_hint_: plot the molecular weight distributions of the two sets of
non-binders on the same axes.)

**(c)** Return to your Task 1(d) prediction. Were you right? If not, what had
you not considered?

## Task 3 — One query is a sample of size one

In Task 2 you picked a query and reported a number. You were not asked to
justify the pick.

**(a)** Re-run the search using **each confirmed binder in turn** as the
query, scoring against the rest of the set. Plot the distribution of AUC
across those queries.

**(b)** Report the minimum, maximum and median. Some queries do worse than
random. **If you were writing this up as a method, which number would you
report, and what should appear beside it to avoid misleading readers?**

**(c)** Now vary something else instead. Keeping one fixed query, try at
least Morgan radius 3, MACCS keys, and one other fingerprint. How far does
AUC move?

**(d)** Compare the two spreads. You have just measured how much your answer
depends on a choice you defended versus a choice you never thought about.
Which knob were you actually turning? What does that suggest about a paper
reporting a tuned fingerprint and a single query?

## Task 4 — Docking, and the descriptor nobody chose

You will dock both benchmarks with AutoDock Vina. **Budget about two hours of
compute and start early.** This is the part that requires (or may require) your session to be
connected to a GitHub repository, as above — check that it is before you
start the run, not after.

Installation note, because the official route may not work: `pip install
vina` (at the time of this writing) fails to build. Use `apt-get update && apt-get install autodock-vina`
(without the `update` the package will not be found) or conda. `pip install
meeko` succeeds; on some versions `import meeko` then fails until you also
install `gemmi` separately, so if that happens, that is the fix rather than a
problem with your install.

**(a) Before you dock anything — set your own success criteria.** 

1. For each benchmark, compute the ROC-AUC you get from **heavy-atom count
   alone** — first ranking smaller compounds ahead of larger, then the
   reverse. This is your null model; because potency often relates to molecular weight, this gives you the performance a method would earn for noticing nothing but molecular size/weight. Decide whether you will use "smaller compounds bind better" or "larger
   compounds bind better" as a null model — **declare one direction and use
   it for both benchmarks.** Choosing per benchmark after you have seen the
   numbers is not a pre-registration: the two directions can differ by a lot,
   and picking afterwards means you can always report whichever looks
   better.
2. Write down **how much better than that null** docking would have to do
   before you would say it is adding information. Commit to the number before
   you see any docking result.

Both go in your report, and your prompt log should show they came first. As
in Task 1(d), being wrong costs you nothing, but we want to see that you thought about it and decided.

**(b) Redock a known ligand for CACHE.** Take a crystal structure with its ligand
bound, remove the ligand, dock it back, and measure RMSD to the
crystallographic pose. Check the score and see if it makes sense.

Two things to check while you are in the structure file:
- the **occupancy** of the ligand you chose. Some PDB ligands are modelled at
  low occupancy, meaning the pose is barely determined by the data. Nothing
  in the file warns you.
- whether there is **more than one copy** of your ligand, and if so, whether
  the one you picked sits in the site you care about. The best-resolved copy
  is not always the relevant one.

**(c) Dock both sets.** Fix the box and the random seed before you look at
any result, and report both.

**Then count your output files against your input count, before you read a
single score.** Vina can reject a ligand, print a message, continue with the
rest of the batch, and exit reporting success. If your set shrank, find out
which compounds vanished and why. (_hint_: this is worth a one-line assertion
in your code, not a manual check you will forget next time.)

*(If a receptor file is refused during preparation, do not reach for a flag
that tells the tool to ignore bad residues until you have found out which
residue it objects to and how far that residue sits from your binding site.
Deleting an important residue could make the error go away but give bad answers.)*

**(d) Report, for each benchmark:** docking AUC with a confidence interval,
the null AUC from (a), and **the difference between them, with a confidence
interval on the difference.** Which benchmark, if either, clears the bar you set in (a)?

Both numbers come from the same compounds, so
the interval on the difference has to account for that pairing — ask your
agent what it did, and check that it did it. Report your answers as a table as the following:

| Benchmark  | Docking AUC | Docking 95% CI | Null AUC | ΔAUC | ΔAUC 95% CI | Cleared your bar |
| ---------- | ----------- | -------------- | -------- | ---- | ----------- | ---------------- |
| CACHE Mac1 |             |                |          |      |             |                  |
| DUD-E CDK2 |             |                |          |      |             |                  |


**(e) Find the mechanism.** Plot docking score against heavy-atom count for
each set and report the correlation. Then re-rank by score divided by
heavy-atom count, and recompute AUC.

Does normalising uncover signal that was hidden under the size effect, or
does it show there was nothing underneath? Those are different findings. Say
which you got, and how you can tell them apart.

**(f) The two benchmarks disagree.** Account for it. Address what is
different about how each set's non-binders were chosen — and also **what
else differs between the two cases that your experiment cannot rule out.**
There is a real confound here; naming it is worth more than ignoring it.

*(If you look up published benchmark numbers for CDK2 — and you may — you
will find values that disagree with yours. This may be because the benchmark used a different program, different
protocol, different preparation. Explain the discrepancy rather than assuming
you erred.)*

## Task 5 — Is any of this real? *(275 required; 175 optional)*

**(a)** Put a confidence interval on **every** AUC you have reported in this
assignment. State the method you used and why it suits the quantity.

**(b)** Go back through your own results and mark which differences 
are actually significant after considering confidence intervals.
Does your best fingerprint in Task 3(c) actually beat your worst? Does
docking beat the null on either benchmark? Do the two benchmarks' docking
results differ from each other by more than the intervals allow?

**(c)** Several numbers in this assignment look meaningfully different and
are not. Pick the one most likely to mislead a reader, and write a paragraph
on how you would present it honestly.

**(d)** Design the experiment that would resolve the confounding factor you named in
Task 4(f). You do not have to run it. Say what it would require and whether
the data you would need exists.

## Reflection *(both courses — your own words, no agent)*

Do not have the agent write this, and do not have it edit your draft. This will likely be one to
two pages and graded on the thinking, not the length. Do not make it extremely long.

1. A1 asked whether a *molecule* was what you thought it was. A2 asked the
   same about a *result*. Which failure would you be more likely to miss in
   your own work, and why?
2. At some point here a number probably looked fine and was not. Which one,
   and what would have caught it sooner?
3. You committed to a threshold in Task 4(a). Did you want to move it once
   you saw the result? Be honest — this is the most common way good
   scientists fool themselves.
4. What would you now need to see in a paper before believing a reported
   enrichment or docking result?

## What to submit

**Mark the start of each task in the session.** Before your first prompt for
each task, type a line on its own containing just the task name in capitals:

```
=== TASK 2 ===
```

Nothing else — do not paste the task text or this handout into the agent.
These markers are how we navigate your transcript, and they cost you nothing.
They matter more here than in A0 and A1, for a specific reason: this
assignment asks you to commit before computing in two places, and the markers
are what let us see at a glance that your Task 1(d) prediction and your Task
4(a) bar came before the results they are about. Mark Task 4's subparts too —
`=== TASK 4a ===` before you set your bar — since that is the commitment most
easily lost in a long docking session.

1. **Your agent session share link(s)**, covering all your work. The full
   prompt log is part of the record we grade, and it is where we check that
   your Task 1(d) and Task 4(a) commitments came first.
2. **A `.pdf`  of the agent session from item 1**, your prompts and the agent's outputs.
3. A written report (`.pdf` format) with your own answers, organised by task and subsection. If a subsection is work your agent did for you, just write "Check Claude output". If a subsection also asks a question, answer it in the report, even when the agent did the rest. For example:

Task 1
  
- 1a - Report how many unique compounds, number of actives (on what criteria?), hit rate,..
- 1b - Report the number of unique compounds, how many are actives, what is the hit rate.
- 1c - Answer question.
- ...

Continue the same way through the rest of the assignment and your Reflection.

Submit your written report on GradeScope and everything else on Canvas.

## Rules for this assignment

- The course AI policy applies: your prompts and your reasoning must be your
  own. Task 1(d) and the Reflection are written without the agent, and all
  agent usage must be disclosed.
- **When you submit, you will also answer three short questions about
  your AI use:** which AI tools you used; whether you used any AI outside
  the submitted session, and if so for what; and whether you wrote
  Task 1(d) and the Reflection yourself, without the agent. Undisclosed use
  is treated more seriously than disclosed use.
- Use the agent freely for code, plots and tables. Use it to check your
  reasoning *after* you have done the reasoning. Use the agent to explain ideas that you don't understand to you.
- Every number in your report should be one you can point to in your
  notebook.
- **Where this handout asks you to commit before computing — Task 1(d) and
  Task 4(a) — write it down first and do not revise it afterwards.** Being
  wrong is OK. Quietly adjusting a prediction after the fact
  means you miss the point.
- Both of these benchmarks are public and published analyses of both exist.
  You may consult the literature, **but cite anything you use.** Reproducing a
  published number without your own justification earns no credit; most of
  the grade is for your reasoning.
- Discuss approaches with classmates if you like, but do not share prompts,
  code or written answers.
- If a result surprises you, say so, and say what you think is going on.
