#!/usr/bin/env python3
"""
Green SAT & Symmetry-Breaking Energy Benchmark (MIT License)
Quantifies search-tree collapse, CPU runtime savings, and energy reduction achieved
by linear-size Lex-Leader predicates (grounded in Lean 4 M266: 10.5281/zenodo.25253226).
"""
import json, sys, time
from lex_symmetry_sat import add_lex_leader_constraints

def build_symmetric_pigeonhole_cnf(n_items, n_slots):
    """
    Unsatisfiable (n_slots + 1) items into n_slots buckets problem.
    Rows (items) are completely symmetric under S_{n_items} permutations.
    """
    clauses = []
    mat = [[r * n_slots + c + 1 for c in range(n_slots)] for r in range(n_items)]
    next_var = n_items * n_slots + 1

    # Each item must be placed in at least one slot
    for r in range(n_items):
        clauses.append(list(mat[r]))

    # No two items can share the same slot
    for c in range(n_slots):
        for r1 in range(n_items):
            for r2 in range(r1 + 1, n_items):
                clauses.append([-mat[r1][c], -mat[r2][c]])

    return clauses, mat, next_var

def dpll_solve_count(clauses, num_vars):
    """Exact recursive DPLL solver counting branching decisions to prove UNSAT."""
    decisions = 0

    def simplify(cls, assign):
        new_cls = []
        for cl in cls:
            sat = False
            rem = []
            for lit in cl:
                v = abs(lit)
                if v in assign:
                    if (lit > 0) == assign[v]:
                        sat = True
                        break
                else:
                    rem.append(lit)
            if not sat:
                if not rem:
                    return None
                new_cls.append(rem)
        return new_cls

    def search(cls, assign):
        nonlocal decisions
        while True:
            cls = simplify(cls, assign)
            if cls is None:
                return False
            if not cls:
                return True
            unit = next((cl[0] for cl in cls if len(cl) == 1), None)
            if unit is None:
                break
            assign = dict(assign)
            assign[abs(unit)] = (unit > 0)

        decisions += 1
        pick = abs(cls[0][0])
        for val in (True, False):
            nxt = dict(assign)
            nxt[pick] = val
            if search(cls, nxt):
                return True
        return False

    sat = search(clauses, {})
    return sat, decisions

def run_benchmark(n_slots=5, assumed_cpu_tdp_watts=35.0):
    n_items = n_slots + 1
    base_clauses, mat, next_var = build_symmetric_pigeonhole_cnf(n_items, n_slots)

    # 1. Baseline without symmetry breaking
    t0 = time.perf_counter()
    sat_base, dec_base = dpll_solve_count(base_clauses, next_var - 1)
    ms_base = (time.perf_counter() - t0) * 1000.0

    # 2. Green Mode with Lex-Leader symmetry breaking
    lex_clauses, max_var = add_lex_leader_constraints(next_var, mat)
    t1 = time.perf_counter()
    sat_lex, dec_lex = dpll_solve_count(base_clauses + lex_clauses, max_var - 1)
    ms_lex = (time.perf_counter() - t1) * 1000.0

    assert not sat_base and not sat_lex, "Expected UNSAT for both runs"

    branch_saved_pct = round((1.0 - dec_lex / dec_base) * 100.0, 2) if dec_base else 0.0
    time_saved_pct = round((1.0 - ms_lex / ms_base) * 100.0, 2) if ms_base else 0.0
    energy_base_mj = round(assumed_cpu_tdp_watts * ms_base, 3)
    energy_lex_mj = round(assumed_cpu_tdp_watts * ms_lex, 3)

    return {
        "benchmark": f"Symmetric Pigeonhole UNSAT ({n_items} items -> {n_slots} slots)",
        "lean4_soundness_doi": "10.5281/zenodo.25253226",
        "baseline_decisions": dec_base,
        "lex_leader_decisions": dec_lex,
        "search_branches_saved_percent": branch_saved_pct,
        "baseline_cpu_ms": round(ms_base, 3),
        "lex_leader_cpu_ms": round(ms_lex, 3),
        "cpu_time_saved_percent": time_saved_pct,
        "estimated_energy_saved_mj": round(energy_base_mj - energy_lex_mj, 3),
    }

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    print(json.dumps(run_benchmark(n_slots=n), indent=2))
