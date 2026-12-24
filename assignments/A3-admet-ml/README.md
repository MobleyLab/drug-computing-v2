# A3: The model is not the limit

Assignment A3 for PharmSci 175/275. Students build an ADMET model on a real
blind-challenge dataset — PXR activation, the receptor whose induction of
CYP3A4 drives a large class of drug–drug interactions — score it against the
100 published entries from the 2026 OpenADMET challenge, and then find out
what is actually stopping them. The answer is not the model. Along the way
they ask the model which descriptors matter, get a confident ranking, and
watch most of it fail under three different tests.

Released on the ADMET session (S12, Feb 17), after the splits and leakage
sessions (S10, S11) that the assignment leans on.

- **175 and 275:** Tasks 1–4, plus the Reflection.
- **Optional bonus**, open to both and graded as extra credit:
  [`bonus-task5.md`](bonus-task5.md).
- **275 is due a week earlier than 175.** That is deliberate, not a typo.

Part of the grade is a Canvas quiz of computed numbers with exact answers.

## Contents

| File | What it is |
|---|---|
| [`handout.md`](handout.md) | The assignment handout: background, tasks, submission instructions |
| [`bonus-task5.md`](bonus-task5.md) | Optional bonus: does the random/scaffold split gap survive its own error bars? |
| [`scripts/fetch_pxr_data.py`](scripts/) | Downloads the four challenge CSVs at a pinned dataset revision, checks every checksum, writes `PROVENANCE.txt` |
| [`scripts/requirements.txt`](scripts/) | The environment, with the version-critical packages pinned exactly |
| [`scripts/environment.yml`](scripts/) | Conda fallback: Python and pip only, then install from `requirements.txt` |
| [`scripts/check_setup.py`](scripts/) | Verifies environment, data and descriptor pipeline before a student starts |
| [`data/activity_leaderboard.csv`](data/) | All 100 published activity-track entries: rank, username, tier, MAE, Spearman ρ |

## Quick start

```
python3 -m venv venv
venv/bin/pip install -r scripts/requirements.txt
venv/bin/python scripts/fetch_pxr_data.py
venv/bin/python scripts/check_setup.py
```

`check_setup.py` exits 0 when the student is ready to start Task 1(a). It
prints no Canvas answer: every number it reports is already in the handout.

## The versions are pinned, and relaxing them breaks the quiz

**RDKit's descriptor list grows between releases.** RDKit 2024.03 computes
210 descriptors; 2025.09 computes 217, having added `NumAmideBonds`,
`NumAtomStereoCenters`, `NumBridgeheadAtoms`, `NumHeterocycles`,
`NumSpiroAtoms`, `NumUnspecifiedAtomStereoCenters` and `Phi`. The handout's
"217 descriptors" and "205 columns after `clean_descriptors()`" are 2025.09's
numbers. Running the same pipeline under 2024.03.5 was measured, not guessed:
4,139 x 210 raw, **4,139 x 198** after `clean_descriptors()`. A student there
gets seven fewer columns, a different model and a different MAE, with nothing
on screen to say so. `check_setup.py` checks the
descriptor count for exactly this reason, and reports it as a problem rather
than a note.

scikit-learn and LightGBM are pinned on the same logic: they change the
fitted model, and the Canvas fields are exact numbers.

**The conda-forge route does not solve, as of 2026-12-08.** `rdkit
2025.09.3` requires `libboost >=1.86,<1.87`; `lightgbm 4.7.0` requires
`libboost >=1.90,<1.91`. Conda refuses the pair, and the only ways out are
relaxing a pin that changes the graded numbers or dropping to an older RDKit
that changes them more. **The pip wheels have no such conflict**, so
`environment.yml` installs Python and pip only and hands off to
`requirements.txt`. If conda-forge later ships a compatible pair, this file
can go back to being a real environment — check the solve before changing it.

**`clean_descriptors()` returns a tuple**, `(cleaned_frame, kept_indices)`,
not a frame. An agent that writes `X = clean_descriptors(X)` gets a tuple and
an error several lines later. The handout says so in Task 1(c).

## Data sources

### Challenge data — fetched by `scripts/fetch_pxr_data.py`

The **OpenADMET PXR blind challenge** training and test sets.

- **Source:**
  <https://huggingface.co/datasets/openadmet/pxr-challenge-train-test>
- **Licence: CC BY 4.0**, so unlike A2's DUD-E set we *could* ship these
  files. We fetch them instead for a different reason: this assignment's
  answers are exact numbers, and they were measured against one specific
  upload. The script **pins the dataset commit**
  (`063e7238…`, 2026-09-28) and checks the SHA-256 of all four files, so a
  student who gets a different file is told immediately rather than finding
  out through a wrong Canvas answer.
- **What it writes** into `data/`:

