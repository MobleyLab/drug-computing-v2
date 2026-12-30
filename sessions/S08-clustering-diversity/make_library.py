#!/usr/bin/env python
"""Build the S8 in-class library from the ZINC lead-like in-stock tranche.

The raw tranche sells each stereoisomer as its own catalog entry, so 63% of
its entries belong to a stereoisomer set.  ECFP4 without chirality cannot
tell those apart, which (a) hands over A1's stereo trap and (b) makes the
clustering exercise degenerate.  So we collapse each set to one
representative, keyed on the canonical SMILES with stereochemistry removed.

The query molecule (adenosine, ZINC 3830178) is in this tranche.  We write it
out separately and leave it out of the library, so that nobody's similarity
search returns the query against itself at 1.000 -- with sixty students and
sixty agents, some would drop that self-match and some would not, and the
class would not see the same top-12 grid.

Usage:  python make_library.py IN.smi OUT.smi QUERY_OUT.smi
"""

QUERY_ID = "3830178"   # adenosine
import sys
from rdkit import Chem, RDLogger

RDLogger.DisableLog("rdApp.*")


def stereo_free_key(smiles):
    """Canonical SMILES with all stereochemistry stripped, or None if unparsable."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    Chem.RemoveStereochemistry(mol)
    return Chem.MolToSmiles(mol)


def main(inp, outp, query_outp):
    rows = []
    with open(inp) as fh:
        header = fh.readline().split()
        for line in fh:
            parts = line.split()
            if len(parts) >= 2:
                rows.append((parts[0], parts[1]))

    seen, kept, unparsable = {}, [], []
    for smiles, zid in rows:
        key = stereo_free_key(smiles)
        if key is None:
            unparsable.append(zid)
            continue
        if key in seen:
            seen[key].append(zid)
            continue
        seen[key] = [zid]
        kept.append((smiles, zid))

    group_sizes = [len(v) for v in seen.values()]
    multi = [n for n in group_sizes if n > 1]

    query = [(s, z) for s, z in kept if z == QUERY_ID]
    if len(query) != 1:
        raise SystemExit(f"expected query {QUERY_ID} exactly once, found {len(query)}")
    library = [(s, z) for s, z in kept if z != QUERY_ID]

    with open(outp, "w") as fh:
        fh.write(" ".join(header) + "\n")
        for smiles, zid in library:
            fh.write(f"{smiles} {zid}\n")

    with open(query_outp, "w") as fh:
        fh.write(" ".join(header) + "\n")
        fh.write(f"{query[0][0]} {query[0][1]}\n")

    print(f"read          {len(rows)}")
    print(f"unparsable    {len(unparsable)}")
    print(f"kept          {len(kept)}")
    print(f"collapsed     {len(rows) - len(unparsable) - len(kept)}")
    print(f"stereo sets   {len(multi)} groups covering "
          f"{sum(multi)} entries ({100*sum(multi)/len(rows):.0f}% of the tranche)")
    print(f"largest set   {max(group_sizes)}")
    print(f"query         {QUERY_ID} written to {query_outp}")
    print(f"library       {len(library)} (kept, minus the query)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
