# In-class session materials

Data for the hands-on part of each class session, one folder per session
(`S02-dose-response/`, `S04-skills/`, …). Numbers match the course schedule
on Canvas.

**What's here is data and starter material only, never worked answers.**
Slides are posted on Canvas after each session, not here.

## Licensing: ship it, or fetch it

We ship a file here only when we're allowed to redistribute it. Otherwise
the folder has a small script that downloads it from the original source,
pinned to a fixed version and checked against a checksum, so everyone gets
identical data.

| Session | Data | Licence | Here as |
|---|---|---|---|
| S2 (Wed Jan 6) | PXR reporter-assay dose-response curves, from [OpenADMET/octant-pxr-htchem-blogpost](https://github.com/OpenADMET/octant-pxr-htchem-blogpost) | No licence stated ("data belong to OpenADMET/Octant") | **Fetch script** |
| S4 (Wed Jan 13) | `ic50_compound_B.csv`, a synthetic dose-response curve made for this course | Ours (CC-BY 4.0) | **File** |
| S5 (Wed Jan 20) | No file: the three drugs are named in the in-class prompt | — | — |
| S8 (Mon Feb 1) | A de-duplicated tranche of the ZINC lead-like in-stock set, plus adenosine as the query | ZINC identifiers and SMILES, already redistributed in the previous edition of this course | **Files** |
| S9 (Wed Feb 3) | DUD-E target `ada`, plus the docking scores we computed | Compounds: DUD-E decoys come from ZINC, which can't be redistributed. Scores and repaired receptor: ours (CC-BY 4.0) | **Both**: [`fetch_ada.py`](S09-enrichment/fetch_ada.py) for the compounds, score file shipped |

Later sessions are added as their hands-on data is settled.
