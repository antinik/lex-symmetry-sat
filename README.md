# lex-symmetry-sat

Zero-dependency Python library generating linear-size **Lex-Leader** symmetry-breaking CNF clauses for boolean adjacency matrices and constraint systems, eliminating factorial (\(N!\)) isomorphic search redundancies.

## Formal Verification Grounding
Every symmetry-breaking transformation is backed by machine-checked, zero-dependency Lean 4 (`v4.35.0`, `Init`-only, `0 sorryAx`) proofs:
- **M266 (`LexLeaderSymmetryBreaking`):** `10.5281/zenodo.25253226`
- **M272 (`CubeAndConquerUNSATSoundness`):** `10.5281/zenodo.25255111`

## Quick Start
```python
from lex_symmetry_sat import add_lex_leader_constraints, to_dimacs

mat = [[r * 5 + c + 1 for c in range(5)] for r in range(5)]
clauses, max_var = add_lex_leader_constraints(next_var=26, matrix=mat)
print(to_dimacs(clauses, max_var))
```

## License & Public Goods Funding
Released under the **MIT License** as open-source SAT/combinatorics public goods (Drips / Gitcoin Grants / Giveth).
