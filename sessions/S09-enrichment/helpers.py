"""Plumbing for the S9 enrichment exercise.

Everything here is machinery: loading and joining the two files, fingerprints,
and correct implementations of AUC, enrichment factor and the accumulation
curve. None of it makes a judgement for you. In particular **nothing here
decides which direction of the docking score means "better"**, and nothing
here tells you whether a ranking worked -- those are the exercise.

    from helpers import *

    rows = load()                       # 400 compounds, scores joined on id
    labels = [r["is_active"] for r in rows]

    sim = tanimoto_to_query(rows)       # one ranking
    print(auc(sim, labels), ef_at(sim, labels, 0.10))

`auc` and `ef_at` both take scores where **higher means "predicted more
active"**. If the quantity you are ranking by runs the other way, negate it --
and be sure you know which way that is before you do.
"""
import csv
import pathlib

from rdkit import Chem, DataStructs, RDLogger
from rdkit.Chem import rdFingerprintGenerator

RDLogger.DisableLog("rdApp.*")

HERE = pathlib.Path(__file__).resolve().parent

# ECFP4, stated so everyone's numbers are comparable.
_GEN = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)


def load():
    """The 400 compounds with their docking scores, joined on `id`.

    Returns a list of dicts: id, smiles, is_active (0/1), vina_score,
    heavy_atoms, mol.

    Raises if the join is not exact. That check is not a formality -- "did
    every compound I started with come back?" is the first question on your
    list, and a silent partial join is exactly how a screen reports a confident
    number about the wrong set of molecules.
    """
    compounds = HERE / "dude_ada" / "ada_compounds.csv"
    if not compounds.exists():
        raise SystemExit("No compounds yet -- run `python fetch_ada.py` first.")

    scores = {}
    with open(HERE / "ada_docking_scores.csv") as fh:
        for r in csv.DictReader(fh):
            scores[r["id"]] = r

    rows = []
    with open(compounds) as fh:
        fetched = list(csv.DictReader(fh))

    missing = [r["id"] for r in fetched if r["id"] not in scores]
    orphans = set(scores) - {r["id"] for r in fetched}
    if missing or orphans:
        raise SystemExit(
            f"Join is not exact: {len(missing)} fetched compounds have no score, "
            f"{len(orphans)} scores have no compound. Stop and work out why."
        )

    for r in fetched:
        mol = Chem.MolFromSmiles(r["smiles"])
        if mol is None:
            raise SystemExit(f"Could not parse SMILES for {r['id']}")
        rows.append({
            "id": r["id"],
            "smiles": r["smiles"],
            "is_active": int(r["is_active"]),
            "vina_score": float(scores[r["id"]]["vina_score"]),
            "heavy_atoms": int(scores[r["id"]]["heavy_atoms"]),
            "mol": mol,
        })
    return rows


def query_fingerprint():
    """ECFP4 of the crystal ligand -- the molecule you are searching with."""
    mol = Chem.MolFromMol2File(str(HERE / "ada_crystal_ligand.mol2"),
                               removeHs=True, sanitize=True)
    if mol is None:
        raise SystemExit("Could not read ada_crystal_ligand.mol2")
    return _GEN.GetFingerprint(mol)


def tanimoto_to_query(rows):
    """Tanimoto similarity of each compound to the crystal ligand."""
    qfp = query_fingerprint()
    return [DataStructs.TanimotoSimilarity(qfp, _GEN.GetFingerprint(r["mol"])) for r in rows]


def _ranks(scores):
    """Ascending ranks, 1-based, with tied values sharing their mean rank."""
    order = sorted(range(len(scores)), key=lambda i: scores[i])
    ranks = [0.0] * len(scores)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and scores[order[j + 1]] == scores[order[i]]:
            j += 1
        mean_rank = (i + j) / 2.0 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = mean_rank
        i = j + 1
    return ranks


def auc(scores, labels):
    """Area under the ROC curve, higher score = predicted more active.

    Equivalently: the probability that a randomly chosen active outranks a
    randomly chosen inactive. 0.5 is what you would get by shuffling.
    """
    ranks = _ranks(scores)
    n_act = sum(labels)
    n_dec = len(labels) - n_act
    if n_act == 0 or n_dec == 0:
        raise ValueError("need both actives and inactives")
    rank_sum = sum(r for r, y in zip(ranks, labels) if y)
    return (rank_sum - n_act * (n_act + 1) / 2) / (n_act * n_dec)


def ef_at(scores, labels, fraction):
    """Enrichment factor in the top `fraction` of the ranked list.

    How many times richer in actives the top slice is than the whole set. 1.0
    means no better than picking at random. Remember it has a ceiling: if every
    compound in the slice is active you cannot do better, and on this set that
    caps EF at the top 10% at 400/93.
    """
    n_top = round(fraction * len(scores))
    order = sorted(range(len(scores)), key=lambda i: -scores[i])[:n_top]
    hit_rate = sum(labels[i] for i in order) / n_top
    return hit_rate / (sum(labels) / len(labels))


def enrichment_curve(scores, labels):
    """Accumulation curve: (fraction screened, fraction of actives found).

    Plot it against the diagonal y = x, which is what random picking gives.
    """
    order = sorted(range(len(scores)), key=lambda i: -scores[i])
    total = sum(labels)
    xs, ys, found = [0.0], [0.0], 0
    for n, i in enumerate(order, start=1):
        found += labels[i]
        xs.append(n / len(order))
        ys.append(found / total)
    return xs, ys
