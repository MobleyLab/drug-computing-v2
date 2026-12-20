# S4 (Wed Jan 13): Customizing your agent

**`ic50_compound_B.csv`** is a second dose-response dataset for the hands-on.
In class, you turn the curve-fitting workflow from S2 into a reusable skill,
then use that skill in a fresh session on this file.

| Column | Meaning |
|---|---|
| `concentration_uM` | Compound concentration, in micromolar (8 concentrations, 3-fold dilutions) |
| `replicate` | Replicate number (1–3) |
| `percent_activity` | Measured activity, as a percentage of the uninhibited control |

The data are **synthetic**: generated for this course from a standard
dose-response model with added noise, so they behave like a real assay
without belonging to anyone. Licence: CC-BY 4.0, like the rest of this
repository.
