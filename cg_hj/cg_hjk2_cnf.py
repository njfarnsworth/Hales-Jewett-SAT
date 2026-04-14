import argparse
from itertools import product
from sympy import symbols
import psutil, os
from pysat.solvers import Solver
from itertools import product
from sympy import symbols
import psutil, os
from pysat.solvers import Solver
from pysat.formula import IDPool
from pysat.formula import CNF
from pysat.solvers import Minisat22
from math import prod
from pysat.formula import CNF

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
        
def generate_geometric_configs(m):
    """
    Generate all geometric configurations of length m,
    consisting of symbols {0, 'x', 'y'}, excluding the all-zero case.
    """
    for config in product([0, 'x', 'y'], repeat=m):
        if all(c == 0 for c in config):
            continue
        yield list(config)
def geometric_line(word, alphabet, n):
    line = []
    for a in alphabet:
        new_word = [
            a if val == 'x' else
            (n + 1 - a if val == 'y' else val)
            for val in word
        ]
        line.append(new_word)
    return line
    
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
cnf = CNF()
filename = f"gHJ42_cnfs/gHJ_{n}_{c}_{m}.cnf"
for config in generate_geometric_configs(m):
    for vw in generate_variable_words(config, alphabet):
        line = geometric_line(vw, alphabet, n)
        lits = line_map(line, n)
        cnf.append(lits)
        cnf.append([-lit for lit in lits])
cnf.to_file(filename)
print(f"Finished writing CNF to {filename}")
print_memory_usage()
