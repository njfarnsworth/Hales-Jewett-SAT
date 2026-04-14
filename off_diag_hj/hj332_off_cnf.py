from sympy import symbols
import psutil, os
import numpy as np
import time 
import random
import pickle
from itertools import product
import psutil, os
import resource
import platform
import argparse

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

def generate_points(m, alphabet):
    for pt in product(alphabet, repeat=m):
        yield list(pt)




# parameters

x = symbols('x')
parser = argparse.ArgumentParser(description="Generate Hales-Jewett off diagonal CNF file")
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
cnf_filename = "off_cnfs/HJ332_cnfs/HJ_332_{}.cnf".format(m)
clause_count = 0
with open(cnf_filename, "w") as f:
    f.write(f"p cnf {max_var} 0\n")
    for pt in generate_points(m, alphabet):
        b = bool_map(pt)
        c1 = b
        c2 = b + 1
        c3 = b + 2
        f.write(f"{c1} {c2} {c3} 0\n") # at least one of c1, c2, c3 is true
        clause_count += 1
        f.write(f"-{c1} -{c2} 0\n") # exactly one of c1, c2, and c3 is true
        f.write(f"-{c1} -{c3} 0\n")
        f.write(f"-{c2} -{c3} 0\n")
        clause_count += 3
    for config in generate_configs(m):
        for vw in generate_variable_words(config, alphabet):
            line = combinatorial_line(vw, alphabet)
            c1, c2, c3 = line_map(line)
            for clause in [c1, c2]:
                f.write(" ".join(f"{-lit}" for lit in clause) + " 0\n") # no full red line and no full blue line 
                clause_count += 1
            f.write(f"{-c3[0]} {-c3[1]}" + " 0\n") # no partial green lines
            f.write(f"{-c3[1]} {-c3[2]}" + " 0\n")
            clause_count += 2
            del c1, c2, c3
            
# update the header with real clause count
with open(cnf_filename, "r+") as f:
    lines = f.readlines()
    lines[0] = f"p cnf {max_var} {clause_count}\n"
    f.seek(0)
    f.writelines(lines)
print(f"Finished writing CNF to {cnf_filename}, clauses = {clause_count}")