```
pxr-challenge_TRAIN.csv                   4,139 training compounds, with pEC50
                                          standard errors and CIs
pxr-challenge_TEST_PHASE_1_UNBLINDED.csv    253  "Analog Set 1"; students may train on it
pxr-challenge_TEST_PHASE_2_UNBLINDED.csv    260  "Analog Set 2"; the scored set
pxr-challenge_TEST_BLINDED.csv              513  both sets as entrants first saw them
PROVENANCE.txt                            revision, date, checksums
```

**Two properties of these files the assignment uses.** Neither is a defect.

- **TRAIN and the test files order their columns differently**, and TRAIN
  carries two columns the test files lack (`OCNT_ID`, `source`) while the
  test files carry one TRAIN lacks (`phase`). Code that addresses columns by
  position silently reads the wrong data. The handout says to select by name.
- **The pEC50 uncertainty column is named `pEC50_std.error
  (-log10(molarity))`** — the unit is inside the column name. Anything that
  guesses `pEC50_std.error` raises a `KeyError`. Task 1(b) spells it out.

### `data/activity_leaderboard.csv` — ships with this repository

The final standings of all 100 published activity-track entries.

- **Source:** Swain, J.; Castellanos, M.; MacDermott-Opeskin, H. *"It's the
  End of the PXR Challenge as We Know It (and I feel fine)"*, OpenADMET,
  3 July 2026.
  [doi:10.5281/zenodo.21786098](https://doi.org/10.5281/zenodo.21786098)
  (concept DOI; served record 21786099).
- **Licence: CC BY 4.0**, so redistribution with attribution is permitted.
  The file carries its own provenance header.
- **Columns:** `rank, username, tier, mae, mae_err, spearman, spearman_err`.

**Why the whole table and not a few anchor rows.** The handout originally
quoted four published scores and asked students to place themselves between
them. Checking that against the real table showed it produced a *confident,
flattering, wrong* answer — off by scores of places, and in the direction
that makes a student feel good about a mediocre model. The four anchors were
three outliers and a dummy predictor, while the real distribution has a
median of 0.460 with 97 of 100 entries between 0.40 and 0.60: almost the
whole field sits inside a 0.2-wide band that the anchors did not sample.
Shipping the table turns a guess into a lookup. The Background section now
also tells students in as many words not to interpolate.

## Compute

Nothing here needs unattended compute, unlike A2. The slowest step is the
cross-validation in Task 2(c) — a few minutes — and the descriptor pass is
about 30 seconds for the full training set. Budget **6–8 hours** of student
time, most of it in Tasks 1 and 2.

The handout warns students off tabular foundation models (TabPFN, TabICL)
until they have a working pipeline: 10–20 minutes per fit on a laptop CPU,
and one of them refuses to run on CPU at this size without an override.

## A note for whoever maintains this

The load-bearing design decisions, each of which came from a measured
failure in a dry run or an agent-in-the-loop run:

- **Task 1(c) pins the NaN handling.** RDKit fails to assign Gasteiger
  charges to exactly one training compound, leaving NaN in 12 of its 217
  descriptors. Four defensible handlings span 0.5639–0.5784 MAE, and the
  Canvas field claims agreement to four decimal places. Dropping the 12
  columns was chosen over LightGBM's native NaN handling because Ridge and
  SVR reject NaN outright, which would have put an unrecorded second choice
  inside Task 2(c)'s model comparison. With the pin, the baseline is genuinely
  deterministic: standard deviation 0.0000 over eight seeds.
- **Task 2(c) is two ordered stages** — choose by cross-validation, write the
  choice down, *then* score — because the draft asked students to build a
  scored ensemble table one line before asking them to pick a final model. An
  agent walks into that by default. The callout says so, and reports that the
  answer-key pick beat the honest pick by only about 0.005 MAE.
- **Task 3 pins the importance method** (split-count) and the bootstrap
  definition (20 resamples against the full-data fit), because "bootstrap
  stability" has two reasonable readings, and the two give answers nearly a
  descriptor apart — more than the Canvas tolerance.
- **Task 5 is an optional bonus, not a 275 requirement**, and it asks for the
  fold-to-fold standard deviation *before* it asks about the split gap. That
  order is the task: a student who reports the gap without having measured
  the scatter it has to clear will read it as a finding, which is the wrong
  lesson.

Softening any of these removes the lesson it carries.

**The exact cheat threshold is not in the handout.** The Rules state the
principle — submissions beating the published world record, or beating the
student's own validation, get checked — without naming the number, so it is
not a target to aim just above.

Answers, the measured results, the 19 Canvas field values and the grading
rubric live in the **private** instructor repository,
`MobleyLab/drug-computing-v2-instructor`, under the matching folder name —
never here.

## Licence

Written material CC BY 4.0 ([`LICENSE`](../../LICENSE)); code MIT
([`LICENSE_code`](../../LICENSE_code)). The challenge data and the
leaderboard table are CC BY 4.0 from their own sources, cited above.
