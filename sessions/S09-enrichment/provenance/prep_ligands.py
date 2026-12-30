#!/usr/bin/env python3
"""3D-embed each compound and write a Vina PDBQT. Fixed embedding seed."""
import json, os, sys
from multiprocessing import Pool
from rdkit import Chem, RDLogger
from rdkit.Chem import AllChem
from meeko import MoleculePreparation, PDBQTWriterLegacy
RDLogger.DisableLog('rdApp.*')

WORK = sys.argv[1]
LIGDIR = os.path.join(WORK, 'ligands')
EMBED_SEED = 20260203

def one(rec):
    try:
        m = Chem.AddHs(Chem.MolFromSmiles(rec['smiles']))
        p = AllChem.ETKDGv3(); p.randomSeed = EMBED_SEED
        if AllChem.EmbedMolecule(m, p) != 0:
            p.useRandomCoords = True
            if AllChem.EmbedMolecule(m, p) != 0:
                return rec['id'], 'embed_failed'
        AllChem.MMFFOptimizeMolecule(m, maxIters=500)
        setup = MoleculePreparation().prepare(m)[0]
        s, ok, err = PDBQTWriterLegacy.write_string(setup)
        if not ok:
            return rec['id'], f'pdbqt_failed: {err}'
        open(os.path.join(LIGDIR, rec['id'] + '.pdbqt'), 'w').write(s)
        return rec['id'], 'ok'
    except Exception as e:
        return rec['id'], f'exception: {type(e).__name__}: {e}'

if __name__ == '__main__':
    os.makedirs(LIGDIR, exist_ok=True)
    recs = json.load(open(os.path.join(WORK, 'compounds.json')))
    with Pool(4) as pool:
        res = pool.map(one, recs)
    bad = [(i, s) for i, s in res if s != 'ok']
    print(f"prepared {len(res)-len(bad)}/{len(res)} ligands")
    for i, s in bad: print("  FAILED", i, s)
    json.dump({i: s for i, s in res}, open(os.path.join(WORK, 'ligprep_status.json'), 'w'), indent=1)
