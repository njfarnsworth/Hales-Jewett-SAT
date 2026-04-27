from itertools import product
from sympy import symbols
import argparse
import os


def combinatorial_line(word, alphabet):
    """Generate the ordered points on a combinatorial line."""
    line = []
    for a in alphabet:
        new_word = [a if val == x else val for val in word]
        line.append(new_word)
    return line


def bool_map(coord, k, r):
    """
    Map a point in [k]^m to the first variable in its block of r color variables.
    Each point gets r consecutive variables.
    """
    idx = 0
    for val in coord:
        idx = idx * k + (val - 1)
    return idx * r + 1


def line_map(cl, k, r):
    """
    For a combinatorial line cl, return one literal-list per color.
    color_lines[i] is the list of variables saying:
    'these points are color i+1'
    """
    base = [bool_map(coord, k, r) for coord in cl]
    return [[b + color for b in base] for color in range(r)]


def generate_variable_words(con, alphabet):
    """Fill the 0-entries of a configuration with alphabet values."""
    zero_positions = [i for i, val in enumerate(con) if val == 0]
    for fill in product(alphabet, repeat=len(zero_positions)):
        word = list(con)
        for pos, val in zip(zero_positions, fill):
            word[pos] = val
        yield word


def generate_configs(m):
    """
    Generate all variable-word masks of length m using x and 0,
    excluding the all-0 mask.
    """
    for mask in product([0, 1], repeat=m):
        if sum(mask) == 0:
            continue
        yield [x if bit == 1 else 0 for bit in mask]


def generate_points(m, alphabet):
    """Generate all points in [k]^m."""
    for pt in product(alphabet, repeat=m):
        yield list(pt)


def write_consecutive_block_clauses(f, lits, ell):
    """
    Forbid consecutive runs of length ell in the ordered list lits.

    Example:
      lits = [a,b,c,d], ell = 2
      adds clauses:
        -a -b 0
        -b -c 0
        -c -d 0
    """
    count = 0
    if ell <= 0 or ell > len(lits):
        return 0

    for start in range(len(lits) - ell + 1):
        block = lits[start:start + ell]
        f.write(" ".join(f"{-lit}" for lit in block) + " 0\n")
        count += 1

    return count


# -----------------------------
# Parameters
# -----------------------------
x = symbols('x')

parser = argparse.ArgumentParser(
    description="Generate off-diagonal Hales-Jewett CNF with r colors and consecutive-block avoidance."
)
parser.add_argument("--k", type=int, default=4, help="Alphabet size")
parser.add_argument("--m", type=int, default=10, help="Dimension of the cube")
parser.add_argument(
    "--lvals",
    type=int,
    nargs="+",
    required=True,
    help="Forbidden consecutive block lengths, one per color"
)
parser.add_argument(
    "--out",
    type=str,
    default=None,
    help="Output CNF filename"
)

args = parser.parse_args()

k = args.k
m = args.m
lvals = args.lvals
r = len(lvals)
alphabet = list(range(1, k + 1))
max_var = (k ** m) * r
if args.out is None:
    ltag = "_".join(str(v) for v in lvals)
    cnf_filename = f"off_cnfs/HJ_{ltag}_{r}_{m}.cnf"
else:
    cnf_filename = args.out
os.makedirs(os.path.dirname(cnf_filename), exist_ok=True)
clause_count = 0
with open(cnf_filename, "w") as f:
    f.write(f"p cnf {max_var} 0\n")
    # Exactly one color per point
    for pt in generate_points(m, alphabet):
        b = bool_map(pt, k, r)
        colors = [b + i for i in range(r)]
        # At least one color
        f.write(" ".join(str(c) for c in colors) + " 0\n")
        clause_count += 1
        # At most one color
        for i in range(r):
            for j in range(i + 1, r):
                f.write(f"-{colors[i]} -{colors[j]} 0\n")
                clause_count += 1
    # Consecutive-block avoidance on each combinatorial line
    for config in generate_configs(m):
        for vw in generate_variable_words(config, alphabet):
            line = combinatorial_line(vw, alphabet)
            color_lines = line_map(line, k, r)
            for color_idx, lits in enumerate(color_lines):
                ell = lvals[color_idx]
                clause_count += write_consecutive_block_clauses(f, lits, ell)
# Update header with real clause count
with open(cnf_filename, "r+") as f:
    lines = f.readlines()
    lines[0] = f"p cnf {max_var} {clause_count}\n"
    f.seek(0)
    f.writelines(lines)
print(f"Finished writing CNF to {cnf_filename}, clauses = {clause_count}")
