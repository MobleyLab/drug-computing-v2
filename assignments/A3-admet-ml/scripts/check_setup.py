#!/usr/bin/env python3
"""Check that your A3 environment and data are right before you start.

    python scripts/check_setup.py          # full check, a minute or two
    python scripts/check_setup.py --quick  # skip the full descriptor pass

Checks, in order: Python version; the packages and their versions; that RDKit
computes 217 descriptors; that the four data files are present and unmodified;
that the descriptor pipeline gives 4,139 x 205 after clean_descriptors(); and
that LightGBM can actually fit something.

It does NOT fit the baseline model or print any Canvas answer. Every number it
prints is already stated in the handout.

Exit code 0 means go. 1 means fix something first.
"""
import argparse
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

# (import name, pip name, expected version, critical?)
# "Critical" packages change the numbers you will be graded on. The handout's
# "217 descriptors" and "205 columns" are this stack's values: RDKit 2024.03
# computes 210 descriptors, so an older RDKit gives you 198 columns and a
# different MAE, with nothing to warn you.
PACKAGES = [
    ("rdkit", "rdkit", "2025.09.3", True),
    ("sklearn", "scikit-learn", "1.9.1", True),
    ("lightgbm", "lightgbm", "4.7.0", True),
    ("numpy", "numpy", "2.5.5", True),
    ("pandas", "pandas", "3.1.2", True),
    ("scipy", "scipy", "1.18.1", True),
    ("useful_rdkit_utils", "useful_rdkit_utils", "2.0.3", True),
    ("matplotlib", "matplotlib", None, False),
    ("seaborn", "seaborn", None, False),
]

N_DESCRIPTORS = 217   # RDKit 2025.09
N_CLEAN = 205         # after clean_descriptors() drops the 12 Gasteiger columns
N_TRAIN = 4139

problems = []
warnings = []


def ok(msg):
    print(f"  ok       {msg}")


def bad(msg):
    print(f"  PROBLEM  {msg}")
    problems.append(msg)


def warn(msg):
    print(f"  note     {msg}")
    warnings.append(msg)


def check_python():
    print("Python")
    v = sys.version_info
    if (3, 11) <= (v.major, v.minor) <= (3, 13):
        ok(f"Python {v.major}.{v.minor}.{v.micro}")
    else:
        bad(f"Python {v.major}.{v.minor} - this assignment is tested on 3.11-3.13")
    print(f"           {sys.executable}")


def check_packages():
    print("\nPackages")
    for import_name, pip_name, want, critical in PACKAGES:
        try:
            mod = __import__(import_name)
        except ImportError:
            bad(f"{pip_name} is not installed")
            continue
        got = getattr(mod, "__version__", "?")
        if want is None:
            ok(f"{pip_name} {got}")
        elif got == want:
            ok(f"{pip_name} {got}")
        elif critical:
            warn(f"{pip_name} {got}, expected {want} - this can change your "
                 "answers; see scripts/requirements.txt")
        else:
            ok(f"{pip_name} {got}")


def check_descriptor_list():
    print("\nRDKit descriptors")
    try:
        from rdkit.Chem import Descriptors
    except ImportError:
        bad("cannot import rdkit.Chem.Descriptors")
        return
    n = len(Descriptors._descList)
    if n == N_DESCRIPTORS:
        ok(f"{n} descriptors, as the handout says")
    else:
        bad(f"{n} descriptors, expected {N_DESCRIPTORS}. Your RDKit is a "
            "different release, so your feature matrix and every number "
            "downstream of it will differ from the key's.")


def check_data(data_dir):
    print(f"\nData in {data_dir}")
    try:
        from fetch_pxr_data import EXPECTED
    except ImportError:
        bad("cannot import fetch_pxr_data.py - run this from the repository")
        return None
    import hashlib
    all_there = True
    for fname, (want_sha, n_rows, _needed) in EXPECTED.items():
        path = data_dir / fname
        if not path.exists():
            bad(f"{fname} is missing - run: python scripts/fetch_pxr_data.py")
            all_there = False
            continue
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        if got == want_sha:
            ok(f"{fname} ({n_rows:,} rows)")
        else:
            bad(f"{fname} does not match the pinned file - re-run "
                "scripts/fetch_pxr_data.py")
            all_there = False
    lb = data_dir / "activity_leaderboard.csv"
    if lb.exists():
        ok("activity_leaderboard.csv")
    else:
        bad("activity_leaderboard.csv is missing - it ships with the "
            "repository and you need it for Tasks 1(e), 2(d) and 2(e)")
        all_there = False
    return all_there


