# PharmSci 175/275 — Assignment A3: The model is not the limit

*Predicting ADMET properties, and finding out what is actually stopping you*

- **Released:** Wed Feb 17
- **Due:** **275 — Mon Mar 1, 9:00 am** · **175 — Mon Mar 8, 9:00 am**
- **Both courses do Tasks 1–4, plus the Reflection.** An optional bonus,
  `bonus-task5.md`, is open to both and graded as extra credit.
- **Expected effort:** 6–8 hours, most of it in Tasks 1 and 2. Everything runs
  on a laptop in seconds to a few minutes — there is no long unattended
  compute in this assignment, unlike A2.
- **Part of your grade is a Canvas quiz** with specific numbers you compute
  along the way. Those numbers have right answers. The written parts do not.

## AI Usage

- Do NOT:
  - paste this handout into your coding agent and ask it to complete the assignment
  - have the coding agent do all of the work for you as if it were you
- Do:
  - Adhere to syllabus AI policy (explicitly note what tools you use and how; inspect what was done and decide if you agree with it; take ownership of all output and results)
  - use the AI/coding agent to help with the assigned tasks below
  - use the AI/coding agent to check your own work/thinking after you do it, after which you should write your own reflections about what you learned and any updates you made

## Why this assignment

In A2 you found that a docking result was mostly tracking molecular size — a
descriptor that was mostly accidental, and not something we intended to use. The method looked like it was using physics to predict binding, but really it was relying on a proxy.

This time you build a model that learns from data instead, on a real
Adsorption, Distribution, Metabolism, Excretion and Toxicity (ADMET) endpoint,
and you measure your model's performance against that of **350 teams who did exactly
this in a public competition in 2026.** Their scores are published. So is
their code and their written reasoning. You can see precisely how your model compares to theirs.

Here is what makes it worth your time. **Those teams generally all ran into the same performance problems, 
and their models end up doing far worse than the data would seem to allow.**
The experimental measurements are good enough, in principle, to support a far
more accurate model than anyone built. Something else is in the way.

Your job is to find out what, using the data in front of you.

You will also likely find that when you ask your model *which molecular properties matter*,
it gives you a confident answer that largely falls apart when you check it. This finding will likely generalize beyond this dataset and challenge.

## Background

**The endpoint: PXR activation.** PXR is a nuclear receptor that acts as a
chemical sensor. When a compound activates it, the cell responds by making
more CYP3A4 — the enzyme that metabolises roughly half of all marketed drugs.
So a drug that switches PXR on can accelerate the clearance of other drugs a
patient is taking. That is a drug–drug interaction, and it is a common reason
a compound fails in drug discovery/design.

You have met this assay already. **In Session 2 you fit PXR dose–response
curves** and got pEC50 values with uncertainties on them. This
dataset is the same kind of measurement, at scale, and the uncertainties
matter in Task 4.

**pEC50** is −log10 of the concentration producing half-maximal activation.
Higher means more potent. It is a log scale, so an error of 1.0 is a factor
of ten.

**How a model like this is scored.** The usual measure is **mean absolute
error (MAE)** — the average size of your prediction errors, in pEC50 units.
Lower is better. You will also see **RAE** (relative absolute error) in the
challenge materials. On a fixed test set these are the same thing up to a
constant factor, so they rank models identically; report MAE and don't worry
about it.

**You have the whole leaderboard.** `data/activity_leaderboard.csv` in the
assignment folder holds all **100 published entries** — rank, MAE, Spearman
ρ, and the organisers' own statistical tier — taken from the results post,
which is archived on Zenodo under CC BY 4.0. So you do not have to estimate
where you stand. You look it up.

A few reference points from that file:

| | MAE |
|---|---|
| Best entry (rank 1) | **0.406** |
| Tier 1 boundary (ranks 1–28, statistically tied) | **0.436** |
| **Median published entry** | **0.460** |
| Worst published entry (rank 100) | **1.034** |
| Predicting the training-set median for every compound | **0.799** |

Two things to take from this before you start.

