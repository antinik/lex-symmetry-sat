#!/usr/bin/env python3
"""
Interactive Symmetry-Breaking & Search-Tree Collapse Visualizer (Task 5, MIT License)
Demonstrates how Anchor-Vertex (V0) pinning and linear-size Lex-Leader predicates
(grounded in Lean 4 M266: 10.5281/zenodo.25253226) collapse exponential SAT search trees.
"""
import time
import streamlit as st
from lex_symmetry_sat import add_lex_leader_constraints, to_dimacs
from green_sat_benchmark import build_symmetric_pigeonhole_cnf, dpll_solve_count

st.set_page_config(page_title="Lex-Leader SAT Symmetry Visualizer", layout="wide")
st.title("Symmetry-Breaking SAT Visualizer (Anchor V₀ & Lex-Leader)")
st.caption("Backed by zero-dependency Lean 4 proofs — M266 (DOI: 10.5281/zenodo.25253226) & M272 (DOI: 10.5281/zenodo.25255111)")

n_slots = st.sidebar.slider("Number of Slots (N)", min_value=3, max_value=6, value=5)
n_items = n_slots + 1

base_clauses, mat, next_var = build_symmetric_pigeonhole_cnf(n_items, n_slots)

# 1. Baseline
t0 = time.perf_counter()
_, dec_base = dpll_solve_count(base_clauses, next_var - 1)
ms_base = round((time.perf_counter() - t0) * 1000, 3)

# 2. Anchor V0 only (pin item 0 to slot 0)
anchor_clauses = base_clauses + [[mat[0][0]]]
t1 = time.perf_counter()
_, dec_anchor = dpll_solve_count(anchor_clauses, next_var - 1)
ms_anchor = round((time.perf_counter() - t1) * 1000, 3)

# 3. Full Lex-Leader chain
lex_clauses, max_var = add_lex_leader_constraints(next_var, mat)
full_clauses = base_clauses + lex_clauses
t2 = time.perf_counter()
_, dec_lex = dpll_solve_count(full_clauses, max_var - 1)
ms_lex = round((time.perf_counter() - t2) * 1000, 3)

c1, c2, c3 = st.columns(3)
c1.metric("Baseline Branches (No Symmetry Breaking)", f"{dec_base}", f"{ms_base} ms")
c2.metric("Anchor V₀ Pinning Branches", f"{dec_anchor}", f"-{round((1 - dec_anchor/max(1, dec_base))*100, 1)}%")
c3.metric("Full Lex-Leader Branches", f"{dec_lex}", f"-{round((1 - dec_lex/max(1, dec_base))*100, 1)}%")

st.subheader("Search-Tree Branching Comparison")
st.bar_chart({
    "DPLL Decisions": {
        "1. Baseline (Isomorphic)": dec_base,
        "2. Anchor V0 Pinned": dec_anchor,
        "3. Full Lex-Leader (M266)": dec_lex,
    }
})

with st.expander("Inspect Generated Lex-Leader DIMACS CNF Preview"):
    st.code(to_dimacs(lex_clauses[:20], max_var - 1), language="text")