def check_pipeline(data_dir, quick):
    print("\nDescriptor pipeline")
    try:
        import pandas as pd
        import numpy as np
        import useful_rdkit_utils as uru
        from rdkit import RDLogger
    except ImportError as e:
        bad(f"cannot run the pipeline: {e}")
        return
    RDLogger.DisableLog("rdApp.*")

    train = data_dir / "pxr-challenge_TRAIN.csv"
    if not train.exists():
        bad("no TRAIN file to test with")
        return
    df = pd.read_csv(train)
    smiles = df["SMILES"]
    if quick:
        smiles = smiles.head(200)
        print("           --quick: 200 molecules, so the column count below is "
              "not the real one")
    else:
        print(f"           computing {N_DESCRIPTORS} descriptors for "
              f"{len(smiles):,} molecules - this is the slow part...")

    calc = uru.RDKitDescriptors(hide_progress=True)
    X = calc.pandas_smiles(smiles)
    if X.shape[1] != N_DESCRIPTORS:
        bad(f"got {X.shape[1]} descriptor columns, expected {N_DESCRIPTORS}")
        return
    ok(f"descriptors computed: {X.shape[0]:,} x {X.shape[1]}")

    # clean_descriptors returns (cleaned, kept_column_indices) - a tuple.
    cleaned, kept = uru.clean_descriptors(X)
    if quick:
        ok(f"clean_descriptors() ran, kept {len(kept)} of {X.shape[1]} columns "
           "on this subset")
        return
    if cleaned.shape == (N_TRAIN, N_CLEAN):
        ok(f"after clean_descriptors(): {cleaned.shape[0]:,} x "
           f"{cleaned.shape[1]} - matches the handout")
    else:
        bad(f"after clean_descriptors(): {cleaned.shape[0]:,} x "
            f"{cleaned.shape[1]}, expected {N_TRAIN:,} x {N_CLEAN}")
        return

    # The 205 kept columns must also be finite on both test sets.
    keep_cols = list(cleaned.columns)
    for fname, label in [
        ("pxr-challenge_TEST_PHASE_1_UNBLINDED.csv", "Analog Set 1"),
        ("pxr-challenge_TEST_PHASE_2_UNBLINDED.csv", "Analog Set 2"),
    ]:
        path = data_dir / fname
        if not path.exists():
            continue
        t = pd.read_csv(path)
        Xt = calc.pandas_smiles(t["SMILES"])[keep_cols]
        n_bad = int((~np.isfinite(Xt.to_numpy(dtype=float))).sum())
        if n_bad == 0:
            ok(f"{label}: no NaN or infinity in those 205 columns")
        else:
            bad(f"{label}: {n_bad} non-finite values in the 205 columns")


def check_lightgbm():
    print("\nLightGBM")
    try:
        import numpy as np
        import lightgbm as lgb
    except ImportError as e:
        bad(f"cannot import lightgbm: {e}")
        return
    try:
        rng = np.random.default_rng(0)
        X = rng.normal(size=(200, 5))
        y = X[:, 0] * 2 + rng.normal(scale=0.1, size=200)
        lgb.LGBMRegressor(n_estimators=10, verbose=-1).fit(X, y)
        ok("fits a model (so OpenMP is working)")
    except Exception as e:  # noqa: BLE001 - we want to report anything
        bad(f"imports but will not fit: {e}\n"
            "           On macOS this is usually a missing OpenMP runtime. "
            "Try: conda install -c conda-forge lightgbm")


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--data", default=str(HERE.parent / "data"),
                   help="directory holding the data (default: the assignment's data/)")
    p.add_argument("--quick", action="store_true",
                   help="skip the full descriptor pass")
    a = p.parse_args()
    data_dir = pathlib.Path(a.data).expanduser().resolve()

    print("PharmSci 175/275 - A3 setup check\n")
    check_python()
    check_packages()
    check_descriptor_list()
    data_ok = check_data(data_dir)
    if data_ok:
        check_pipeline(data_dir, a.quick)
    else:
        print("\nDescriptor pipeline\n           skipped - fix the data first")
    check_lightgbm()

    print()
    if problems:
        print(f"{len(problems)} problem(s) to fix before you start:")
        for m in problems:
            print(f"  - {m.splitlines()[0]}")
        sys.exit(1)
    if warnings:
        print(f"Ready, with {len(warnings)} thing(s) worth a look:")
        for m in warnings:
            print(f"  - {m}")
        print("\nIf your package versions differ, your numbers may differ from "
              "the key's.\nThat is worth sorting out now rather than after the "
              "quiz.")
    else:
        print("Everything checks out. Start with Task 1(a).")


if __name__ == "__main__":
    main()
