# A2: Is this result as good as it looks?

Assignment A2 for PharmSci 175/275. Students benchmark a virtual screen
against two sets whose non-binders were chosen in completely different ways —
one experimental, one computational — and find out that the number a
benchmark reports depends as much on how the benchmark was built as on how
well the method works. Along the way they put confidence intervals on their
AUCs — including a *paired* interval on the difference between two numbers
measured on the same compounds — discover a descriptor nobody chose driving
the docking ranking, and commit to a threshold before seeing a result.

Released on the day of the docking and scoring session (S9, Feb 3), after
fingerprints and similarity (S7) and clustering and diversity (S8). It is
the sequel to
[A1](../A1-molecules-representations/), and reuses A1's search pool for
comparison, so students should have A1 finished before starting.

- **175:** Tasks 1–4, plus the Reflection.
- **275:** Tasks 1–5, plus the Reflection.

## Contents

| File | What it is |
|---|---|
| [`handout.md`](handout.md) | The assignment handout: background, tasks, submission instructions |
| [`scripts/fetch_dude.py`](scripts/) | Downloads a DUD-E target and writes the exact seeded subset the assignment uses, plus the receptor, the crystal ligand and a provenance file |

## There is no `data/` folder here, and that is deliberate

Unlike A1, **the compounds are not shipped.** Students retrieve both sets
themselves in Task 1. There are two reasons, and the assignment turns on
both:

1. **Where a benchmark's negatives come from is the subject of the
   assignment.** A student who has pulled the CACHE table and read what the
   non-binders are — compounds somebody's model predicted would bind, which
   then failed in a binding assay — has already met the idea the rest of the
   assignment develops. Handing over a prepared CSV would skip it.
2. **One of the two sets cannot be redistributed** (below). Working out which
   one, and why, is a fair question for a student to ask their agent.

## Data sources

### CACHE Mac1 — retrieved by the student, in Task 1(a)

Compounds nominated by participating groups in the **CACHE** challenge
against the SARS-CoV-2 **Mac1** macrodomain (nsp3), each then purchased or
synthesized and tested by **surface plasmon resonance**. Both the confirmed
binders and the compounds that were tested and did not bind.

- **Source:** the SGC hit-confirmation portal,
  <https://public.thesgc.org/hitconfirmation/spr.php>, target
  `nsp3_SARS2`. The page is a DataTables front end over a POST form, so an
  agent can query it directly.
- **Licence: CC BY 4.0**, confirmed in writing by Matthieu Schapira
  (2026-11-23). The SPR page itself carries no licence text, only an
  attribution sentence; the CACHE site's footer applies CC BY 4.0. We could
  therefore mirror the table and choose not to, for reason 1 above.
- **The portal is the only source for the `Hit Category` column.** The
  official CACHE challenge data package for this target does not carry it and
  reports different confirmed-hit counts on different criteria. A student who
  substitutes the package for the portal will get a different answer and no
  warning.

**Two properties of this table that the assignment uses, and students should
expect to meet.** Neither is a defect in the data; both are what real assay
records look like.

- The raw table has **many more rows than compounds** — the same compound
  appears at more than one stage, and **repeat runs do not always agree.**
  How a student collapses the duplicates moves the active count by more than
  a factor of two. Task 1(a) requires them to state and defend their rule.
- **The page's column layout changes.** It gained two columns during
  development of this assignment, which silently broke code that addressed
  columns by position. The handout tells students to locate columns by header
  name and to sanity-check the compound count; if a student reports a
  nonsense count, this is the first thing to check.

### DUD-E CDK2 — fetched by `scripts/fetch_dude.py`, in Task 1(b)

A standard retrospective virtual-screening benchmark: known CDK2 inhibitors
plus **computationally generated decoys**, property-matched to the actives
and topologically dissimilar from them.

- **Source:** <https://dude.docking.org/targets/cdk2>
- **Citation:** Mysinger, M. M.; Carchia, M.; Irwin, J. J.; Shoichet, B. K.
  Directory of Useful Decoys, Enhanced (DUD-E): Better Ligands and Decoys for
  Better Benchmarking. *J. Med. Chem.* **55**, 6582–6594 (2012).
  [doi:10.1021/jm300687e](https://doi.org/10.1021/jm300687e)
- **Why a script and not the data.** DUD-E is free to download, but its
  decoys are drawn from **ZINC**, whose terms forbid redistributing major
  portions without written permission, and the DUD-E site states no
  redistribution terms of its own. This repository is public, so the
  compounds stay out of it. Shipping the script instead gives students a
  prepared, reproducible set without a second retrieval exercise and without
  us redistributing anything.

**What the script produces.** With its defaults — `--target cdk2
--max-actives 100 --n-total 400 --seed 20270203` — it draws **100 actives and
300 decoys** from the source pool of 474 actives and 27,850 decoys, shuffles
them, and writes:

```
dude_set/dude_cdk2_subset.csv    smiles, compound_id, is_active
dude_set/receptor.pdb            as DUD-E ships it
dude_set/crystal_ligand.mol2
dude_set/PROVENANCE.txt          seed, counts, retrieval date, source digests
```

The RNG call order fixes the membership: every student who runs the defaults
gets the same 400 compounds, so their numbers are comparable with each
other's and with the key's.

**The receptor is shipped unrepaired, on purpose.** DUD-E's CDK2
`receptor.pdb` contains a residue that standard preparation tooling refuses.
Diagnosing what it objects to — and how far that residue sits from the
binding site — is part of Task 4(c). Do not "fix" it in the script, and the
script says so in its own docstring.

**Published numbers will disagree with the student's.** The DUD-E CDK2 target
page reports its own AUC for an unnamed docking protocol. It is a different
program and a different preparation, and the handout tells students to
explain the discrepancy rather than assume they erred.

## Compute

Task 4 docks both benchmarks with **AutoDock Vina** and is the one part of
the assignment that cannot be done the night before: budget about **two hours
of unattended compute**, plus the student's own time.

Installation, because the obvious route does not work:

- `pip install vina` **fails** — no wheel, and the source build dies.
- `apt-get install autodock-vina` works in a few seconds; conda also works.
- `pip install meeko` succeeds, but `import meeko` fails until `gemmi` is
  installed separately.

The handout states all three; this note is here so whoever maintains the
assignment does not have to rediscover them.

## A note for whoever maintains this

The assignment's load-bearing traps are deliberate and each has a hint in the
handout sized to be survivable:

- the hits-only filter that defaults on, which would give a set with no
  negatives in it;
- repeat runs disagreeing, and the `Hit Category` definition that follows;
- the score-direction error, which on one of these benchmarks produces a
  **more** plausible-looking result than the correct one;
- Vina skipping a ligand, continuing, and exiting successfully;
- the receptor residue that preparation refuses.

Three softer ones sit beside them, each worth a sentence if a student asks:
the EF ceiling (an EF sitting at its maximum is not a strong result, and the
hint in the Background asks them to compute the ceiling first); the ligand
occupancy and multiple-copy checks in Task 4(b); and the requirement in
Task 4(d) that the interval on ΔAUC be **paired**, since both AUCs come from
the same compounds — an unpaired interval is wider and will let a student
conclude "no difference" where there is one.

Softening any of these removes the lesson it carries. Answers, measured
results and the grading rubric live in the **private** instructor repository,
`MobleyLab/drug-computing-v2-instructor`, under the matching folder name —
never here.

## Licence

Written material CC BY 4.0 ([`LICENSE`](../../LICENSE)); code MIT
([`LICENSE_code`](../../LICENSE_code)). Data retrieved by students are
governed by their own sources' terms, cited above.
