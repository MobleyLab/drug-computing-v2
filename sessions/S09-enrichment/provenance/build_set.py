#!/usr/bin/env python3
"""Build the S9 400-compound subset for DUD-E `ada` and write ligand PDBQTs."""
import random, sys, os, json
from rdkit import Chem, RDLogger
from rdkit.Chem import AllChem, Descriptors
RDLogger.DisableLog('rdApp.*')

RAW   = sys.argv[1]
OUT   = sys.argv[2]
SEED  = 20260203          # fixed, reported
N_TOTAL = 400

def read_ism(path):
    rows = []
    for line in open(path):
        p = line.split()
        if len(p) >= 2:
            rows.append((p[0], p[1]))
    return rows

actives = read_ism(os.path.join(RAW, 'actives_final.ism'))
decoys  = read_ism(os.path.join(RAW, 'decoys_final.ism'))
print(f"actives in file : {len(actives)}")
print(f"decoys  in file : {len(decoys)}")

# deterministic decoy subset
decoys.sort(key=lambda r: r[1])
n_dec = N_TOTAL - len(actives)
rng = random.Random(SEED)
decoys = rng.sample(decoys, n_dec)
decoys.sort(key=lambda r: r[1])
print(f"decoys sampled  : {n_dec} (seed {SEED})")

stripped = []
records  = []
for smi, cid, is_act in [(s, c, 1) for s, c in actives] + [(s, c, 0) for s, c in decoys]:
    m = Chem.MolFromSmiles(smi)
    if m is None:
        print(f"  !! unparseable SMILES {cid}"); continue
    frags = Chem.GetMolFrags(m, asMols=True, sanitizeFrags=True)
    if len(frags) > 1:
        m = max(frags, key=lambda f: f.GetNumHeavyAtoms())
        stripped.append(cid)
    records.append({"id": cid, "smiles": Chem.MolToSmiles(m), "is_active": is_act,
                    "heavy_atoms": m.GetNumHeavyAtoms(),
                    "formal_charge": Chem.GetFormalCharge(m)})

print(f"multi-fragment SMILES stripped to largest fragment : {len(stripped)}")
if stripped: print("  ids:", ", ".join(stripped))
print(f"final set       : {len(records)} "
      f"({sum(r['is_active'] for r in records)} actives / "
      f"{sum(1-r['is_active'] for r in records)} decoys)")

os.makedirs(OUT, exist_ok=True)
json.dump(records, open(os.path.join(OUT, 'compounds.json'), 'w'), indent=1)
