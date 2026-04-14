from itertools import product
from sympy import symbols
import os
import argparse

# -----------------------------
# Functions
# -----------------------------
def combinatorial_line(word, alphabet):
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

def write_clause(file, clause):
    """Write a single clause in DIMACS format to file."""
    file.write(" ".join(str(lit) for lit in clause) + " 0\n")

# -----------------------------
# Parameters
# -----------------------------
x = symbols('x')
parser = argparse.ArgumentParser(description="Generate Hales-Jewett CNF file")
parser.add_argument("--k", type=int, default=8, help="Length of the alphabet")
parser.add_argument("--r", type=int, default=2, help="Number of colors")
parser.add_argument("--m", type=int, default=7, help="Dimension of the cube (length of coordinate tuple)")
args = parser.parse_args()
k = args.k
r = args.r
m = args.m

alphabet = list(range(1, k + 1))
print(f"Problem space: HJ({k},{r}; 2) = {m}")

# CNF file
cnf_filename = f"off_cnfs/HJ_{k}_{r}_2/HJ_{k}_{r}_2_{m}.cnf"
os.makedirs(os.path.dirname(cnf_filename), exist_ok=True)

# -----------------------------
# First pass: count clauses
# -----------------------------
clause_count = 0
for config in generate_configs(m):
    for vw in generate_variable_words(config, alphabet):
        clause_count += 1  # prevent red monochromatic line
        clause_count += (k - 1)  # prevent continuous pairs of blue

# -----------------------------
# Write final DIMACS file with header
# -----------------------------
num_vars = k ** m  # total variables in HJ(k, r)
with open(cnf_filename, "w") as f:
    f.write(f"p cnf {num_vars} {clause_count}\n")
    for config in generate_configs(m):
        for vw in generate_variable_words(config, alphabet):
            line = combinatorial_line(vw, alphabet)
            lits = [bool_map(coord, k) for coord in line]

            # prevent red monochromatic line
            write_clause(f, [-lit for lit in lits])

            # prevent continuous pairs of blue
            for i in range(k - 1):
                write_clause(f, [lits[i], lits[i + 1]])

print("CNF generation complete", flush=True)
