# PharmSci 275 — Assignment A4: Do you know the answer, and how precisely?

*Molecular simulation: running it, and knowing when to believe it*

- **Released:** Wed Feb 24 · **Due:** Wed Mar 10, before class (9:00 am)
- **Graded for:** PharmSci 275 only
- **Expected effort:** several hours of your time, plus about **3.5 hours of
  unattended computing** (simulations running in the background). **Start
  the simulations early**; they are the one part you cannot do the night
  before.
- **Required: connect your cloud session to a GitHub repository** before you
  begin, as in A2. Your simulations run for hours, and a session that is not
  connected to a repository loses its files if it ends.

## AI Usage

- Do NOT:
  - paste this handout into your coding agent and ask it to complete the assignment
  - have the coding agent do all of the work for you as if it were you
- Do:
  - Adhere to syllabus AI policy (explicitly note what tools you use and how; inspect what was done and decide if you agree with it; take ownership of all output and results)
  - use the AI/coding agent to help with the assigned tasks below
  - use the AI/coding agent to check your own work/thinking after you do it, after which you should write your own reflections about what you learned and any updates you made

Before you start, read **"How to work, and what to submit"** at the end of
this handout.

## Why this assignment

Here, we look at running molecular dynamics simulations, which make essentially movies of the time evolution of systems we might be interested in, based on essentially solving Newton's equations of motion. 

If you run such a simulation, you may find that your simulation finished without errors. But do you know the answer you're seeking? How
precisely? And how would you tell if the answer was actually wrong?

An agent can set up and run a molecular simulation in minutes and report a
number with a small error bar. The simulation will usually run fine. The hard
part is knowing whether the number means anything. In this assignment you
will run simulations yourself and learn three things that are easy to get
wrong:

1. **A small error bar is not the same as a precise answer.** The usual way
   of computing an error bar assumes every measurement is independent. In a
   simulation they are not.
2. **A precise answer is not the same as a correct one.** A simulation can
   be run long enough to give the same number every time, and that number
   can still disagree with experiment, because the model itself is
   imperfect.
3. **A simulation that looks stable has not necessarily seen everything.** A
   protein that holds still for a nanosecond may simply not have had time to
   do anything slow.

Part 1 uses a simple liquid, where you can run long enough to answer the
question well. Part 2 uses a protein with a drug-like molecule bound, where
you can't, or at least not on the cloud platform available to us here.

## Background

**What a simulation gives you.** A molecular dynamics (MD) simulation moves
every atom a tiny step at a time (here, a few femtoseconds, 10⁻¹⁵ s) using
a *force field*, a model of how atoms push and pull on each other. Every so
often you record a property, such as the density of a liquid. The answer you
report is the **average** of those recordings.

**Error bars: a quick recap.** If you measure something N times, you can
report:
- the **mean** (average);
- the **standard deviation** (SD), how much individual measurements scatter;
- the **standard error of the mean** (SEM) = SD / √N, how uncertain the
  mean itself is. More measurements give a smaller SEM.

The formula SEM = SD/√N assumes the N measurements are **independent**, like
separate coin flips. In a simulation they are not, due to time correlations. Particularly, the density one
picosecond from now is almost the same as the density now, because the
molecules have barely moved. Recording more often does not give you more
information; it gives you the same information many times. So the real
number of independent measurements, the **effective sample size**
(N_eff), is much smaller than the number of recordings, and the honest SEM
is larger than SD/√N. The ratio between the two, roughly how many recordings
it takes to get one independent one, is called the **statistical
inefficiency** (g).

**Throwing away the start.** A simulation usually starts from an artificial
arrangement (here, molecules packed into a box at the wrong density). The
early part of the run reflects that starting point, not the liquid, and
should be discarded before averaging. The tool you will use
(`detect_equilibration` from the `pymbar` package) picks the discard time,
called **t0**, from the data, and also reports g and N_eff.

**Replicas.** The most direct test of an error bar is to run the same
simulation several times from different random starting conditions and see
how much the answers actually differ. If your error bar says ±0.001 and
your replicas differ by 0.005, the error bar was wrong.

## Your simulation settings

Use these in both parts, so your numbers can be compared with ours and your
classmates':

- **Software:** OpenMM for the simulations; the OpenFF toolkit and
  Interchange to build the liquids; `mdtraj` for analysis; `pymbar` (version
  4) for the error analysis. Your agent can install these.
