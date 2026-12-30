# S8 (Mon Feb 1): Clustering, diversity, shape and pharmacophores

A small compound library and a query molecule, for the in-class exercise on
clustering a ranked list and choosing a set to test.

| File | What it is |
|---|---|
| `library.smi` | 2,106 compounds, SMILES + ZINC id, space-separated, one per line |
| `query_adenosine.smi` | The query: adenosine (ZINC 3830178), same format |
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

## Two things that will trip you up

**Ties at the cut.** If you are asked for "the top 200", be aware that the
200th and 201st compounds have *identical* similarity to the query
(0.2542…) — in fact four compounds share that value and only 197 are strictly
above it. Which ones land inside your 200 depends on how your sort breaks ties,
so your cluster counts may differ by a few from your neighbour's. This is not a
mistake on anyone's part. It is worth knowing that a cutoff on a ranked list is
rarely as sharp as it looks.

**The cutoff is a dial, not a fact.** Clustering the top 200 gives you 176
clusters at a similarity cutoff of 0.8 and 45 at 0.5. Neither is the "right"
answer, and nothing in the data tells you which to pick.

## Licensing

ZINC compound identifiers and SMILES, redistributed here as they already are in
the previous edition of this course. `make_library.py` is ours, CC-BY 4.0 with
the rest of the course code.
