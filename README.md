# Hales–Jewett SAT

This repository contains code for generating SAT (CNF) encodings of Hales–Jewett problems and several related variants.

---

## Repository Structure


### `cg_hj/`
Contains encodings for **combinatorial-geometric Hales–Jewett variants** $HJ^*(k; r)$.

- `cgk2.py` — Generates CNF for $HJ^*(k; 2)$
- `cgk3.py` — Generates CNF for $HJ^*(k; 3)$

---

### `classical_hj/`
Encodings for **Hales–Jewett numbers** \(HJ(k; r)\).

- `hj33_cnf.py` — CNF for $HJ(3; 3)$
- `hj42_cnf.py` — CNF for $HJ(4; 2)$

---

### `connect_four/`
Contains encodings for **connect four numbers** $CF(k)$.

- `cf.py` — Generates CNF for $CF^*(k)$
- `cf_mod.py` — Generates CNF for $CF^*(k)$ in which lines wrap around the hypercube
  
---

### `geometric_hj/`
Encodings for **geometric Hales--Jewett variants** $G(k; 2)$.

- `ghj_cnf.py` — CNF for $G(k; 2)$

---

### `off_diag_hj/`
Encodings for **off-diagonal Hales–Jewett variants**.

- `cg_off_cnf.py` — CNF for $HJ^*(k,2; 2)$
- `g_off_cnf.py` — CNF for $G(k,2; 2)$
- `hj322_off_cnf.py` — CNF for $HJ(3,2; 3)$
- `hj332_off_cnf.py` — CNF for $HJ(3,3; 3)$
- `hj43_off_cnf.py` — CNF for $HJ(4,3; 2)$
- `hjk2_off_cnf.py` — CNF for $HJ(k,2; 2)$
- `simplex_hjk_off_cnf.py` — Coordinate-symmetric (type-simplex) CNF for $HJ_{\mathrm{sym}}(k,\ell; 2)$

---

### `symmetric_hj/`
Encodings for **symmetric variants** $HJ^s(k; 2)$.

- `sym_cnf.py` — CNF for $HJ^s(k; 2)$

---

##  Notes

- While not all values of \(k\) and \(r\) are explicitly implemented, the code can be adapted to support additional instances with minor modifications.
- These encodings are designed to be used with modern SAT solvers such as **CaDiCaL** or **Kissat**.

---

## Usage

Most scripts can be run from the command line with parameters specifying:
- `k`: size of the alphabet
- `r`: number of colors (changing this flag does not actually do anything)
- `m`: dimension of the cube

Example:
```bash
python script_name.py --k 4 --r 2 --m 3
```

## Reference

[Insert paper citation here when done]

---

## Author

Nayda Farnsworth  <br>
Department of Mathematics <br>
Colgate University
