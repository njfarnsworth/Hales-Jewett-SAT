from itertools import product
from math import comb
import os
import argparse


def combinatorial_line(word, alphabet):
    """return a list of combinatorial lines for a given word"""
    lines = []
    for a in alphabet:
        new_word = [a if val == x else val for val in word]
        lines.append(new_word)
    return lines


def generate_configs(m):
    for mask in product([0, 1], repeat=m):
        if sum(mask) == 0:  # skip all-blank
            continue
        yield [x if bit else 0 for bit in mask]


def generate_variable_words(con, alphabet):
    zero_positions = [i for i, val in enumerate(con) if val == 0]
    for fill in product(alphabet, repeat=len(zero_positions)):
        word = list(con)
        for pos, val in zip(zero_positions, fill):
            word[pos] = val
        yield word


def bool_map(coord, k):
    val = 0
    m = len(coord)
    for i in range(m):
        val += (k ** (m - i - 1)) * (coord[i] - 1)
    return val + 1


def count_clauses(m, k):
    """
    Exact number of clauses produced by the loops below.

    For each non-all-zero config with t wildcard positions:
      - number of such configs = C(m, t)
      - number of variable words = k^(m - t)
      - clauses per variable word = 1 + floor(k/2)
    """
    clauses_per_word = 1 + (k // 2)
    total = 0
    for t in range(1, m + 1):
        total += comb(m, t) * (k ** (m - t)) * clauses_per_word
    return total
def write_clause(f, lits):
    f.write(" ".join(map(str, lits)))
    f.write(" 0\n")
# parameters
x = "x"
parser = argparse.ArgumentParser(description="Generate symmetric Hales-Jewett CNF file")
parser.add_argument("--m", type=int, default=6, help="dimension (m)")
parser.add_argument("--k", type=int, default=6, help="alphabet size (k)")
parser.add_argument("--r", type=int, default=2, help="number of colors (r)")
args = parser.parse_args()
m = args.m
k = args.k
r = args.r
alphabet = list(range(1, k + 1))
print(f"Problem space: HJ_(s)({k}, {r}) = {m}")
# CNF file
cnf_filename = f"symmetric_cnfs/HJs_{k}_{r}_{m}.cnf"
os.makedirs(os.path.dirname(cnf_filename), exist_ok=True)
num_vars = k ** m
num_clauses = count_clauses(m, k)
with open(cnf_filename, "w") as f:
    # DIMACS header
    f.write(f"p cnf {num_vars} {num_clauses}\n")
    for config in generate_configs(m):
        for vw in generate_variable_words(config, alphabet):
            line = combinatorial_line(vw, alphabet)
            lits = [bool_map(coord, k) for coord in line]
            # prevent red monochromatic line
            write_clause(f, [-lit for lit in lits])
            # prevent inverse points from both being blue
            for i in range(k // 2):
                write_clause(f, [lits[i], lits[k - 1 - i]])
print("CNF generation complete", flush=True)
