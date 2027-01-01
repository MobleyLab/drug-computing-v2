# S8 (Mon Feb 1): Clustering, diversity, shape and pharmacophores

A small compound library and a query molecule, for the in-class exercise on
clustering a ranked list and choosing a set to test.

| File | What it is |
|---|---|
| `library.smi` | 2,106 compounds, SMILES + ZINC id, space-separated, one per line |
| `query_adenosine.smi` | The query: adenosine (ZINC 3830178), same format |
| `helpers.py` | Two small functions, for the two things that fail silently. See below |
| `make_library.py` | How `library.smi` was built, for the record. You don't need to run it |

## Where the library comes from

The first tranche of the **ZINC lead-like, in-stock** set as of February 2022,
taken from [`CAAA.smi`](https://github.com/MobleyLab/drug-computing/blob/master/uci-pharmsci/lectures/library_searching/CAAA.smi)
in the previous edition of this course. Every compound has molecular weight
between 250 and 299, so size is held roughly constant and what separates them
is scaffold rather than bulk.

**It has been de-duplicated, and that matters.** ZINC sells each stereoisomer
as its own catalog entry, so 63% of the raw tranche (2,206 of 3,511 entries, in
802 groups) are stereoisomers of something else in the same file. The
fingerprints we use here ignore stereochemistry, so those entries are
*indistinguishable* to the search — which would make the clustering exercise
meaningless. `make_library.py` collapses each group to one representative,
keyed on the canonical SMILES with stereochemistry stripped: 3,511 → 2,107.

The query, adenosine, is one of those 2,107 and is held out into its own file,
leaving 2,106 in the library. That is deliberate: if the query sat in the
library, your search would return it against itself at a similarity of 1.000,
and whether that self-match showed up in your results would depend on which
tool you used.

## What to compute with

Use **ECFP4** — Morgan fingerprints, radius 2, 2048 bits — and **Tanimoto**
similarity. We're naming these because every number in the exercise depends on
them: MACCS keys or a path-based fingerprint would give you a different, and
not wrong, set of answers, and then nobody in the room could compare results.

**A cutoff of 0.6 means a Tanimoto similarity of 0.6.** This matters more than
it sounds, because RDKit's Butina clustering wants a *distance* threshold, so a
similarity cutoff of 0.6 is `distThresh=0.4`:

```python
from rdkit.ML.Cluster import Butina
clusters = Butina.ClusterData(dists, n, 1.0 - sim_cutoff, isDistData=True)
```

Get that backwards and the code runs perfectly happily and gives you plausible
numbers that mean something else.

One more trap in the same function: `ClusterData` expects the distances as a
*flat lower-triangle list*, ordered (1,0), (2,0), (2,1), (3,0) and so on. Hand
it a square matrix, or flatten one in the wrong order, and it will not complain
— it will just return nonsense, and there is no way to see that in the output.

So that one is done for you, along with drawing grids:

```python
from helpers import distance_matrix, grid_image
```

Everything else — loading the file, building fingerprints, ranking, calling
the clustering — is yours to write. It is short, and deciding what a cutoff
*means* is most of the point of today.

## Two things that will trip you up

**Your cluster counts will not exactly match your neighbour's, and that's fine.**
Two separate reasons, both real:

*Ties at the cut.* If you're asked for "the top 200", the 200th and 201st
compounds have identical similarity to the query (0.2542…) — four compounds
share that value and only 197 are strictly above it. Which ones land inside
your 200 depends on how your sort breaks ties.

*Butina depends on the order you feed it.* The algorithm repeatedly takes the
compound with the most neighbours, and when several are tied on that count, the
winner is whichever came first in your list. So the **same** 200 compounds in a
different order can give a different number of clusters. We've seen 80 and 81
from identical sets of compounds.

Neither is a mistake. Both are worth knowing: a cutoff on a ranked list is
rarely as sharp as it looks, and "how many clusters are there" turns out to
depend on things you'd never think to write down.

**The diverse pick is random unless you seed it.** `MaxMinPicker` starts from a
random compound, so you get a different twenty every run. Pass a fixed `seed=`
if you want to be able to compare with anyone else.

**The cutoff is a dial, not a fact.** Clustering the top 200 gives you about
176 clusters at a similarity cutoff of 0.8 and about 80 at 0.6. Neither is the
"right" answer, and nothing in the data tells you which to pick. (If your
numbers are in that region, you're doing it right. If you get 1 cluster at 0.8,
re-read the note about `distThresh` above.)

## Licensing

ZINC compound identifiers and SMILES, redistributed here as they already are in
the previous edition of this course. `make_library.py` is ours, CC-BY 4.0 with
the rest of the course code.
