from itertools import product
from sympy import symbols
import psutil, os
import numpy as np
import time 
from pysat.solvers import Solver
import random
from pysat.solvers import Glucose3
import pickle
import psutil, os
import resource
import platform
import argparse

def print_memory_usage():
    process = psutil.Process(os.getpid())
    mem = process.memory_info().rss / (1024**3)  # GB
    print(f"Current memory usage: {mem:.3f} GB", flush=True)

def combinatorial_line(word, alphabet): # generates a combinatorial line given a combinatorial word and an alphabet
    lines = []
    for a in alphabet:
        new_word = list(a if val == x else val for val in word)  # tuple instead of list
        lines.append(new_word)
    return lines

def bool_map(coord):
    n = len(coord)
    exp = 0
    bool_val = 0
    while exp < n:
        bool_val += 3**(n-exp)*(coord[exp]-1)
        exp += 1
    bool_val += 1
    return bool_val
    
def line_map(cl):
    l1 = [bool_map(coord) for coord in cl]
    l2 = [1 + l for l in l1] # shift everything one boolean right for c2 line
    l3 = [2 + l for l in l1] # shift right again for c3 line
    return l1, l2, l3

def generate_variable_words(con, alphabet):
    zero_positions = [i for i, val in enumerate(con) if val == 0]
    for fill in product(alphabet, repeat=len(zero_positions)):
        word = list(con)
        for pos, val in zip(zero_positions, fill):
            word[pos] = val
        yield word  # return one word at a time

def generate_configs(m):
    for mask in product([0, 1], repeat=m):
        if sum(mask) == 0:  # skip all-blank
            continue
        yield [x if bit == 1 else 0 for bit in mask]


def print_peak_memory():
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    # Convert to GB
    if platform.system() == "Darwin":  # macOS reports bytes
        peak_GB = peak / (1024**3)
    else:  # Linux usually reports KB
        peak_GB = peak / (1024**2) / 1024
    print(f"Peak memory usage: {peak_GB:.3f} GB")
# -----------------------------
# Parameters
# -----------------------------
x = symbols('x')
parser = argparse.ArgumentParser(description="Generate Hales-Jewett CNF file")
parser.add_argument("--n", type=int, default=3, help="Length of the alphabet")
parser.add_argument("--c", type=int, default=3, help="Number of colors")
parser.add_argument("--m", type=int, default=10, help="Dimension of the cube (length of coordinate tuple)")
args = parser.parse_args()
n = args.n
c = args.c
m = args.m
alphabet = list(range(1, n+1))
max_var = 3**m * c  # rough upper bound for now
# Open CNF file
cnf_filename = "HJ33_cnfs/HJ_{}_{}_{}.cnf".format(n, c, m)
clause_count = 0
max_coord = [n] * m
max_val = bool_map(max_coord) + 2
with open(cnf_filename, "w") as f:
    f.write(f"p cnf {max_var} 0\n")
    for i in range (1, max_val,3):
        f.write(f"{i} {i+1} {i+2}" + " 0\n") # at least one color per point
        f.write(f"-{i} -{i+1}" + " 0\n") # one of red and blue is false
        f.write(f"-{i} -{i+2}" + " 0\n") # one of red and green is false
        f.write(f"-{i+1} -{i+2}" + " 0\n") # one of blue and green is false
        clause_count += 4
    for config in generate_configs(m):
        for vw in generate_variable_words(config, alphabet):
            line = combinatorial_line(vw, alphabet)
            c1, c2, c3 = line_map(line)
            f.write(f"-{c1[0]} -{c1[1]} -{c1[2]}" + " 0\n") # no red line 
            f.write(f"-{c2[0]} -{c2[1]} -{c2[2]}" + " 0\n") # no blue line 
            f.write(f"-{c3[0]} -{c3[1]} -{c3[2]}" + " 0\n") # no green line 
            clause_count += 3
            del c1, c2, c3
# -----------------------------
# update the header with real clause count
# -----------------------------
with open(cnf_filename, "r+") as f:
    lines = f.readlines()
    lines[0] = f"p cnf {max_var} {clause_count}\n"
    f.seek(0)
    f.writelines(lines)
print(f"Finished writing CNF to {cnf_filename}, clauses = {clause_count}")
print_memory_usage()
print_peak_memory()
