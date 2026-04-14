# Hales–Jewett SAT

This repository contains code for generating SAT (CNF) encodings of Hales–Jewett problems and several related variants. These encodings can be used to study Ramsey-type problems via modern SAT solvers.

The constructions implemented here are based on [Insert paper].

---

## Repository Structure


### `cg_hj/`
Contains encodings for **combinatorial (starred) Hales–Jewett variants** \(HJ^*(k; r)\).

- `cg_hjk2_cnf.py` — Generates CNF for \(HJ^*(k; 2)\)
- `cg_hjk3_cnf.py` — Generates CNF for \(HJ^*(k; 3)\)

---

### `classical_hj/`
Encodings for **classical Hales–Jewett numbers** \(HJ(k; r)\).

- `hj33_cnf.py` — CNF for \(HJ(3; 3)\)
- `hj42_cnf.py` — CNF for \(HJ(4; 2)\)

---

### `geometric_hj/`
Encodings for **geometric variants** \(G(k; 2)\).

- `ghj_cnf.py` — CNF for \(G(k; 2)\)

---

### `off_diag_hj/`
Encodings for **off-diagonal Hales–Jewett-type problems**, where parameters vary across dimensions or colors.

- `cg_off_cnf.py` — CNF for \(HJ^*(k,2; 2)\)
- `g_off_cnf.py` — CNF for \(G(k,2; 2)\)
- `hj322_off_cnf.py` — CNF for \(HJ(3,2; 3)\)
- `hj332_off_cnf.py` — CNF for \(HJ(3,3; 3)\)
- `hj43_off_cnf.py` — CNF for \(HJ(4,3; 2)\)
- `hj82_off_cnf.py` — CNF for \(HJ(8,2; 2)\)

---

### `symmetric_hj/`
Encodings for **symmetric variants** \(HJ^s(k; 2)\).

- `sym_cnf.py` — CNF for \(HJ^s(k; 2)\)

---

##  Notes

- The provided scripts generate CNF encodings for specific parameter settings.
- While not all values of \(k\) and \(r\) are explicitly implemented, the code can be adapted to support additional instances with minor modifications.
- These encodings are designed to be used with modern SAT solvers such as **CaDiCaL** or **Kissat**.

---

## Usage 

Do later

---

## Reference

[Insert paper citation here]

---

## Author

Nayda Farnsworth  
Department of Computer Science  
Colgate University
