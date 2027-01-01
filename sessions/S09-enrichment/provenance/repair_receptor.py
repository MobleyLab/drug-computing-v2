#!/usr/bin/env python3
"""Repair the DUD-E `ada` receptor.pdb so meeko can prepare it.

Three defects, all fixed here; see PROVENANCE.txt / report for discussion.
  1. Lines are 54 chars: no occupancy, no B-factor, no element columns (77-78).
  2. Residues 15 and 17 are named HID (AMBER delta-protonated histidine),
     not a PDB residue name.
  3. The catalytic zinc is residue ZN5 / ATOM; should be ZN / HETATM.
"""
import sys

inp, outp = sys.argv[1], sys.argv[2]
out, counts = [], {"elem": 0, "hid": 0, "zn": 0}

for line in open(inp):
    line = line.rstrip("\n")
    if not line.startswith(("ATOM", "HETATM")):
        out.append(line)
        continue
    line = line.ljust(54)
    name, resname = line[12:16], line[17:20]
    rec = line[:6]

    # --- defect 3: zinc ---
    if resname == "ZN5":
        resname = " ZN"
        rec = "HETATM"
        element = "ZN"
        counts["zn"] += 1
    # --- defect 2: HID -> HIS ---
    else:
        if resname == "HID":
            resname = "HIS"
            counts["hid"] += 1
        # --- defect 1: element from atom name ---
        if name[0] != " ":          # 4-char names here are all hydrogens
            element = " H"
        else:
            element = (" " + name[1]) if name[1] != " " else " C"
    counts["elem"] += 1
    out.append(f"{rec:<6}{line[6:17]}{resname}{line[20:54]}  1.00  0.00          {element}")

open(outp, "w").write("\n".join(out) + "\n")
print(f"atoms rewritten with element+occ+B : {counts['elem']}")
print(f"HID -> HIS atoms                   : {counts['hid']}")
print(f"ZN5/ATOM -> ZN/HETATM atoms        : {counts['zn']}")
