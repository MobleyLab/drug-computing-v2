#!/usr/bin/env python3
"""Fetch the OpenADMET PXR challenge data for A3.

The dataset is CC BY 4.0, so unlike A2's DUD-E set we *could* ship the CSVs.
We fetch them instead for one reason: this assignment's Canvas answers are
exact numbers, and they are only reproducible against one specific upload.
This script pins the Hugging Face commit and checks every file's SHA-256, so
a student who gets a different file is told immediately rather than finding
out through a wrong answer.

Writes into <assignment>/data/ (override with --out):

    pxr-challenge_TRAIN.csv                   4,139 training compounds
    pxr-challenge_TEST_PHASE_1_UNBLINDED.csv    253 "Analog Set 1"
    pxr-challenge_TEST_PHASE_2_UNBLINDED.csv    260 "Analog Set 2" - scored on
    pxr-challenge_TEST_BLINDED.csv              513 as entrants first saw them
    PROVENANCE.txt

`activity_leaderboard.csv` is NOT fetched: it ships in the repository, since
it comes from the results post rather than the dataset. This script checks
that it is present and warns if it is not.

Source: https://huggingface.co/datasets/openadmet/pxr-challenge-train-test
License: CC BY 4.0. Cite the OpenADMET PXR blind challenge (2026).

No third-party packages: this runs before the environment exists.
"""
import argparse
import datetime
import hashlib
import pathlib
import sys
import urllib.error
import urllib.request

REPO = "openadmet/pxr-challenge-train-test"
# Dataset commit this assignment's answers were measured against (2026-09-28).
REVISION = "063e723841063c2dfa86231f58fb59a6a738d113"
URL = "https://huggingface.co/datasets/{repo}/resolve/{rev}/{f}"

# file -> (sha256, expected data rows, columns that must exist by name)
EXPECTED = {
    "pxr-challenge_TRAIN.csv": (
        "fdc2252bb5763ab5742e78cb1ba692bebe131a972cf83aa1bd45e43d8c5bc223",
        4139,
        ["Molecule Name", "SMILES", "pEC50", "pEC50_std.error (-log10(molarity))"],
    ),
    "pxr-challenge_TEST_PHASE_1_UNBLINDED.csv": (
        "5428632361f598376fece2ebb3a8f247b71777b708bceb4254e36a2cb3430c75",
        253,
        ["Molecule Name", "SMILES", "pEC50", "pEC50_std.error (-log10(molarity))"],
    ),
    "pxr-challenge_TEST_PHASE_2_UNBLINDED.csv": (
        "f875351862965f85bbf9aad38b3910a9506c40f293f4d7b90fd2562d55bd63ff",
        260,
        ["Molecule Name", "SMILES", "pEC50", "pEC50_std.error (-log10(molarity))"],
    ),
    "pxr-challenge_TEST_BLINDED.csv": (
        "e8a8eed3e81e4fb6c443cba2200a89f855f769541ce786508f7efc2b4edb517c",
        513,
        ["Molecule Name", "SMILES"],
    ),
}


def fetch(fname, revision, timeout):
    url = URL.format(repo=REPO, rev=revision, f=fname)
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"ERROR  {url}\n       returned HTTP {e.code}. "
                 "Check the revision, or your network.")
    except urllib.error.URLError as e:
        sys.exit(f"ERROR  could not reach {url}\n       {e.reason}")


def check_csv(path, n_rows, needed):
    """Row count and columns by NAME. The files do not agree on column order."""
    import csv
    problems = []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        got = sum(1 for _ in reader)
    if got != n_rows:
        problems.append(f"{got} data rows, expected {n_rows}")
    missing = [c for c in needed if c not in header]
    if missing:
        problems.append("missing column(s) " + ", ".join(repr(c) for c in missing))
    return problems


def main():
    here = pathlib.Path(__file__).resolve().parent
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", default=str(here.parent / "data"),
                   help="directory to write into (default: the assignment's data/)")
    p.add_argument("--revision", default=REVISION,
                   help='dataset commit to fetch; "main" for the current upload')
    p.add_argument("--timeout", type=int, default=180)
    p.add_argument("--allow-mismatch", action="store_true",
                   help="write files whose checksum differs from the pinned one")
    a = p.parse_args()

    out = pathlib.Path(a.out).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    print(f"Fetching {REPO} @ {a.revision[:12]} -> {out}")

    bad = []
    for fname, (want_sha, n_rows, needed) in EXPECTED.items():
        data = fetch(fname, a.revision, a.timeout)
        got_sha = hashlib.sha256(data).hexdigest()
        ok = got_sha == want_sha
        if not ok and not a.allow_mismatch:
            sys.exit(
                f"ERROR  {fname} does not match the pinned file.\n"
                f"       expected sha256 {want_sha}\n"
                f"       got             {got_sha}\n"
                "       The upstream dataset has changed, or --revision is not the\n"
                "       pinned one. The assignment's expected answers were measured\n"
                f"       against revision {REVISION[:12]}. Re-run without --revision,\n"
                "       or pass --allow-mismatch if you know what you are doing and\n"
                "       tell your instructor, because your numbers may not match the key."
            )
        dest = out / fname
        dest.write_bytes(data)
        problems = check_csv(dest, n_rows, needed)
        flag = "ok " if ok else "SHA DIFFERS"
        print(f"  {flag:<12} {fname}  ({len(data):,} bytes)")
        for problem in problems:
            print(f"               ! {problem}")
            bad.append(f"{fname}: {problem}")

    leaderboard = out / "activity_leaderboard.csv"
    if leaderboard.exists():
        print(f"  ok           activity_leaderboard.csv  (ships with the repo)")
    else:
        print("  MISSING      activity_leaderboard.csv is not in this directory.\n"
              "               It ships with the repository, not with the dataset -\n"
              "               you need it for Tasks 1(e), 2(d) and 2(e).")

    (out / "PROVENANCE.txt").write_text(
        "OpenADMET PXR blind challenge - training and test data\n"
        f"Source:     https://huggingface.co/datasets/{REPO}\n"
        f"Revision:   {a.revision}\n"
        f"Retrieved:  {datetime.date.today().isoformat()}\n"
        "License:    CC BY 4.0\n"
        "\n"
        "Fetched by scripts/fetch_pxr_data.py for PharmSci 175/275 assignment A3.\n"
        "The revision is pinned because A3's expected answers were measured\n"
        "against it. sha256 of each file as fetched:\n\n"
        + "".join(
            f"  {hashlib.sha256((out / f).read_bytes()).hexdigest()}  {f}\n"
            for f in EXPECTED
        )
        + "\nTRAIN and the test files carry the same measurements in a DIFFERENT\n"
        "column order, and TRAIN has two columns (OCNT_ID, source) the test\n"
        "files lack, while the test files have one (phase) TRAIN lacks.\n"
        "Select columns by name, never by position.\n"
        "\nactivity_leaderboard.csv is not from this dataset; see the assignment\n"
        "README for its own source and license.\n"
    )

    if bad:
        print("\nFinished WITH PROBLEMS:")
        for b in bad:
            print(f"  - {b}")
        sys.exit(1)
    print(f"\nDone. {len(EXPECTED)} files + PROVENANCE.txt in {out}")
    print("Next: python3 scripts/check_setup.py")


if __name__ == "__main__":
    main()
