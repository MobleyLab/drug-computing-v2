#!/usr/bin/env python3
"""Fetch and subset a DUD-E target for A2.

DUD-E is "free as in beer" to download but its decoys come from ZINC, whose
terms forbid redistributing major portions without written permission. So we
ship THIS SCRIPT, not the data: students run one command and get a prepared,
seeded, reproducible set without a retrieval exercise and without us
redistributing anything.

Writes:
    <out>/dude_<target>_subset.csv   smiles, compound_id, is_active
    <out>/receptor.pdb               as DUD-E ships it (see note below)
    <out>/crystal_ligand.mol2
    <out>/PROVENANCE.txt

NOTE: the receptor is deliberately NOT repaired. For cdk2 it contains
residue 83 named LEV rather than LEU; meeko refuses it, and diagnosing that
is part of the assignment. Do not "fix" it here.

Cite: Mysinger, M. M.; Carchia, M.; Irwin, J. J.; Shoichet, B. K.
J. Med. Chem. 2012, 55, 6582-6594.
"""
import argparse, csv, datetime, hashlib, pathlib, random, sys, urllib.request

BASE = "https://dude.docking.org/targets/{t}/{f}"
FILES = ["receptor.pdb", "crystal_ligand.mol2", "actives_final.ism", "decoys_final.ism"]


def fetch(target, fname, cache):
    dest = cache / f"{target}_{fname}"
    if dest.exists():
        return dest.read_bytes()
    url = BASE.format(t=target, f=fname)
    with urllib.request.urlopen(url, timeout=120) as r:
        if r.status != 200:
            sys.exit(f"{url} returned {r.status}")
        data = r.read()
    dest.write_bytes(data)
    return data


def parse_ism(data):
    """DUD-E .ism: 'SMILES ID' (actives carry an extra internal id column)."""
    out = []
    for line in data.decode("utf-8", "replace").splitlines():
        parts = line.split()
        if len(parts) >= 2:
            out.append((parts[0], parts[-1]))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--target", default="cdk2")
    p.add_argument("--n-total", type=int, default=400,
                   help="total compounds; all actives are kept, decoys fill the rest")
    p.add_argument("--max-actives", type=int, default=100)
    p.add_argument("--seed", type=int, default=20270203)
    p.add_argument("--out", default="dude_set")
    a = p.parse_args()

    out = pathlib.Path(a.out)
    cache = out / "_download"
    cache.mkdir(parents=True, exist_ok=True)

    raw = {f: fetch(a.target, f, cache) for f in FILES}
    actives = parse_ism(raw["actives_final.ism"])
    decoys = parse_ism(raw["decoys_final.ism"])

    rng = random.Random(a.seed)
    if len(actives) > a.max_actives:
        actives = rng.sample(actives, a.max_actives)
    n_dec = max(0, a.n_total - len(actives))
    if n_dec > len(decoys):
        sys.exit(f"only {len(decoys)} decoys available, {n_dec} requested")
    decoys = rng.sample(decoys, n_dec)

    rows = [(s, i, 1) for s, i in actives] + [(s, i, 0) for s, i in decoys]
    rng.shuffle(rows)

    with open(out / f"dude_{a.target}_subset.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["smiles", "compound_id", "is_active"])
        w.writerows(rows)
    for f in ("receptor.pdb", "crystal_ligand.mol2"):
        (out / f).write_bytes(raw[f])

    digests = {f: hashlib.sha256(raw[f]).hexdigest()[:16] for f in FILES}
    (out / "PROVENANCE.txt").write_text(
        f"DUD-E target: {a.target}\n"
        f"Retrieved:    {datetime.date.today().isoformat()} from {BASE.format(t=a.target, f='<file>')}\n"
        f"Seed:         {a.seed}\n"
        f"Composition:  {len(actives)} actives + {len(decoys)} decoys = {len(rows)}\n"
        f"Source pool:  {len(parse_ism(raw['actives_final.ism']))} actives, "
        f"{len(parse_ism(raw['decoys_final.ism']))} decoys\n"
        + "".join(f"sha256[:16]    {f}: {d}\n" for f, d in digests.items())
        + "\nReceptor shipped UNREPAIRED on purpose; see script docstring.\n"
        "Cite Mysinger et al., J. Med. Chem. 2012, 55, 6582-6594.\n"
    )
    print(f"{len(actives)} actives + {len(decoys)} decoys -> {out}/dude_{a.target}_subset.csv")


if __name__ == "__main__":
    main()
