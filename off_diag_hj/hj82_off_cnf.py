from itertools import product
from sympy import symbols
import os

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

def bool_map(coord, n):
    val = 0
    m = len(coord)
    for i in range(m):
        val += (n ** (m - i - 1)) * (coord[i] - 1)
    return val + 1 

def write_clause(file, clause):
    """Write a single clause in DIMACS format to file."""
    file.write(" ".join(str(lit) for lit in clause) + " 0\n")


# -----------------------------
# Parameters
# -----------------------------
x = symbols('x')
m = 7
n = 8
k = 2
alphabet = list(range(1, n+1))
print(f"Problem space: HJ({n},{k}; 2) = {m}")

# CNF file
cnf_filename = f"off_cnfs/HJ_{n}_{k}_2/HJ_{n}_{k}_2_{m}.cnf"
os.makedirs(os.path.dirname(cnf_filename), exist_ok=True)
# -----------------------------
# Write DIMACS CNF manually
# -----------------------------
# Use a temporary file to write clauses first
temp_fname = cnf_filename + ".tmp"
clause_count = 0
with open(temp_fname, "w") as tf:
    for config in generate_configs(m):
        for vw in generate_variable_words(config, alphabet):
            line = combinatorial_line(vw, alphabet)
            lits = [bool_map(coord, n) for coord in line]
            
            # Original logic preserved exactly
            write_clause(tf, [-lit for lit in lits])  # prevent red monochromatic line
            clause_count += 1
            
            write_clause(tf, [lits[0], lits[1]])  # prevent continuous pairs of blue
            clause_count += 1
            write_clause(tf, [lits[1], lits[2]])
            clause_count += 1
            write_clause(tf, [lits[2], lits[3]])
            clause_count += 1
            write_clause(tf, [lits[3], lits[4]])
            clause_count += 1
            write_clause(tf, [lits[4], lits[5]])
            clause_count += 1
            write_clause(tf, [lits[5], lits[6]])
            clause_count += 1
            write_clause(tf, [lits[6], lits[7]])
            clause_count += 1
# -----------------------------
# Write final DIMACS file with header
# -----------------------------
num_vars = n ** m  # total variables in HJ(n, k)
with open(cnf_filename, "w") as f:
    f.write(f"p cnf {num_vars} {clause_count}\n")
    with open(temp_fname, "r") as tf:
        for line in tf:
            f.write(line)
# Optionally remove temp file
os.remove(temp_fname)
print("CNF generation complete", flush=True)

