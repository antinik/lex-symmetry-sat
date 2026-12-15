"""
lex-symmetry-sat: Linear-size Lex-Leader & Anchor-Vertex Symmetry Breaking for CNF/SAT.
Formally grounded in zero-dependency Lean 4 module M266_LexLeaderSymmetryBreaking.
"""

__version__ = "0.1.0"

def add_lex_leader_constraints(next_var, matrix):
    """
    Enforces row[r] <=_lex row[r+1] across adjacent rows of a boolean variable matrix
    using O(R * C) auxiliary equality variables and 3-literal/4-literal clauses.
    Returns (clauses, updated_next_var).
    """
    clauses = []
    rows = len(matrix)
    if rows < 2:
        return clauses, next_var
    cols = len(matrix[0])

    for r in range(rows - 1):
        prev_eq = None
        for c in range(cols):
            u = matrix[r][c]
            v = matrix[r + 1][c]
            if prev_eq is None:
                # First column: u <= v  <=>  (~u v v)
                clauses.append([-u, v])
                if c + 1 < cols:
                    eq_var = next_var
                    next_var += 1
                    # eq_var <-> (u == v)
                    clauses.append([-eq_var, -u, v])
                    clauses.append([-eq_var, u, -v])
                    clauses.append([eq_var, u, v])
                    clauses.append([eq_var, -u, -v])
                    prev_eq = eq_var
            else:
                # If prefix is equal, enforce u <= v: (~prev_eq v ~u v v)
                clauses.append([-prev_eq, -u, v])
                if c + 1 < cols:
                    eq_var = next_var
                    next_var += 1
                    # eq_var -> prev_eq
                    clauses.append([-eq_var, prev_eq])
                    # eq_var -> (u == v)
                    clauses.append([-eq_var, -u, v])
                    clauses.append([-eq_var, u, -v])
                    # (prev_eq & u == v) -> eq_var
                    clauses.append([-prev_eq, u, v, eq_var])
                    clauses.append([-prev_eq, -u, -v, eq_var])
                    prev_eq = eq_var
    return clauses, next_var

def to_dimacs(clauses, num_vars):
    lines = [f"p cnf {num_vars} {len(clauses)}"]
    for cl in clauses:
        lines.append(" ".join(str(lit) for lit in cl) + " 0")
    return "\n".join(lines) + "\n"
