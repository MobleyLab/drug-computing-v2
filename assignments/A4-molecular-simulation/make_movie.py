"""Make an interactive 3D movie (one self-contained HTML file) of an MD trajectory.

NOTE: This is an example script produced by an AI coding agent (Claude) while
the course staff designed this assignment. It was tested on the trajectories
from our own dry run and works for them, but it has not been reviewed line by
line the way course code normally is. Read it before you trust it, and adapt
it freely.

The movie uses 3Dmol.js (the library behind py3Dmol), loaded from the
jsDelivr CDN, so viewing it needs an internet connection. Download the HTML
file and open it in any web browser: drag to rotate, scroll to zoom, use
Play/Pause and the time slider. (GitHub shows HTML files as source code, not
as a page.)

Usage
-----
Protein + ligand (water and ions are dropped; frames are aligned on C-alpha):
    python make_movie.py protein traj.dcd topology.pdb movie.html --ps-per-frame 10

Neat liquid in a periodic box (all atoms; box and density shown):
    python make_movie.py liquid traj.dcd topology.pdb movie.html --ps-per-frame 2 \
        --density density.csv

`density.csv` is optional: two columns (time in ps, density in g/mL) with one
header line. Requires: mdtraj, numpy.

Three things this script does on purpose (each one broke an earlier version):
1. It loads the topology in 3Dmol with `keepH: true`. Without it 3Dmol drops
   hydrogens and every frame's coordinates land on the wrong atoms.
2. It passes coordinates to 3Dmol as a numeric array, not as `mdcrd` text,
   whose reader misaligns frames. The page checks atoms x frames x 3 against
   the array length and warns if they disagree.
3. For a liquid it draws the periodic box from the box *vectors*. Boxes built
   by OpenFF Interchange's `pack_box` are rhombic dodecahedra, not cubes;
   OpenMM wraps the molecules into the equivalent rectangular brick with edges
   (a_x, b_y, c_z), and that brick is what is drawn. A cube of the first edge
   length would show a false empty slab.
"""
import argparse
import base64
import json

import mdtraj as md
import numpy as np

p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
p.add_argument("kind", choices=["protein", "liquid"])
p.add_argument("traj")
p.add_argument("top")
p.add_argument("out")
p.add_argument("--ps-per-frame", type=float, default=10.0)
p.add_argument("--density", help="CSV of time_ps,density_g_per_mL (liquid only)")
p.add_argument("--title", default=None)
p.add_argument("--helix", default="107-115", help="residue range to highlight (protein)")
p.add_argument("--residue", type=int, default=111, help="side chain to show as sticks (protein)")
p.add_argument("--ligand", default="TOL", help="ligand residue name (protein)")
a = p.parse_args()

traj = md.load(a.traj, top=a.top)
dt = a.ps_per_frame
extra = {}

if a.kind == "protein":
    ions = {"NA", "CL", "Na+", "Cl-", "K", "K+"}
    keep = [at.index for at in traj.topology.atoms
            if not at.residue.is_water and at.residue.name not in ions]
    traj = traj.atom_slice(keep)
    traj.superpose(traj, 0, atom_indices=traj.topology.select("name CA"))
    h0, h1 = (int(x) for x in a.helix.split("-"))
    title = a.title or "Protein-ligand complex"
    style = f"""
      v.setStyle({{}}, {{cartoon: {{color: '#c8cdd8'}}}});
      v.setStyle({{resi: {list(range(h0, h1 + 1))}}}, {{cartoon: {{color: 'orange'}}}});
      v.addStyle({{resi: {a.residue}, not: {{atom: ['N','C','O']}}}},
                 {{stick: {{colorscheme: 'blueCarbon', radius: 0.25}}}});
      v.setStyle({{resn: '{a.ligand}'}}, {{stick: {{colorscheme: 'redCarbon', radius: 0.3}}}});
      v.zoomTo(); v.zoom(1.1);"""
    legend = (f"orange: residues {a.helix} &middot; blue sticks: residue {a.residue} "
              f"&middot; red: {a.ligand}")
else:
    # Molecules are already whole if OpenMM wrote them with enforcePeriodicBox=True: no re-imaging.
    title = a.title or f"Liquid, {traj.n_residues} molecules"
    style = "v.setStyle({}, {stick: {radius: 0.15}}); v.zoomTo(); v.zoom(0.8);"
    legend = "black lines: periodic box (the rectangular cell OpenMM wraps molecules into)"
    if traj.unitcell_vectors is None:
        raise SystemExit("This trajectory has no box information; cannot draw the periodic box.")
    V = traj.unitcell_vectors * 10  # Angstrom
    extra["box"] = [[float(v[0, 0]), float(v[1, 1]), float(v[2, 2])] for v in V.round(2)]
    if a.density:
        r = np.loadtxt(a.density, delimiter=",", skiprows=1, usecols=(0, 1))
        extra["rho"] = [round(float(np.interp(i * dt, r[:, 0], r[:, 1])), 3)
                        for i in range(traj.n_frames)]