- **Force field for the small molecules:** OpenFF **Sage 2.3.0**
  (`openff-2.3.0.offxml`). Pin this exact version; a newer one may give
  different numbers.
- **Temperature and pressure:** 298.15 K and 1 atm for the liquids (Part
  1); the protein runs (Part 2) use the settings of the supplied system.
- **Your machine has 4 CPU cores and no GPU.** Run one batch of simulations
  at a time.

**Long runs need care.** The cloud machine will stop a command after a few
minutes and may shut down if you leave it idle. Have your agent run every
simulation **in the background, saving progress regularly so that it can
resume** if it is interrupted. When a run finishes, **check that it really
ran the whole length** (count the recordings) before you analyse it.

| Batch | What | Approximate wall time |
|---|---|---|
| A | Octanol, 4 replicas × 1.5 ns, all at once (Task 2) | ~2 h |
| B | DMSO, 2 runs × 0.4 ns, both at once (Task 3) | ~35 min |
| C | Protein, 3 replicas × 100 ps, all at once (Task 9) | ~1 h |
| | **Total** | **~3.5 h** |

Batches A and C were measured on the course's cloud machines; Batch B is an
estimate extrapolated from a single-run timing. Yours may differ by 20% or
so. Start Batch A as soon as you have done Task 1.

