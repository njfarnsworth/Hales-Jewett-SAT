This repository contains the code to generate SAT CNF files for the Hales--Jewett numbers and variants defined in [Insert paper]. Below is an outline of the repository structure.

Hales--Jewett-SAT/
  cg_hj / (contains files to run SAT instances on HJ^*(k;2))
    cg_hjk2_cnf.py - file to construct HJ^*(k;2) SAT instance 
    cg_hjk3_cnf.py - file to construct HJ^*(k;3) SAT instance
  classical_hj/ (contains files to run SAT instances on HJ(k;r))
    hj33_cnf.py - file to construct HJ(3;3) SAT instance  
    hj42_cnf.py - file to construct HJ(4;2) SAT instance
  geometric_hj/ (contains files to run SAT instances on G(k;2)
    ghj_cnf.py - file to construct G(k;2) SAT instance
  off_diag_hj (contains files to run off-diagonal SAT instances for multiple Hales--Jewett settings)
    cg_off_cnf.py - file to construct HJ^*(k,2;2) SAT instance
    g_off_cnf.py - file to construct G(k,2;2) SAT instance
    hj322_off_cnf.py - file to construct HJ(3,2;3) SAT instance
    hj332_off_cnf.py - file to construct HJ(3,3;3) SAT instance
    hj43_off_cnf.py - file to construct HJ(4,3;2) SAT instance
    hj82_off_cnf.py - file to construct HJ(8,2;2) SAT instance
  symmetric_hj (contains file to construct SAT instance for HJ^s(k;2)
    sym_cnf.py - file to construct HJ^s(k;2) SAT instance

  Not all parameters are attended to by the above files, however, straightforward modification of the above files leads to a working CNF for any k and r. 
  
