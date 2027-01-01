#!/usr/bin/env python
"""Fetch the 400 compounds of the S9 in-class set from DUD-E target `ada`.

We can't ship the compounds themselves: DUD-E's decoys come from ZINC, and
redistributing them in bulk isn't ours to do.  So this downloads them from the
original source and picks out exactly the 400 we docked.

Which 400 is *not* decided by a random seed here -- it's read from the id
column of `ada_docking_scores.csv`, which ships with this folder.  That file is
the manifest as well as the scores, so what you get always lines up with the
scores, and there is no way for the two to drift apart.

    python fetch_ada.py              # writes dude_ada/ada_compounds.csv

Cite: Mysinger et al., J. Med. Chem. 2012, 55, 6582-6594.
"""
import csv, datetime, hashlib, pathlib, sys, urllib.request

BASE = "https://dude.docking.org/targets/ada/{f}"
FILES = ("actives_final.ism", "decoys_final.ism")
HERE = pathlib.Path(__file__).resolve().parent


def fetch(fname, cache):
    dest = cache / fname
    if dest.exists():
        return dest.read_bytes()
    print(f"  downloading {fname} ...")
    raw = urllib.request.urlopen(BASE.format(f=fname), timeout=120).read()
    dest.write_bytes(raw)
    return raw


def parse_ism(raw):
    rows = []
    for line in raw.decode().splitlines():
        p = line.split()
        if len(p) >= 2:
            rows.append((p[0], p[1]))
    return rows


def main():
    out = HERE / "dude_ada"
    cache = out / "_download"
    cache.mkdir(parents=True, exist_ok=True)

    wanted = {}
    with open(HERE / "ada_docking_scores.csv") as fh:
        for r in csv.DictReader(fh):
            wanted[r["id"]] = int(r["is_active"])
    print(f"manifest: {len(wanted)} compounds "
          f"({sum(wanted.values())} actives, {len(wanted)-sum(wanted.values())} decoys)")

    raw = {f: fetch(f, cache) for f in FILES}
    pool = {}
    for f in FILES:
        for smiles, cid in parse_ism(raw[f]):
            pool[cid] = smiles

    missing = [c for c in wanted if c not in pool]
    if missing:
        sys.exit(f"ERROR: {len(missing)} of our compounds are no longer in DUD-E, "
                 f"e.g. {missing[:5]}. Tell the instructor -- don't work around it.")

    rows = [(pool[c], c, wanted[c]) for c in wanted]
    with open(out / "ada_compounds.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["smiles", "id", "is_active"])
        w.writerows(rows)

    digests = {f: hashlib.sha256(raw[f]).hexdigest()[:16] for f in FILES}
    (out / "PROVENANCE.txt").write_text(
        f"DUD-E target: ada\n"
        f"Retrieved:    {datetime.date.today().isoformat()} from {BASE.format(f='<file>')}\n"
        f"Selection:    the 400 ids listed in ada_docking_scores.csv (no sampling here)\n"
        f"Composition:  {sum(wanted.values())} actives + "
        f"{len(wanted)-sum(wanted.values())} decoys = {len(rows)}\n"
        f"Source pool:  {len(parse_ism(raw['actives_final.ism']))} actives, "
        f"{len(parse_ism(raw['decoys_final.ism']))} decoys\n"
        + "".join(f"sha256[:16]   {f}: {d}\n" for f, d in digests.items())
        + "\nCite Mysinger et al., J. Med. Chem. 2012, 55, 6582-6594.\n"
    )
    print(f"wrote {out}/ada_compounds.csv  ({len(rows)} compounds)")


if __name__ == "__main__":
    main()
