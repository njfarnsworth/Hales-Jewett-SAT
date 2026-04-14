from itertools import product
from sympy import symbols
import psutil, os
from pysat.formula import CNF
from pysat.solvers import Minisat22
import sys 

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
def bool_map(coord, n):
    """Original boolean mapping: powers of n"""
    val = 0
    m = len(coord)
    for i in range(m):
        val += (n ** (m - i - 1)) * (coord[i] - 1)
    return val + 1 
# -----------------------------
# Parameters
# -----------------------------
x = symbols('x')
if len(sys.argv) > 1:
    m = int(sys.argv[1])
else:
    m = -1
n = 4
k = 3
alphabet = list(range(1, n+1))
print(f"Problem space: HJ_(off)({n}, {k}) = {m}", flush=True)
# CNF file
cnf_filename = f"off_cnfs/HJoff_{n}_{k}_{m}.cnf"
cnf = CNF()
for config in generate_configs(m):
    for vw in generate_variable_words(config, alphabet):
        line = combinatorial_line(vw, alphabet)
        lits = [bool_map(coord, n) for coord in line]
        cnf.append([-lit for lit in lits]) # prevent red monochromatic line 
        cnf.append([lits[0], lits[1], lits[2]]) # prevent continuous triples of blue monochromatic points 
        cnf.append([lits[1], lits[2], lits[3]])
cnf.to_file(cnf_filename)     
print("CNF generation complete", flush=True)
