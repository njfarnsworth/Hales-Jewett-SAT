"""Coordinate-symmetric (type-simplex) CNF generator for off-diagonal Hales-Jewett numbers.

Encodes 2-colourings c : [k]^m -> {red, blue} invariant under S_m coordinate permutations,
parameterized by letter-count compositions (c_1, ..., c_k) in Z_{>= 0}^k summing to m
(C(m + k - 1, k - 1) Boolean variables; True = red, False = blue).

Line constraints follow Conlon-Farnsworth-Robertson (arXiv:2607.18111, Definitions 10-11,
matching hjk2_off_cnf.py and hj43_off_cnf.py): every combinatorial line with d in {1, ..., m}
active wildcards and passive composition b (sum b_a = m - d) visits
(b + d*e_1, ..., b + d*e_k); clauses forbid a monochromatic red k-line (all True) and every
monochromatic blue contiguous l-subline {j, ..., j + l - 1} (window all False,
1 <= j <= k - l + 1).

Note: HJ_sym(k, l; 2) here denotes S_m coordinate-permutation symmetry on [k]^m, which is
distinct from the alphabet-reflection geometric variant HJ^s(k; 2) in symmetric_hj/sym_cnf.py.
"""

from itertools import combinations
from math import comb
import argparse
import os


def all_compositions(total, k):
    """Yield all non-negative integer k-tuples summing to total in lexicographic order."""
    for bars in combinations(range(total + k - 1), k - 1):
        prev = -1
        comp = []
        for b in bars:
            comp.append(b - prev - 1)
            prev = b
        comp.append(total + k - 1 - 1 - prev)
        yield tuple(comp)


def main():
    parser = argparse.ArgumentParser(
        description="Generate coordinate-symmetric (type-simplex) off-diagonal Hales-Jewett CNF for HJ_sym(k, l; 2) = m"
    )
    parser.add_argument("--k", type=int, default=10, help="Alphabet size and red line length (k)")
    parser.add_argument("--l", type=int, default=2, help="Blue contiguous partial-line length (l)")
    parser.add_argument("--r", type=int, default=2, help="Number of colors (fixed at 2)")
    parser.add_argument("--m", type=int, default=7, help="Dimension of the cube (m)")
    args = parser.parse_args()

    k = args.k
    l = args.l
    r = args.r
    m = args.m
    if r != 2:
        raise ValueError("This script encodes the 2-color off-diagonal problem (r=2).")
    if not (1 <= l <= k):
        raise ValueError(f"Expected 1 <= l <= k, got l={l}, k={k}.")
    if m < 1:
        raise ValueError(f"Expected m >= 1, got m={m}.")

    print(f"Problem space: HJ_sym({k},{l}; 2) = {m}")

    comps = list(all_compositions(m, k))
    comp_to_var = {c: idx + 1 for idx, c in enumerate(comps)}
    num_vars = len(comps)
    num_roots = comb(m + k - 1, k)
    clauses_per_root = 1 + (k - l + 1)
    num_clauses = num_roots * clauses_per_root

    cnf_filename = f"off_cnfs/HJ_sym_{k}_{l}_2/HJ_sym_{k}_{l}_2_{m}.cnf"
    os.makedirs(os.path.dirname(cnf_filename), exist_ok=True)

    with open(cnf_filename, "w", encoding="utf-8") as f:
        f.write(f"p cnf {num_vars} {num_clauses}\n")
        for d in range(1, m + 1):
            for base in all_compositions(m - d, k):
                lits = []
                for a in range(k):
                    pt = list(base)
                    pt[a] += d
                    lits.append(comp_to_var[tuple(pt)])

                # Forbid monochromatic red k-line (all True)
                f.write(" ".join(str(-lit) for lit in lits) + " 0\n")

                # Forbid monochromatic blue contiguous l-line (window all False)
                for j in range(k - l + 1):
                    f.write(" ".join(str(lits[j + t]) for t in range(l)) + " 0\n")

    print(
        f"CNF generation complete: {cnf_filename} ({num_vars} vars, {num_clauses} clauses)",
        flush=True,
    )


if __name__ == "__main__":
    main()