# Topology as one PDB model (frame 0), coordinates for all frames as base64 Float32 (Angstrom).
lines = []
for i, at in enumerate(traj.topology.atoms):
    x = traj.xyz[0, i] * 10
    name = at.name if len(at.name) == 4 else " " + at.name
    el = at.element.symbol if at.element else "X"
    lines.append(f"ATOM  {(i + 1) % 100000:5d} {name:<4s} {at.residue.name[:3]:>3s} "
                 f"{'ABCDEFGH'[at.residue.chain.index % 8]}{at.residue.resSeq % 10000:4d}    "
                 f"{x[0]:8.3f}{x[1]:8.3f}{x[2]:8.3f}  1.00  0.00          {el:>2s}")
pdb = "\n".join(lines)
crd = base64.b64encode((traj.xyz * 10).astype("<f4").tobytes()).decode()
n = traj.n_frames

html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{title}</title>
<script src="https://cdn.jsdelivr.net/npm/3dmol@2.4.2/build/3Dmol-min.js"></script>
<style>body{{font-family:sans-serif;margin:12px}} #v{{width:720px;height:540px;position:relative;border:1px solid #ccc}}
#bar{{margin:8px 0;display:flex;gap:10px;align-items:center}} #s{{width:420px}}</style></head>
<body><h3 style="margin:4px 0">{title}</h3>
<div style="color:#555;font-size:13px">{legend} &middot; drag to rotate, scroll to zoom</div>
<div id="v"></div>
<div id="bar"><button id="p">Pause</button><input id="s" type="range" min="0" max="{n - 1}" value="0">
<span id="lab"></span></div>
<script id="top" type="text/plain">{pdb}</script>
<script id="crd" type="text/plain">{crd}</script>
<script>
const extra = {json.dumps(extra)}, dt = {dt}, n = {n};
const v = $3Dmol.createViewer('v', {{backgroundColor: 'white'}});
const m = v.addModel(document.getElementById('top').textContent, 'pdb', {{keepH: true}});
const b = atob(document.getElementById('crd').textContent.trim()), u = new Uint8Array(b.length);
for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
const xyz = new Float32Array(u.buffer);
if (m.selectedAtoms({{}}).length * n * 3 !== xyz.length)
  alert('Atom count mismatch: the movie would show scrambled coordinates.');
m.setCoordinates(Array.from(xyz), 'array');
{style}
let f = 0, playing = true, boxShape = [];
function drawBox([X, Y, Z]) {{
  boxShape.forEach(s => v.removeShape(s)); boxShape = [];
  const c = [[0,0,0],[X,0,0],[0,Y,0],[0,0,Z],[X,Y,0],[X,0,Z],[0,Y,Z],[X,Y,Z]];
  const e = [[0,1],[0,2],[0,3],[1,4],[1,5],[2,4],[2,6],[3,5],[3,6],[4,7],[5,7],[6,7]];
  e.forEach(([i, j]) => boxShape.push(v.addCylinder({{
    start: {{x: c[i][0], y: c[i][1], z: c[i][2]}}, end: {{x: c[j][0], y: c[j][1], z: c[j][2]}},
    radius: 0.12, color: 'black', fromCap: 1, toCap: 1}})));
}}
function show(i) {{
  f = i;
  v.setFrame(i).then(() => {{ if (extra.box) drawBox(extra.box[i]); v.render(); }});
  document.getElementById('s').value = i;
  let s = 't = ' + (i * dt).toFixed(dt < 1 ? 1 : 0) + ' ps';
  if (extra.rho) s += ' &middot; density ' + extra.rho[i].toFixed(3) + ' g/mL';
  document.getElementById('lab').innerHTML = s;
}}
document.getElementById('p').onclick = e => {{
  playing = !playing; e.target.textContent = playing ? 'Pause' : 'Play'; }};
document.getElementById('s').oninput = e => {{
  playing = false; document.getElementById('p').textContent = 'Play'; show(+e.target.value); }};
show(0);
setInterval(() => {{ if (playing) show((f + 1) % n); }}, 120);
</script></body></html>
"""
with open(a.out, "w") as fh:
    fh.write(html)
size = len(html.encode()) / 1e6
print(f"Wrote {a.out}: {traj.n_atoms} atoms x {n} frames, {size:.1f} MB")
if size > 10:
    print("Warning: over 10 MB. Use fewer frames (e.g. traj[::2]) for a smoother page.")
