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
def geometric_line(word, alphabet, k):
    """return a list of geometric lines for a given word"""
    lines = []
    for a in alphabet:
        new_word = [
            a if val == x else
            (k + 1 - a if val == y else val)
            for val in word
        ]
        lines.append(new_word)
    return lines
def generate_configs(m):
    for mask in product([0, 1], repeat=m):
        if sum(mask) == 0:  # skip all-blank
            continue
        yield [x if bit else 0 for bit in mask]

def generate_geometric_configs(m):
    """
    Generate geometric configs in {0, x, y}^m with:
      - at least one x
      - at least one y
      - first nonzero symbol equal to x

    The last condition removes the x <-> y duplicate, so each
    geometric line is generated only once.
    """
    for config in product([0, x, y], repeat=m):
        if x not in config or y not in config:
            continue
        first_nonzero = next(val for val in config if val != 0)
        if first_nonzero != x:
            continue
        yield list(config)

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

    Distinct combinatorial lines:
      sum_{t=1}^m C(m,t) * k^(m-t)

    Distinct geometric non-combinatorial lines:
      sum_{t=2}^m C(m,t) * (2^(t-1) - 1) * k^(m-t)

    Explanation of the geometric count:
      - choose t variable positions
      - assign x/y on those t positions using both x and y:
            2^t - 2 choices
      - divide by 2 because swapping x and y gives the same line
      - canonical rule "first nonzero is x" keeps exactly one representative
    """
    clauses_per_word = 1 + (k // 2)

    combinatorial_words = 0
    for t in range(1, m + 1):
        combinatorial_words += comb(m, t) * (k ** (m - t))

    geometric_words = 0
    for t in range(2, m + 1):
        geometric_words += comb(m, t) * ((2 ** (t - 1)) - 1) * (k ** (m - t))

    total_words = combinatorial_words + geometric_words
    return total_words * clauses_per_word

def write_clause(f, lits):
    f.write(" ".join(map(str, lits)))
    f.write(" 0\n")

# parameters
x = "x"
y = "y"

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

    # combinatorial lines
    for config in generate_configs(m):
        for vw in generate_variable_words(config, alphabet):
            line = combinatorial_line(vw, alphabet)
            lits = [bool_map(coord, k) for coord in line]

            # prevent red monochromatic line
            write_clause(f, [-lit for lit in lits])

            # prevent inverse points from both being blue
            for i in range(k // 2):
                write_clause(f, [lits[i], lits[k - 1 - i]])

    # geometric non-combinatorial lines, without repetition
    for config in generate_geometric_configs(m):
        for vw in generate_variable_words(config, alphabet):
            line = geometric_line(vw, alphabet, k)
            lits = [bool_map(coord, k) for coord in line]

            # prevent red monochromatic line
            write_clause(f, [-lit for lit in lits])

            # prevent inverse points from both being blue
            for i in range(k // 2):
                write_clause(f, [lits[i], lits[k - 1 - i]])
print("CNF generation complete", flush=True)