**The field is tightly packed.** 97 of the 100 entries fall between 0.40 and
0.60. The gap from the best model in the world to the median one is about
0.05 in MAE — smaller than the gap you will close in a single afternoon in
Task 2. This matters later: it means small MAE differences move you many
places, and that ranks are a poor way to think about model quality. **Do not
try to estimate your rank by interpolating between the numbers above.** The
entries are not spread evenly, and interpolation will put you many tens of
places higher than you really are. Open the file.

**And the worst published entry is worse than refusing to model anything.**
Somebody submitted a model that lost to predicting one constant for every
compound. That is a real result from a real competition and it is worth a
moment of your attention.

**A note on model choice, so you don't lose an evening.** You may use any
method you like. You should know that *tabular foundation models* (TabPFN,
TabICL) perform well on this kind of data but take **10–20 minutes per fit on
a laptop CPU**, which makes it painful to iterate. One of them refuses to run
on CPU at this dataset size without an override flag. If you want to try one,
do it last, after you have a working pipeline. Otherwise the slowest thing
here is the cross-validation in Task 2(c), which takes a few minutes;
everything else runs in seconds.

## The data

The dataset is `openadmet/pxr-challenge-train-test` on Hugging Face, released
CC BY 4.0. It contains:

- **`pxr-challenge_TRAIN.csv`** — 4,139 compounds with pEC50 values, each with
  a **standard error** and confidence interval. These are your training data.
  Note that the training file and the two test files carry the same columns in
  a **different order**, and the training file has two extra columns the test
  files lack. Select columns by name, never by position.
- **`pxr-challenge_TEST_BLINDED.csv`** — the 513 test compounds as the
  entrants first saw them: names and SMILES, no answers. 513 = 253 + 260, so
  this is Analog Sets 1 and 2 together, blinded. You do not need it; it is
  there so you can see what the task looked like from the inside.
- **`pxr-challenge_TEST_PHASE_1_UNBLINDED.csv`** — 253 compounds
  ("Analog Set 1") whose answers were released partway through the
  competition. **You may train on these.** The challenge's own instructions
  told participants to.
