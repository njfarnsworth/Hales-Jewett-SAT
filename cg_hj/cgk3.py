from itertools import product
import argparse
def point_var(coord, k, r, color):
    """
    Map a point coord in [k]^m and color in {1,...,r}
    to a SAT variable.
    Variables are grouped by point:
        point 1: colors 1,2,3
        point 2: colors 1,2,3
        ...
    """
    idx = 0
    for a in coord:
        idx = idx * k + (a - 1)

    return r * idx + color


def combinatorial_line(word, alphabet):
    line = []
    for a in alphabet:
        new_word = [a if val == "x" else val for val in word]
        line.append(new_word)
    return line


def geometric_line(word, alphabet, k):
    line = []
    for a in alphabet:
        new_word = [
            a if val == "x"
            else k + 1 - a if val == "y"
            else val
            for val in word
        ]
        line.append(new_word)
    return line


def generate_combinatorial_configs(m):
    """
    Configs in {0,x}^m, excluding all-zero.
    0 means fixed coordinate to be filled later.
    x means wildcard coordinate.
    """
    for mask in product([0, 1], repeat=m):
        if sum(mask) == 0:
            continue
        yield ["x" if bit == 1 else 0 for bit in mask]


def generate_geometric_configs(m):
    """
    Configs in {0,x,y}^m with:
    - at least one x
    - at least one y
    - first nonzero symbol is x

    This avoids double-counting the same geometric line
    from swapping x and y.
    """
    for config in product([0, "x", "y"], repeat=m):
        if "x" not in config or "y" not in config:
            continue

        first_nonzero = next(c for c in config if c != 0)
        if first_nonzero != "x":
            continue

        yield list(config)


def generate_variable_words(config, alphabet):
    """
    Replace 0 entries by fixed alphabet values.
    Leave x and y unchanged.
    """
    zero_positions = [i for i, val in enumerate(config) if val == 0]

    for fill in product(alphabet, repeat=len(zero_positions)):
        word = list(config)
        for pos, val in zip(zero_positions, fill):
            word[pos] = val
        yield word


def write_no_monochromatic_line_clause(f, line, k, r):
    """
    For each color c, forbid all points in this line from having color c.
    """
    count = 0

    for color in range(1, r + 1):
        clause = [-point_var(coord, k, r, color) for coord in line]
        f.write(" ".join(map(str, clause)) + " 0\n")
        count += 1

    return count


parser = argparse.ArgumentParser(
    description="Generate CNF for avoiding combinatorial and geometric lines in [k]^m with r colors."
)

parser.add_argument("--k", type=int, default=4, help="Alphabet size")
parser.add_argument("--r", type=int, default=3, help="Number of colors")
parser.add_argument("--m", type=int, default=10, help="Dimension")

args = parser.parse_args()

k = args.k
r = args.r
m = args.m

alphabet = list(range(1, k + 1))
max_var = (k ** m) * r

cnf_filename = f"cg_{k}_{r}_{m}.cnf"
clause_count = 0

with open(cnf_filename, "w") as f:
    f.write(f"p cnf {max_var} 0\n")

    # Exactly one color per point
    for coord in product(alphabet, repeat=m):
        vars_for_point = [point_var(coord, k, r, color) for color in range(1, r + 1)]

        # At least one color
        f.write(" ".join(map(str, vars_for_point)) + " 0\n")
        clause_count += 1

        # At most one color
        for i in range(r):
            for j in range(i + 1, r):
                f.write(f"-{vars_for_point[i]} -{vars_for_point[j]} 0\n")
                clause_count += 1

    # Avoid combinatorial lines
    for config in generate_combinatorial_configs(m):
        for word in generate_variable_words(config, alphabet):
            line = combinatorial_line(word, alphabet)
            clause_count += write_no_monochromatic_line_clause(f, line, k, r)

    # Avoid geometric lines
    for config in generate_geometric_configs(m):
        for word in generate_variable_words(config, alphabet):
            line = geometric_line(word, alphabet, k)
            clause_count += write_no_monochromatic_line_clause(f, line, k, r)


# Update header
with open(cnf_filename, "r+") as f:
    lines = f.readlines()
    lines[0] = f"p cnf {max_var} {clause_count}\n"
    f.seek(0)
    f.writelines(lines)

print(f"Finished writing CNF to {cnf_filename}")
print(f"Variables: {max_var}")
print(f"Clauses: {clause_count}")
