# A4: Do you know the answer, and how precisely? (molecular simulation)

Assignment A4 for PharmSci 275 (graduate section). Students run molecular
dynamics simulations on the cloud platform and learn to judge the results:
why the usual error bar is too small for correlated simulation data, why a
precise answer can still disagree with experiment, and why a simulation that
looks stable may simply not have run long enough.

- **Part 1:** the density of liquid octanol (four replicas) and DMSO, with
  three error bars compared against the spread between replicas, and
  against experiment.
- **Part 2:** T4 lysozyme L99A with toluene bound (PDB 4W53). Students build
  the system, run short replicas from a supplied equilibrated system, and
  analyse three supplied 1 ns simulations.

Released on the day of the simulation session (S14, Feb 24). Students need a
cloud session connected to a GitHub repository, as in A2, and about 3.5
hours of unattended computing.

## Contents

| File | What it is |
|---|---|
| [`handout.md`](handout.md) | The assignment handout: background, tasks, submission instructions |
| [`make_movie.py`](make_movie.py) | Writes an interactive 3D movie (one HTML page, using 3Dmol.js) of a protein or liquid trajectory. An example script written by an AI agent and tested on the supplied trajectories |
| `data/protein_equilibrated/` | The prepared, equilibrated T4L L99A–toluene system to start Task 9 from |
| `data/protein_replicas/` | Three 1 ns simulations of that system (protein and toluene only) for Task 10 |

### `data/protein_equilibrated/`

| File | What it is |
|---|---|
| `system_hmr.xml` | OpenMM `System`: about 36,600 atoms, with heavier hydrogens for a 4 fs time step. No barostat included, so it runs at constant volume (NVT); Task 9 uses it as supplied |
| `equil_state.xml` | OpenMM `State` after minimization and 300 ps of equilibration at 300 K (positions, velocities, box) |
| `equil.pdb` | The same structure as a PDB file; use it as the topology |

### `data/protein_replicas/`

| File | What it is |
|---|---|
| `prot_lig.pdb` | Topology for the trajectories (protein and toluene; no water or ions) |
| `rep1/traj.dcd`, `rep2/traj.dcd`, `rep3/traj.dcd` | Three 1 ns trajectories, one frame every 10 ps (100 frames each) |

**Frames are 10 ps apart.** The time stamps stored inside the DCD files say
1 ps per frame; they are wrong. Use 10 ps per frame (`t.time` from mdtraj will
show 0–99 ps; multiply by 10).

```python
import mdtraj as md
t = md.load("data/protein_replicas/rep1/traj.dcd", top="data/protein_replicas/prot_lig.pdb")
```

## How the supplied data were made

- **Structure:** PDB [4W53](https://www.rcsb.org/structure/4W53) (T4
  lysozyme L99A with toluene; Merski, M. et al. *Proc. Natl. Acad. Sci.
  USA* **112**, 5039–5044 (2015),
  [doi:10.1073/pnas.1500806112](https://doi.org/10.1073/pnas.1500806112)).
  Protein prepared with PDBFixer (missing atoms, hydrogens at pH 7); other
  heteroatoms and crystal waters removed.
- **Force fields:** Amber ff14SB for the protein, TIP3P water, OpenFF Sage
  2.3.0 for toluene; 1.0 nm of water padding and 0.15 M NaCl.
- **Simulation:** OpenMM 8.6.1. Minimization, 100 ps at constant volume and
  200 ps at constant pressure (300 K, 1 atm), then three 1 ns runs at
  constant pressure from that same state with random seeds 101–103: 4 fs
  time step with heavier hydrogens (1.5 amu), Langevin thermostat (1/ps).
- **Trajectories** are saved without wrapping molecules back into the
  periodic box, so the protein and toluene stay whole.

These were produced by an AI agent working on the course's cloud platform,
on the same kind of machine students use, and checked by the course staff.
