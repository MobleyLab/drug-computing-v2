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
| `provenance/` | How we produced the score file. You don't need it; it's here so the numbers are checkable |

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

## The target

**Adenosine deaminase (ADA)**, an enzyme that acts on adenosine — the same
molecule you met in the Session 8 library search, and part of ATP. The actives
are mostly nucleoside-like. There is a zinc ion in the active site that does
the catalytic work; it's present in the structure we docked against.

The 400 compounds are 93 known actives and 307 decoys. Decoys are compounds
*assumed* inactive because nobody has reported otherwise — worth remembering
when you interpret anything you compute.

## About the receptor

The file DUD-E distributes will not load in standard tools: it's missing the
element column entirely, and the catalytic zinc is labelled in a way that makes
parsers reject it. We've repaired both and shipped the fixed version, so you
can get straight to the analysis.

If you're curious what that involved, `provenance/repair_receptor.py` does it
and says why. It's written for this one file, not as a general-purpose repair.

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
