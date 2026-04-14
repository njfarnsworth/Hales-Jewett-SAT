import argparse
from itertools import product
from sympy import symbols
import psutil, os
from pysat.solvers import Solver
def print_memory_usage():
    process = psutil.Process(os.getpid())
    mem = process.memory_info().rss / (1024**3)  # GB
    print(f"Current memory usage: {mem:.3f} GB", flush=True)
def combinatorial_line(word, alphabet):
    lines = []
    for a in alphabet:
        new_word = list(a if val == x else val for val in word)
        lines.append(new_word)
    return lines
def bool_map(coord, n):
    val = 0
    m = len(coord)
    for i in range(m):
        val = val * n + (coord[i] - 1)
    return val + 1  # start counting from 1

def line_map(cl, n):
    return [bool_map(coord, n) for coord in cl]

def generate_variable_words(con, alphabet):
    zero_positions = [i for i, val in enumerate(con) if val == 0]
    for fill in product(alphabet, repeat=len(zero_positions)):
        word = list(con)
        for pos, val in zip(zero_positions, fill):
            word[pos] = val
        yield word

def generate_configs(m):
    for mask in product([0, 1], repeat=m):
        if sum(mask) == 0:
            continue
        yield [x if bit == 1 else 0 for bit in mask]

# -----------------------------
# Command line arguments
# -----------------------------

parser = argparse.ArgumentParser(description="Generate Hales-Jewett CNF for Kissat")
parser.add_argument("--n", type=int, default=4, help="Alphabet size")
parser.add_argument("--c", type=int, default=2, help="Number of colors")
parser.add_argument("--m", type=int, default=2, help="Dimension of cube")
args = parser.parse_args()
n = args.n
c = args.c
m = args.m
alphabet = list(range(1, n+1))

x = symbols('x')
solver = Solver(name='glucose4')

# CNF file
cnf_filename = f"HJ42_cnfs/HJ_{n}_{c}_{m}.cnf"
clause_count = 0
max_var = n**m  # upper bound for variables

with open(cnf_filename, "w") as f:
    f.write(f"p cnf {max_var} 0\n")  # placeholder header
    for config in generate_configs(m):
        for vw in generate_variable_words(config, alphabet):
            line = combinatorial_line(vw, alphabet)
            lits = line_map(line, n)
            # all-blue check
            f.write(" ".join(str(lit) for lit in lits) + " 0\n")
            clause_count += 1 
            # all-red check
            f.write(" ".join(str(-lit) for lit in lits) + " 0\n")
            clause_count += 1 

with open(cnf_filename, "r+") as f:
    lines = f.readlines()
    lines[0] = f"p cnf {max_var} {clause_count}\n"
    f.seek(0)
    f.writelines(lines)


print(f"Finished writing CNF to {cnf_filename}, clauses = {clause_count}")
print_memory_usage()
