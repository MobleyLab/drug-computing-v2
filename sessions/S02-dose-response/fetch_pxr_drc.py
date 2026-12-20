#!/usr/bin/env python3
"""Download the S2 PXR dose-response data from OpenADMET/octant-pxr-htchem-blogpost.

The source repository states no licence, so we fetch the files rather than
ship them. They come from a pinned commit and are checked against SHA-256
checksums, so every student gets identical data.

Usage:  python fetch_pxr_drc.py [--out data]
"""
import argparse, hashlib, pathlib, sys, urllib.parse, urllib.request

REPO = "OpenADMET/octant-pxr-htchem-blogpost"
COMMIT = "147e5c1b1eddea1160dc4f60d816617d857d8819"
FILES = {
    "OPA_PXR-046.tsv": (
        "data/raw/drc/htchem-libraries/OPA_PXR-046_55547_processed-data_OCNT-0002416/stats.tsv",
        "34444e815ee44f8ba84fc63e6475d6466eefeb98d975e97a3431e97c7cb806c2",
    ),
    "OPA_PXR-032.tsv": (
        "data/raw/drc/reference-hits/OPA_PXR-032_51622_reference_hits/stats.tsv",
        "62627e51868025437337e13224a67e4fc2d0a3e7229910f368d2febb35c15137",
    ),
    "OPA_PXR-036.tsv": (
        "data/raw/drc/reference-hits/OPA_PXR-036_53138_reference_hits/stats.tsv",
        "c7b714bb2f3f1c718f1c464b41fa6f39ffad6cee1e258b555caff8cfd15bc2f1",
    ),
}


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", default=str(pathlib.Path(__file__).parent / "data"))
    out = pathlib.Path(p.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)
    for name, (path, sha256) in FILES.items():
        url = f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/{urllib.parse.quote(path)}"
        with urllib.request.urlopen(url, timeout=120) as r:
            data = r.read()
        got = hashlib.sha256(data).hexdigest()
        if got != sha256:
            sys.exit(f"{name}: checksum mismatch (got {got}); not saving it")
        (out / name).write_bytes(data)
        n_wells = data.count(b"\n") - 1  # minus the header line
        print(f"{name}: {n_wells} wells")
    print(f"Saved to {out}/  (source: {REPO} @ {COMMIT[:7]})")


if __name__ == "__main__":
    main()