**Make the movies while you wait.** The section [Movie](#movie-ungraded-make-it-while-your-simulations-run)
near the end shows how to make interactive 3D movies of your simulations.
It takes seconds and barely uses the computer, so it won't slow your runs.
The protein movie needs only the trajectories we supply, so you can make it
while Batch A runs; make the DMSO movie once Batch B is done.

# Part 1 — A liquid density you can (almost) pin down

The liquid is **1-octanol**, the "octanol" in the octanol–water partition
coefficient (logP) you met with ADMET. You will compute its density and
compare with experiment.

### 1. Predict first (your own work, no agent)

Before running anything, write down:
- If you pack octanol molecules into a box at 1.0 g/mL, and the real liquid
  is about 0.82 g/mL, what will a plot of density against time look like
  over the first part of the simulation?
- What would it look like if you forgot to let the box change size (no
  pressure control)?
- You will record the density every picosecond for 1.5 ns: 1,500
  recordings. Roughly how many of those do you think are really
  independent? Just a guess, with a reason.

Being wrong here costs nothing. We want to see your reasoning.

### 2. Start the octanol runs (Batch A)

Have your agent build and run **four independent replicas** of liquid
octanol:
- 128 molecules, packed at 1.0 g/mL; each replica packed differently and
  started with different random velocities;
- Sage 2.3.0; energy minimization, then a simulation at constant
  temperature and pressure (298.15 K, 1 atm; pressure control every 25
  steps);
- a 4 fs time step, which needs **hydrogen mass repartitioning**
  (hydrogens made heavier so the fast motions are slower; ask your agent
  what it does and why this is OK sometimes - what properties does it ruin and what does it leave OK?);
- density recorded every 1 ps, for **1.5 ns** per replica;
- all four at once, one CPU thread each.

While they run, you can find the experimental values for Task 7. Start
Batch B when Batch A has finished.

When the runs finish, plot all four density time series on one figure.

### 3. Make a slow start on purpose (DMSO, Batch B)

Octanol's start is hard to see. To see a clear one, use a second liquid,
**DMSO** (dimethyl sulfoxide): 256 molecules, packed at a very low density,
**0.5 g/mL**, **2 fs time step and no hydrogen mass repartitioning** —
otherwise as above. Run it **twice**, at the same time: once with pressure
control every **25** steps and once every **250** steps, 0.4 ns each. Have
the **250-step run** — the one that takes longer to settle, referred to below
as the slower run — also save its coordinates every 2 ps, for the movie (see
Movie, below).

- Plot both density time series. How long does each take to reach a steady
  density?
- The liquid and the box are the same. Why does one take much longer?
- Calculate the average density of the slower run (barostat every 250 steps)
  twice: using every recording, and discarding the start (up to t0). How big
  is the difference, compared with the SEM (SD/√N)?
- What does this say about a rule like "always throw away the first 100
  ps"?

### 4. Three error bars on one replica

For one octanol replica, report the mean density with three different error
bars:
1. SEM over **all** recordings, using SD/√N;
2. SEM after **discarding the start** (up to t0), still using SD/√N;
3. SEM after discarding the start, using the **effective sample size**:
   SD/√N_eff.

Report t0, g and N_eff. In a few sentences, explain why error bar (1) is
wrong, and give **two** separate reasons. Compare N_eff with your guess
from Task 1.

### 5. Let the replicas decide

Compute the mean density of each of the four replicas (each after its own
t0), and the standard deviation of those four means.
- Which of your three error bars from Task 4 is closest to the actual
  spread between replicas?
- Do all four replicas have enough data left after t0 to trust their error
  bars? Look at each one.
- If you could only run one simulation, what error bar would you report,
  and how confident would you be in it?

### 6. When would you have stopped?

A common way to decide how long to run is to stop as soon as the error bar
is small enough. Test that rule on your octanol data, without running
anything new: pretend you are watching one replica as it runs, and every
50 ps you compute the mean and its error bar (error bar 3 from Task 4,
using the data so far). You stop the first time the error bar falls below a
**tolerance** you chose in advance.

- Try a loose tolerance (0.002 g/mL) and a tight one (0.0005 g/mL). When
  would each have stopped? What mean would you have reported?
- Compare those means with the full 1.5 ns result and with the other
  replicas. Did the loose rule ever stop early with a wrong answer while
  reporting that it was precise?
- Try the same on all four replicas. Does the stopping time vary?
- What does this tell you about using "the error bar is small" as a reason
  to stop?

### 7. Compare with experiment

Find the experimental density of octanol and of DMSO **at the temperature
you simulated** (25 °C), each from a primary source (a paper or a reference
handbook, not a website that copies one). Cite it.
- For each liquid, is the difference between simulation and experiment
  larger than your error bar from the replicas?
- If it is, what causes it? Would running longer fix it?

# Part 2 — A protein you cannot pin down

The system is **T4 lysozyme L99A**, a mutant with a small cavity, binding
**toluene** (PDB entry **4W53**). It has about 36,600 atoms once
surrounded by water — **36,628 in the system we supply** — and your machine
simulates it at only a few nanoseconds per day.

We supply (in `data/`, see the README):
- an already prepared and equilibrated system, ready to simulate;
- **three 1 ns simulations** of it that we ran, with only the protein and
  toluene saved.

> **Frames in those trajectories are 10 ps apart, and the files say
> otherwise.** The time stamps stored inside the DCD files claim 1 ps per
> frame; they are wrong. Each file holds 100 frames covering **1 ns**, not
> 100 ps. Take this seriously before Task 11, which compares what you see
> against timescales in nanoseconds — trusting the stamps makes every one of
> those comparisons wrong by a factor of ten, and nothing on screen will say
> so. The README shows how to fix it in mdtraj.

### 8. Build it yourself (about 5 minutes of computing)

Have your agent build the system from the PDB entry 4W53: fix up the protein
(missing atoms, hydrogens), keep **toluene** and give it correct chemistry
(the PDB file does not say which bonds are double), use Sage 2.3.0 for
toluene and a standard protein force field and water model for the rest,
and add water and salt. (Ours used PDBFixer, ff14SB and TIP3P with 1.0 nm
padding and 0.15 M NaCl. You do not have to match that, but knowing what we
did is what makes the comparison below mean anything.) **Do not simulate your build**; equilibrating it
would take hours.

Check what your agent did:
- Is toluene still there, and is it parameterized with Sage?
- What did it remove from the PDB file, and what did it add?
- Compare your build with ours: number of atoms, number of residues. If they
  differ, why?

### 9. Run three short replicas (Batch C)

Starting from **our** equilibrated system, run three replicas of **100 ps**
each, at the same time, with different random seeds (4 fs time step, as in
the supplied system). **Run at constant volume and temperature (NVT), as
supplied:** the system has no barostat (pressure control), so don't add one.
That keeps your timings comparable with ours and your classmates'.
- How fast did they run (nanoseconds per day)? How much did running three at
  once slow each one down?
- At that speed, how long would our three 1 ns runs have taken you? How
  long would 1 µs take?
- Your three replicas started from the same structure. Do they really
  differ? How quickly do they become different?

### 10. Analyse the trajectories

For our three 1 ns replicas (and yours, if you like), compute and plot:
- the protein backbone RMSD (how far the structure moves from where it
  started);
- the per-residue RMSF (how much each part of the protein wiggles);
- the toluene RMSD, measured **after aligning on the protein**;
- toluene's orientation in the pocket;
- the side-chain angle χ1 of **Val111**, a valine lining the pocket.

Is each replica "stable"? Do the three agree? Where do they differ?

*Optional:* add one or two quick extra analyses of your choice, such as
radius of gyration, a protein–ligand distance over time, or a 2D RMSD map
(every frame compared with every other). Keep them quick.

### 11. What should have happened?

Rough estimates (from the instructor; you don't need to look these up):
Val111 switches between side-chain positions about once every **few
nanoseconds**; helix F (residues 107–115, next to the pocket) moves on a
timescale of **tens of nanoseconds to a microsecond**.
- Given these, how many lasting Val111 switches should your 3 ns of
  supplied data contain? How many helix F motions? How many did you see?
- Someone reports "Val111 is in its main position 95% of the time" from
  these trajectories. How much would you trust that number?

### 12. What could you honestly claim?

- Which results from Task 10 are probably reliable from 3 × 1 ns, and which
  certainly are not? Why?
- Connect this to Part 1: what is N_eff for a motion that happens less than
  once per simulation?

# Movie (ungraded; make it while your simulations run)

Make two movies so you can watch your systems move: one of a protein
replica (you can do this right away, from our supplied trajectories) and one
of the slower DMSO run (watch the box shrink). Use the script supplied in this folder,
[`make_movie.py`](make_movie.py). It writes an interactive 3D movie as a
single web page. For the DMSO movie, have the run save its coordinates every
2 ps. Download the HTML file and open it on your own computer (GitHub shows
it as code, not as a page); you need an internet connection.
`make_movie.py` is an example script written by an AI agent; read its notes
before using it. If your agent writes its own instead, its notes list what
it must get right.

Nothing to answer here. Enjoy it.

# Reflection (your own words, no agent)

In half a page or less:
- Where did the agent help most, and where did you have to check, correct
  or redirect it? Give a specific example.
- Before this assignment, how would you have reported the uncertainty of a
  simulation result? How would you do it now?

## How to work, and what to submit

**Do all of your work in a single agent session, and submit a single share
link.** If you stop and come back, resume the same session. If you have to
start over, restart cleanly and redo the whole assignment in the new
session, so that the link covers all of your work.

**Mark the start of each task in the session.** Before your first prompt for
each task, type a line on its own containing just the task name in capitals:

```
=== TASK 4 ===
```

Nothing else — do not paste the task text or this handout into the agent.
Task 1 asks for predictions *before* any simulation; the transcript is where
we check that.

Submit on Canvas:

1. **Your agent session share link.**
2. **Your notebook** (`.ipynb`), with outputs saved, containing the agent's
   code, plots and analysis. The agent can write this.
3. **A short written report** (Markdown or PDF), in your own words,
   containing:
   - your Task 1 predictions, as you first wrote them;
   - this table for Part 1:

     | Replica | t0 (ps) | g | N_eff | Mean density (g/mL) | (1) SEM, all data | (2) SEM after t0 | (3) SD/√N_eff |
     |---|---|---|---|---|---|---|---|

     plus the standard deviation of the four replica means, and the
     experimental densities with temperature and source;
   - your answers to the other tasks, referring to the notebook's plots as
     needed;
   - your Reflection.

### Writing the report

- **Answer only what was asked.** Extra material does not earn extra credit,
  and it buries the reasoning we are grading.
- **Do not paste agent output into the report.** Cite the notebook instead
  ("see the replica plot in the notebook, Task 5").
- **Keep the short answers short.** Roughly 150 words each is plenty.
- **Length:** about 3–4 pages, not counting figures and tables.
- **The prose must be yours.** Use the agent for code, plots and analysis,
  and to check your reasoning after you have done it. Task 1 and the
  Reflection are written without the agent.

## Rules for this assignment

- The course AI policy applies: your prompts and your reasoning must be your
  own, and all agent usage must be disclosed. Task 1 and the Reflection are
  written without the agent.
- **When you submit, you will also answer three short questions about
  your AI use:** which AI tools you used; whether you used any AI outside
  the submitted session, and if so for what; and whether you wrote
  Task 1 and the Reflection yourself, without the agent. Undisclosed use
  is treated more seriously than disclosed use.
- Every number in your report should be one you can point to in your
  notebook.
- You may consult the literature, **but cite anything you use**.
- Discuss approaches with classmates if you like, but do not share prompts,
  code or written answers.
- If a result surprises you, say so, and say what you think is going on.
