from itertools import product
from sympy import symbols
import argparse

def combinatorial_line(word, alphabet):
    """Return a list of combinatorial lines for a given word"""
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
    """Original boolean mapping: powers of k"""
    val = 0
    m = len(coord)
    for i in range(m):
        val += (k ** (m - i - 1)) * (coord[i] - 1)
    return val + 1

# -----------------------------
# Parameters
# -----------------------------
x = symbols('x')
parser = argparse.ArgumentParser(description="Generate Hales-Jewett off diagonal CNF file")
parser.add_argument("--k", type=int, default=4, help="Length of the alphabet")
parser.add_argument("--r", type=int, default=3, help="Number of colors")
parser.add_argument("--m", type=int, default=-1, help="Dimension of the cube (length of coordinate tuple)")
args = parser.parse_args()
k = args.k
r = args.r
m = args.m

alphabet = list(range(1, k + 1))
print(f"Problem space: HJ_(off)({k}, {r}) = {m}", flush=True)

# CNF file
cnf_filename = f"off_cnfs/HJoff_{k}_{r}_{m}.cnf"
clause_count = 0
max_var = k ** m

# First pass: count clauses
for config in generate_configs(m):
    for vw in generate_variable_words(config, alphabet):
        clause_count += 3

# Second pass: write DIMACS directly
with open(cnf_filename, "w") as f:
    f.write(f"p cnf {max_var} {clause_count}\n")
    for config in generate_configs(m):
        for vw in generate_variable_words(config, alphabet):
            line = combinatorial_line(vw, alphabet)
            lits = [bool_map(coord, k) for coord in line]
            f.write(" ".join(str(-lit) for lit in lits) + " 0\n")  # prevent red monochromatic line
            f.write(f"{lits[0]} {lits[1]} {lits[2]} 0\n")  # prevent continuous triples of blue monochromatic points
            f.write(f"{lits[1]} {lits[2]} {lits[3]} 0\n")

print("CNF generation complete", flush=True)
