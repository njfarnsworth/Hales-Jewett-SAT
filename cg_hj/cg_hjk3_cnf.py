import argparse
from itertools import product
from sympy import symbols
import psutil, os
from pysat.solvers import Solver
from math import prod

def combinatorial_line(word, alphabet):
    lines = []
    for a in alphabet:
        new_word = [a if val == x else val for val in word]
        lines.append(new_word)
    return lines

def geometric_line(word, alphabet, k):
    line = []
    for a in alphabet:
        new_word = [
            a if val == 'x' else
            (k + 1 - a if val == 'y' else val)
            for val in word
        ]
        line.append(new_word)
    return line

def bool_map(coord, k):
    val = 0
    m = len(coord)
    for i in range(m):
        val = val * k + (coord[i] - 1)
    return val + 1  # start counting from 1

def line_map(cl, k):
    return [bool_map(coord, k) for coord in cl]

def generate_variable_words(con, alphabet):
    zero_positions = [i for i, val in enumerate(con) if val == 0]
    for fill in product(alphabet, repeat=len(zero_positions)):
        word = list(con)
        for pos, val in zip(zero_positions, fill):
            word[pos] = val
        yield word

def generate_combinatorial_configs(m):
    for mask in product([0, 1], repeat=m):
        if sum(mask) == 0:
            continue
        yield [x if bit == 1 else 0 for bit in mask]

def generate_geometric_configs(m):
    """
    Generate geometric configs with:
    - at least one x
    - at least one y
    - first x before first y

    This excludes pure combinatorial configs and removes x/y-swapped duplicates.
    """
    for config in product([0, 'x', 'y'], repeat=m):
        if all(c == 0 for c in config):
            continue
        if 'x' not in config or 'y' not in config:
            continue
        if config.index('x') > config.index('y'):
            continue
        yield list(config)

parser = argparse.ArgumentParser(description="Generate Hales-Jewett CNF for Kissat")
parser.add_argument("--k", type=int, default=4, help="Alphabet size")
parser.add_argument("--r", type=int, default=2, help="Number of colors")
parser.add_argument("--m", type=int, default=2, help="Dimension of cube")

args = parser.parse_args()
k = args.k
r = args.r
m = args.m

alphabet = list(range(1, k + 1))
x = symbols('x')

solver = Solver(name='glucose4')
filename = f"gHJ42_cnfs/gHJ_{k}_{r}_{m}.cnf"

# First pass: count clauses
num_clauses = 0

# Combinatorial lines
for config in generate_combinatorial_configs(m):
    for vw in generate_variable_words(config, alphabet):
        num_clauses += 2

# Genuine geometric lines only
for config in generate_geometric_configs(m):
    for vw in generate_variable_words(config, alphabet):
        num_clauses += 2

# Number of variables
num_vars = k ** m

# Second pass: write DIMACS
with open(filename, "w") as f:
    f.write(f"p cnf {num_vars} {num_clauses}\n")

    # Combinatorial lines
    for config in generate_combinatorial_configs(m):
        for vw in generate_variable_words(config, alphabet):
            line = combinatorial_line(vw, alphabet)
            lits = line_map(line, k)

            f.write(" ".join(map(str, lits)) + " 0\n")
            f.write(" ".join(map(str, (-lit for lit in lits))) + " 0\n")

    # Genuine geometric lines only
    for config in generate_geometric_configs(m):
        for vw in generate_variable_words(config, alphabet):
            line = geometric_line(vw, alphabet, k)
            lits = line_map(line, k)

            f.write(" ".join(map(str, lits)) + " 0\n")
            f.write(" ".join(map(str, (-lit for lit in lits))) + " 0\n")

print(f"Finished writing CNF to {filename}")
