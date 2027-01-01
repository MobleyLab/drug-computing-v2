# S9 (Wed Feb 3): Does your virtual screen actually work?

The in-class exercise: take three different ways of ranking the same 400
compounds, and work out whether any of them did better than nothing.

## What's here

| File | What it is |
|---|---|
| `fetch_ada.py` | Downloads the 400 compounds. **Run this first** |
| `ada_docking_scores.csv` | Docking scores we computed for you, one row per compound |
| `ada_crystal_ligand.mol2` | The ligand from the crystal structure — your query for the similarity search |
| `ada_receptor.pdb` | The protein, repaired and ready to use (see below) |
| `ada_box.txt` | The docking box we used, for reference |
| `helpers.py` | Loading, fingerprints, and correct AUC / enrichment-factor / curve functions. See below |
| `provenance/` | How we produced the score file — including what the docking cost, which you'll want for the last question |

## Step 0: get the compounds

```bash
python fetch_ada.py
```

About a second. This writes `dude_ada/ada_compounds.csv` with the SMILES, the
compound id and whether each one is a known active.

We can't ship the compounds themselves. They come from
[DUD-E](https://dude.docking.org/targets/ada/), whose decoys are drawn from
ZINC, and redistributing those in bulk isn't ours to do — so you download them
from the source. The docking scores *are* ours, which is why those ship.

**Join the two files on the `id` column.** The score file lists exactly the 400
compounds `fetch_ada.py` gives you, so every compound has a score and every
score has a compound. If that isn't true when you check it, something has gone
wrong and it's worth stopping to find out what.

**The `smiles` column in the score file is blank for the decoys**, for the
licensing reason above. Take SMILES from `ada_compounds.csv` instead.

## What to compute with

So that everyone's numbers are comparable, use **ECFP4** — Morgan
fingerprints, radius 2, 2048 bits — with **Tanimoto** similarity. The choice
matters: MACCS keys give a noticeably different headline number on this data,
and it isn't wrong, it's just a different question.

`helpers.py` has all of that already, plus AUC, enrichment factor and the
accumulation curve:

```python
from helpers import load, tanimoto_to_query, auc, ef_at, enrichment_curve

rows = load()                        # 400 compounds, scores joined on id
labels = [r["is_active"] for r in rows]
```

`auc` and `ef_at` want scores where **higher means "predicted more active"**.
If what you are ranking by runs the other way, negate it — which means you have
to decide which way it runs. Nothing in `helpers.py` decides that for you, and
nothing in it tells you whether a ranking worked. That is the exercise.

**Rank the null by heavy-atom count, largest first.** Rank it the other way and
you are asking a different question and will draw the opposite conclusion from
the same data, so settle this before you compute anything.

**"The enrichment plot"** is used loosely. We mean the accumulation curve:
fraction of known actives found, against fraction of the library screened. A
ROC curve is a close relative and worth drawing too, but they are different
plots.

Enrichment factor has a ceiling. With 93 actives in 400 compounds, the best
possible EF at the top 10% is 400/93 = **4.30** — reached when every one of the
top 40 is an active. If you compute exactly that, you have not made an
arithmetic error.

## The target

**Adenosine deaminase (ADA)**, an enzyme that acts on adenosine — the same
molecule you met in the Session 8 library search, and part of ATP. The actives
are mostly nucleoside-like. There is a zinc ion in the active site that does
the catalytic work; it's present in the structure we docked against.

The 400 compounds are 93 known actives and 307 decoys. Decoys are compounds
*assumed* inactive because nobody has reported otherwise — worth remembering
when you interpret anything you compute.

**The query is one of the 400.** The crystal ligand is itself a known active
and appears in the set as compound `149191`. We've left it there on purpose.
Decide for yourself whether to keep it in your rankings, and have a reason —
"the thing I searched for is in the database I searched" is a situation that
arises constantly in real work, and it is one of the easiest ways to make a
method look better than it is.

Incidentally, the crystal ligand is **not** a nucleoside, even though most of
the actives are. It's worth looking at it before you assume what a good hit
should look like.

## About the receptor

The file DUD-E distributes will not load in standard tools: it's missing the
element column entirely, and the catalytic zinc is labelled in a way that makes
parsers reject it. We've repaired both and shipped the fixed version, so you
can get straight to the analysis.

If you're curious what that involved, `provenance/repair_receptor.py` does it
and says why. It's written for this one file, not as a general-purpose repair.

## Two warnings

**The hit rate in the top 10% is the same whichever way you sort the docking
scores.** That is a genuine quirk of this particular dataset, not a bug in your
code — the best-scoring 40 and the worst-scoring 40 happen to contain the same
number of actives. If you spot it and start debugging, you'll lose ten minutes
you don't have. It is also a useful thing to have seen: a single summary number
can be completely blind to a ranking that has been turned upside down.

**If a result surprises you, check it a second way and then believe it.**
Re-derive it by a different route, or test your code on a case where you know
the answer. What you should not do is keep adjusting things until the number
looks the way you expected — that is how people talk themselves out of correct
results, and this exercise is partly about noticing the temptation.

## A note on reproducibility

Vina is stochastic: dock the same molecule twice without fixing the random seed
and you get slightly different numbers. Ours were produced with a fixed seed,
recorded in `provenance/`. This matters more than it sounds — if two people get
different answers from "the same" calculation, you want to know whether that's
the method or a mistake.

## Credit

DUD-E: Mysinger, Carchia, Irwin & Shoichet, *J. Med. Chem.* **2012**, 55,
6582–6594. Docking with AutoDock Vina. The scores and the repaired receptor are
ours (CC-BY 4.0 with the rest of the course material).