- **`activity_leaderboard.csv`** — the final standings of all 100 published
  activity entries: rank, username, tier, MAE and Spearman ρ, each with a
  link to that team's own model report. From Swain, Castellanos and
  MacDermott-Opeskin, *"It's the End of the PXR Challenge as We Know It (and
  I feel fine)"*, OpenADMET, 3 July 2026
  ([10.5281/zenodo.21786098](https://doi.org/10.5281/zenodo.21786098)), used
  under CC BY 4.0. The model-report links are worth your time in Task 4: they
  are the winning teams explaining, in their own words, what they tried.
- **`pxr-challenge_TEST_PHASE_2_UNBLINDED.csv`** — 260 compounds
  ("Analog Set 2"). **This is the test set the final standings were computed
  on, and it is the one you score against.**

The competition is closed, so there is no server to submit to. **You will
download the answers and score yourself.** That puts an obligation on you,
which the rules at the end of this handout spell out: read them before you
start.

**Retrieval and environment scripts** are in the assignment folder of the
course repository,
[MobleyLab/drug-computing-v2](https://github.com/MobleyLab/drug-computing-v2),
alongside this handout: `scripts/fetch_pxr_data.py` downloads the four CSVs
into `data/`, beside the leaderboard; `scripts/requirements.txt` builds the
environment; and `scripts/check_setup.py` tells you whether both worked
before you start.

**Use the pinned versions.** RDKit's descriptor list grows between releases —
the 217 descriptors below are RDKit 2025.09's, where 2024.03 computes 210 —
so a different RDKit gives you a different feature matrix and different
answers, with nothing on screen to warn you. `check_setup.py` checks this.

The OpenADMET team published a **tutorial notebook** with a baseline model
for this exact dataset; it is linked on Canvas, and Task 1 asks you to
reproduce it.

## Task 1 — Get a model running, and look at what you are predicting

**(a)** Before fitting anything, look at the training data. How many compounds
are there with a usable pEC50? What is the range, and what does a typical
value mean in concentration units?

**(b)** Look at the **`pEC50_std.error (-log10(molarity))`** column — the unit
is part of the column name, so copy it exactly or pandas raises a `KeyError`.
These are the uncertainties on the labels themselves, the same quantity you
put error bars on in Session 2, produced the same way. Plot their
distribution. You will use this in Task 4.

**(c)** Reproduce the baseline model from the OpenADMET tutorial exactly as
given: RDKit 2D descriptors as features, a stock `LGBMRegressor` with default
settings, trained on the full training set.

One detail is pinned, because it changes the answer. **RDKit fails to assign
Gasteiger partial charges to exactly one training compound**, leaving `NaN`
in 12 of its 217 descriptors. Nothing is missing from the *data* — every
compound has a SMILES and a pEC50 — it is the descriptor calculation that
fails.

**Drop those 12 columns, for every compound, keeping all 4,139 molecules**;
`useful_rdkit_utils.clean_descriptors()` does exactly this — note that it
returns *two* things, the cleaned table and the list of columns it kept, so
unpack both. Use the resulting 205 columns for the rest of the assignment.
Other handlings are defensible and give answers differing by up to 0.0145
MAE, which is why this one is pinned.

**(d)** Score it on Analog Set 2. Report MAE, R² and Spearman ρ.

> **Canvas:** number of training compounds used; baseline MAE, R² and ρ.
> With the 12 columns dropped as in (c), these are genuinely deterministic:
> stock LightGBM on fixed data gives the same numbers to four decimal places
> on every run and every seed. If yours differ, you have handled those 12
> descriptor columns differently — that is the only free choice in this
> task. Find it before you go on, because Task 2's checkpoint inherits it.

**(e)** Look your baseline MAE up in `activity_leaderboard.csv`. What rank
and tier would it have placed in, among the 100 published entries? Write one
sentence on whether that surprises you.

> **Canvas:** the rank the baseline would have taken, and its tier.

Most people guess too high before they look. That reaction is the useful
part: hold on to it, because Task 4 explains it.

## Task 2 — Make it better, and find out where you stand

Improve on the baseline. You may do anything you like except use the Analog
Set 2 answers (see the Rules).

At least three moves are worth trying, in this order:

**(a) Add fingerprints.** Morgan/ECFP4 fingerprints alongside the descriptors,
at **radius 2 and 2,048 bits** — pinned, because the checkpoint below has one
right answer and both settings change it. Descriptors summarise whole-molecule
properties; fingerprints record which substructures are present. They see
different things.

> **Canvas:** MAE using the **205 RDKit descriptors from Task 1(c)** plus
> Morgan fingerprints, with stock `LGBMRegressor` settings, training on the
> training set only. A fixed checkpoint with one right answer — report it
> before you tune anything.

**(b) Use the Phase 1 answers.** You are allowed to train on Analog Set 1's
253 labelled compounds. **Before you run it, write down what you expect** —
better, worse or no change, and roughly how much — in the file you will
submit. Then run it and report both numbers.

Writing the guess down first is the whole exercise; a prediction recorded
afterwards is not a prediction. Full credit for a wrong guess honestly
recorded, none for a right one that appeared after the result.

**(c) Average several different models.** Fit two or three *genuinely
different* kinds of model — for example a boosted tree, a random forest, and
a support-vector or linear model — and average their predictions.

Do this in two stages, in this order. The order is the point.

*Stage 1 — choose, using cross-validation only.* Score every candidate (each
model alone, and the averages you are considering) by cross-validation **on
the training data**. Write down the CV MAE of each one. Then **pick your
final model and write it down before you touch Analog Set 2.** That written
choice is what you are committing to; the rest of the assignment reports on
it. This is the slowest step in the assignment: cross-validating several
candidates over descriptors plus fingerprints takes a few minutes, not
seconds.

*Stage 2 — score it, once, and then explain what you see.* Score the frozen
model on Analog Set 2. Now, and only now, compute the **residuals** of each
component model on Analog Set 2 — the prediction minus the truth, per
compound — and correlate them between models. Then answer: if two models'
errors are correlated at 0.96, what does averaging them buy you, and why?

> **Read this before you run Stage 2.** Those residuals are computed from the
> answer key, and the table you build in Stage 2 ranks every candidate you
> considered in Stage 1. If you build it first and then choose, you have
> chosen your model on the test set — the violation named in the Rules, and
> the one that is hardest to see afterwards, because nothing in your code
> looks wrong. Your agent will do this by default if you let it; the
> stage order is what stops it.
>
> It also buys you almost nothing. We ran it both ways: honest
> cross-validation and the answer key pick **different** model combinations,
> and the key's favourite came out about 0.005 MAE ahead — a gain that exists
> only on the one set you were not allowed to choose on, and so is not yours
> to claim.

Report what happened, including if nothing did. **Averaging models that are
nearly the same as each other does essentially nothing; averaging genuinely
different ones helps a little.** Both outcomes are correct results and both
earn full credit. What earns no credit is reporting an improvement you did
not get — or reporting a model you chose in Stage 2.

**(d)** Report the Analog Set 2 MAE of **the model you froze in Stage 1 of
(c)**, and the rank and tier it takes in `activity_leaderboard.csv`. If some
later experiment scored better, say so and say what it was — but the number
you report is the frozen model's.

Also report **how many places you moved** between the Task 1 baseline and
this model, and what that cost you in MAE. The two numbers together are the
point, and the exchange rate between them is not constant. Down where you
are, the field is thin — about **two places per 0.01 of MAE**. Up near the
top it is six times denser, about **ten places per 0.01**. The same
improvement is worth a very different number of ranks depending on where you
are standing, which should tell you how much a leaderboard position is worth
as a measure of a model.

> **Canvas (recorded, not graded against a key):** your final MAE, your rank
> and tier, **the Stage 1 cross-validation MAE of that same frozen model**,
> the changes you made, and the honesty attestation. The two MAEs are
> reported together on purpose — see the Rules.

**(e)** You are very probably not in the top tier, and quite possibly not in
the top half — an afternoon's work does not beat teams who spent three
months. Before Task 4 asks you *why*, write down your current best guess in
one sentence. Do not revise it later; Task 4 will ask you to compare.

## Task 3 — Which molecular properties drive PXR activation?

A trained model will happily tell you which features it found important. This
task is about whether to believe it.

**Use the Task 1(c) baseline model throughout this task** — the 205
descriptors, no fingerprints, stock settings. Everything below is pinned to
it, including the Canvas numbers. Running Task 3 on a model that also has
fingerprints in it gives different answers to every part, which is itself
worth knowing but is not what the fields are checking.

**(a)** List the **top 10 descriptors by the model's built-in importance
score** (the default, which is gain-based).

**(b)** List the top 10 again using **split-count importance** — the same
model, the other built-in score. (Pinned: permutation importance is a
reasonable third method and you are welcome to add it, but the Canvas answer
below is for split-count.) How many of the **top 5** appear in both lists?

> If you use permutation importance, permute on **training data, or a
> held-out slice of the training data — not Analog Set 2.** Permutation
> importance scores features by how much performance drops on whatever set
> you hand it, and most implementations simply use the one you pass. Hand it
> Analog Set 2 and you have tuned your feature set against the answer key.

**(c)** Refit the model on **20 bootstrap resamples** of the training data —
same size, drawn with replacement — and collect the top 10 each time.

Compare each resample's top 10 against **the top 10 from your original
full-data fit in (a)**, and average that overlap over the 20. (Pinned:
comparing the resamples to each other instead gives a different, slightly
lower number. The comparison that matters is against the ranking you would
actually have reported.)

**(d)** Now test the ranking directly. **Delete the top 10 descriptors
entirely and refit.** How much worse does the model get? Then delete only the
single highest-ranked descriptor and refit. Compare the two.

> **Canvas:** top-5 agreement between the two methods in (b); mean bootstrap
> top-10 overlap in (c); MAE after deleting the top 10; MAE after deleting
> the top 1; the name of the descriptor that ranks first under **all three**
> methods.

**(e)** Result (d) is the point of the task. Explain it. Why does removing ten
"essential" features cost so little?

**(f)** One descriptor does survive every test you ran. Name it, and say
whether its importance makes chemical sense for PXR specifically. *(It does.
The question is whether you can say why.)*

**(g)** In two or three sentences: a colleague shows you a figure of the
"top 20 most important descriptors" from a model like this. What do you now
believe about that figure, and what would you ask them for?

## Task 4 — Where is the wall?

**Required reading before this task:** *"Don't Look Back in Error"*
(OpenADMET, 2026) — the section on **activity cliffs** and the
**conclusions** section. Linked on Canvas; archived PDF there too.
DOI: 10.5281/zenodo.21786098.

**(a) Compute the noise floor.** The labels have uncertainties (Task 1b). If
your model were *perfect* — if it predicted the true underlying value for
every compound exactly — it would still not score zero, because the labels it
is scored against are themselves measurements with error.

For normally distributed errors, the expected absolute error of a perfect
model is **√(2/π) × SE**. Averaged over the test set, this gives the best MAE
any model could achieve.

> **Use the mean `pEC50_std.error` of Analog Set 2.** This definition is
> pinned deliberately: you could reasonably compute this from the training
> set instead, or use the median rather than the mean, and the four
> combinations differ by more than 50%. That is itself worth noticing — but
> for the Canvas field, use the mean over Analog Set 2.

> **Canvas:** the noise floor; and the ratio of the rank-1 published MAE
> (0.406) to it.

**(b)** You should now have a striking number. The best model is
several times worse than the measurement error allows. **So the thing
stopping everyone is not the quality of the experiments.** What is it?

Find the answer in the data, not from the reading. Two cheap comparisons will
get you most of the way:

- Compare the **distribution of pEC50 values** in Analog Set 2 against the
  training set. Are they drawn from the same kind of population?
- For each Analog Set 2 compound, compute its **maximum Tanimoto similarity
  to any training compound**. What fraction are close to something the model
  has already seen?

Then connect what you found to the activity-cliff section of the reading.
Write a paragraph. Compare it to the guess you wrote in Task 2(e).

**(c) A bad regressor can still be a useful tool.** Take your predictions and
use them to *rank* compounds for a yes/no question instead: is this compound
active at all (pEC50 > 5)? Compute the ROC-AUC of that ranking.

Do this **with the Task 1(c) baseline model's predictions**, so that
everyone's number is the same one. Then do it again with your own Task 2
model and report both — a better regressor is also a better triage tool, and
how much better is worth seeing.

> **Canvas:** the triage AUC **of the Task 1 baseline**; and how many Analog
> Set 2 compounds are above pEC50 > 5.

Compare your AUC to the 0.90–0.96 the top-tier entries report for this same
task. Then answer: **your regression model is mediocre. Is the model useful?**
Useful for what, specifically, and useless for what?

**(d) A short one on a different property.** A 2025 solubility model,
**fastsolv**, is described in a paper titled *"Data-driven organic solubility
prediction at the limit of aleatoric uncertainty"* (Attia et al., *Nature
Communications*, 2025). Their claim is that their model has essentially
**reached the noise floor of its training data** — so the way to improve
solubility prediction further is to make better measurements, not better
models.

You have just computed the same quantity for PXR and found the field sitting
**several times above** its noise floor.

Two fields, two very different diagnoses. In a short paragraph: what would
have to be true of a dataset for a model to reach its noise floor, and which
of the things you found in 4(b) explains why PXR has not? What should each
field spend its next five years of effort on?

**(e) The decision question.** You have a model with MAE around 0.5 on a log
scale — a typical prediction is off by a factor of about three in
concentration. Name **one real decision you would make using it**, and **one
you would refuse to make**. Be specific about both.

## Reflection *(both courses — your own words, no agent)*

Do not have the agent write this, and do not have it edit your draft. One to
two pages, graded on the thinking, not the length.

1. A2 showed you a method that was secretly measuring something else. A3
   showed you a model whose explanation of itself was mostly unstable. Which
   of these would you be less likely to catch in your own work?
2. In Task 2(e) you guessed why you were short of the top tier. Were you
   right? If you were wrong, what would have led you to the right answer
   sooner?
3. The experimental data here is good enough to support a much better model
   than anyone has built. Three hundred and fifty teams tried. What does that
   tell you about where the remaining effort in ADMET prediction should go —
   better algorithms, or something else?
4. You scored yourself in this assignment, holding the answer key the whole
   time. Describe one moment where you had to make a choice about how to use
   it. (If there genuinely wasn't one, say that.)

## What to submit

**Mark the start of each task in the session.** Before your first prompt for
each task, type a line on its own containing just the task name in capitals:

```
=== TASK 2 ===
```

Nothing else — do not paste the task text or this handout into the agent.
These markers are how we navigate your transcript. They matter particularly
in this assignment because **Task 2(e) asks you to commit to a guess before
Task 4 tests it**, and the markers are what show the guess came first.

1. **Your agent session share link(s)**, covering all your work.
2. **Your notebook** (`.ipynb`), with outputs saved. The agent can write this.
3. **Your agent's project instructions** (`CLAUDE.md` or equivalent),
   containing the no-answer-key rule in your own words.
4. **The Canvas quiz**, with the numeric answers called out above. **You get
   two attempts, and no feedback in between** — the quiz will not tell you
   whether an answer was right, and scores are released only after every
   section's deadline has passed. There is nothing to learn from opening it
   early; take it once your work is finished and your report is written.
5. **A short written report** (Markdown or PDF), in your own words,
   containing:
   - your Task 2(e) guess, as you first wrote it;
   - your Stage 1 cross-validation table from Task 2(c), with the model you
     froze marked;
   - this results table:

     | Model | MAE on Analog Set 2 | Rank | Tier |
     |---|---|---|---|
     | Tutorial baseline (Task 1) | | | |
     | Descriptors + Morgan, stock settings (Task 2a) | | | |
     | Your frozen model (Task 2d) | | | |

     Ranks and tiers are looked up in `activity_leaderboard.csv`, not
     estimated.

   - your answers to the written parts of Tasks 2–4, and the bonus if you
     attempted it;
   - your Reflection.

Submit all of it on Canvas.

## Rules for this assignment

**The answer key is public, and you will be holding it. Read this section.**

Because the competition is closed, you download Analog Set 2's true values and
score yourself. This is unusual and it is deliberate — being trusted with the
answers is part of the exercise.

- **Do not use the Analog Set 2 labels in training.** Not as a target, not as
  a validation set, not for early stopping, not for choosing between models,
  not for picking hyperparameters. Use them **once**, at the end, to score a
  model that was already finished.
- **This applies to your agent as well as to you, and telling it (and making sure it follows instructions) is your
  job.** Before you start, write the rule into your agent's project
  instructions — a `CLAUDE.md` in your working folder — in your own words,
  and **submit that file with your work.** An agent that has the answers in
  its context will use them to help you, because helping you is what it does.
  It will not infer the restriction from this handout, which it has not read.
  Managing that is your job.
- **Using the key in training or model selection is an academic-integrity
  violation** and will be treated as one.
- **You will sign for it.** The Canvas quiz ends with a question that has two
  answers. You pick one:

  > *I did not use the Analog Set 2 labels in training or model selection.*
  >
  > *I cannot make that statement.* Something in my workflow may have used
  > the Analog Set 2 labels before my final model was frozen, and I have
  > described what happened in my report.

  **The second answer is not a confession, and it is not scored as one.** It
  is there because things do go wrong — your agent reads the key, you score a
  model mid-development, you genuinely are not sure — and we would far rather
  know. Pick it, write what happened in your report, and you are graded on
  everything you could still legitimately do. The violation is using the
  answers and *not* saying so.

Two things are worth knowing, and we would rather you knew them:

1. **A leak is visible from the outside.** A model that has seen the answers
   scores far better than the best entry published on this
   set. Submissions that beat the record, or that score better on the
   test set than on the student's own validation, are checked against the
   prompt log.
2. **The subtle version is not even worth doing.** We measured it: choosing
   your hyperparameters against the answer key, rather than by honest
   cross-validation, improves your MAE by about 0.013 — a change you could
   not distinguish from luck. Honest cross-validation already finds nearly
   the best settings available. **In this assignment, the honest path is also
   the efficient one.**

Other rules:

- The course AI policy applies: your prompts and your reasoning must be your
  own. Task 2(e) and the Reflection are written without the agent, and all
  agent usage must be disclosed.
- Use the agent freely for code, plots and tables. Use it to check your
  reasoning *after* you have done the reasoning, and to explain things you
  don't understand.
- Every number in your report should be one you can point to in your notebook.
- **This dataset is public and heavily written about**, including 100 model
  reports from the original competition. You may read them, as they may well be interesting,
  **but cite anything you use**, and do not copy a
  published number as if it were your result. Most of the grade is your
  reasoning.
- Discuss approaches with classmates if you like, but do not share prompts,
  code or written answers.
- If a result surprises you, say so, and say what you think is going on.
