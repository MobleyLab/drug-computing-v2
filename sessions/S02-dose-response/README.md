# S2 (Wed Jan 6): Prompting and working with data

Dose-response data from a **PXR reporter assay** (luminescence readout),
published by OpenADMET and Octant alongside their blog post
[octant-pxr-htchem-blogpost](https://github.com/OpenADMET/octant-pxr-htchem-blogpost).
The same assay comes back in A3.

The source repository states no licence ("data belong to OpenADMET/Octant"),
so **we don't copy the data here.** Download it with:

```bash
python fetch_pxr_drc.py
```

This puts three files in `data/`, taken from a fixed commit of the source
repository and checked against checksums:

| File | What it is |
|---|---|
| `OPA_PXR-046.tsv` | A screen of a crude compound library: one well per concentration, no replicates |
| `OPA_PXR-032.tsv` | Pure reference compounds, run 1 |
| `OPA_PXR-036.tsv` | Pure reference compounds, run 2 (a repeat of run 1, so the two give replicates) |

Each row is one well. The columns you'll need: `molecule_name`, `chem_m`
(concentration, in **molar**), `compound_class` (controls vs. test
compounds), `luci` (raw luminescence) and `luci_norm` (normalized signal).

Your agent can run the script for you; ask it to.

Data: OpenADMET / Octant. Please cite the source repository if you reuse them.
