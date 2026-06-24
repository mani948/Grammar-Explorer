import sys
import os
import re
import io
import copy
from typing import List, Dict, Set, Tuple, Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from mangum import Mangum
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

# ============================================================
# GRAMMAR PARSER
# ============================================================

def parse_grammar(text: str) -> Tuple[List[str], Set[str], Set[str], Dict[str, List[List[str]]], str]:
    productions: Dict[str, List[List[str]]] = {}
    non_terminals_list: List[str] = []
    non_terminals: Set[str] = set()
    terminals: Set[str] = set()
    start_symbol = ""

    lines = text.strip().split("\n")

    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("//"):
            continue
        parts = re.split(r'::=|->|=Right|->|:|=', line, maxsplit=1)
        if len(parts) < 2:
            parts = re.split(r'\s+->\s+|\s+::=\s+', line, maxsplit=1)
            if len(parts) < 2:
                continue
        lhs = parts[0].strip()
        if not lhs:
            continue
        non_terminals.add(lhs)
        if lhs not in non_terminals_list:
            non_terminals_list.append(lhs)
        if not start_symbol:
            start_symbol = lhs

    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("//"):
            continue
        parts = re.split(r'::=|->|=Right|->|:|=', line, maxsplit=1)
        if len(parts) < 2:
            parts = re.split(r'\s+->\s+|\s+::=\s+', line, maxsplit=1)
            if len(parts) < 2:
                continue
        lhs = parts[0].strip()
        rhs_raw = parts[1].strip()
        alternatives = [alt.strip() for alt in rhs_raw.split("|")]

        if lhs not in productions:
            productions[lhs] = []

        for alt in alternatives:
            symbols = [sym.strip() for sym in alt.split() if sym.strip()]
            is_eps = False
            if not symbols:
                is_eps = True
            elif len(symbols) == 1:
                val = symbols[0].lower()
                if val in ("ε", "epsilon", "lambda", "empty"):
                    is_eps = True
                elif val == "e":
                    if "e" not in non_terminals and "E" not in non_terminals:
                        is_eps = True
            if is_eps:
                symbols = ["ε"]
            productions[lhs].append(symbols)
            for sym in symbols:
                if sym == "ε":
                    continue
                if sym[0].isupper() or sym in non_terminals:
                    non_terminals.add(sym)
                    if sym not in non_terminals_list:
                        non_terminals_list.append(sym)
                else:
                    terminals.add(sym)

    terminals = terminals - non_terminals
    return non_terminals_list, non_terminals, terminals, productions, start_symbol


# ============================================================
# LEFT RECURSION ELIMINATION
# ============================================================

def _get_unique_nt(base: str, existing: Set[str]) -> str:
    new_symbol = base + "'"
    while new_symbol in existing:
        new_symbol += "'"
    return new_symbol

def eliminate_left_recursion(
    non_terminals_list: List[str],
    non_terminals: Set[str],
    terminals: Set[str],
    productions: Dict[str, List[List[str]]],
    start_symbol: str
) -> Dict[str, Any]:
    original_grammar = copy.deepcopy(productions)
    current_productions = copy.deepcopy(productions)
    current_non_terminals_list = list(non_terminals_list)
    current_non_terminals = set(non_terminals)
    steps = []
    steps.append({"type": "start", "description": "Original grammar loaded. Starting left recursion elimination.", "grammar": copy.deepcopy(current_productions)})

    n = len(current_non_terminals_list)
    for i in range(n):
        ai = current_non_terminals_list[i]
        for j in range(i):
            aj = current_non_terminals_list[j]
            has_indirect = False
            new_rules_for_ai = []
            for prod in current_productions[ai]:
                if prod and prod[0] == aj:
                    has_indirect = True
                    alpha = prod[1:]
                    for aj_prod in current_productions[aj]:
                        if aj_prod == ["ε"]:
                            new_rules_for_ai.append(alpha if alpha else ["ε"])
                        else:
                            new_rules_for_ai.append(aj_prod + alpha)
                else:
                    new_rules_for_ai.append(prod)
            if has_indirect:
                current_productions[ai] = new_rules_for_ai
                steps.append({"type": "indirect_elimination", "description": f"Substituted {aj} productions into {ai} to eliminate indirect recursion.", "grammar": copy.deepcopy(current_productions)})

        recursives = []
        non_recursives = []
        for prod in current_productions[ai]:
            if prod and prod[0] == ai:
                recursives.append(prod[1:])
            else:
                non_recursives.append(prod)

        if recursives:
            ai_prime = _get_unique_nt(ai, current_non_terminals)
            current_non_terminals.add(ai_prime)
            current_non_terminals_list.append(ai_prime)
            if not non_recursives:
                non_recursives = [["ε"]]
            new_ai_prods = []
            for beta in non_recursives:
                if beta == ["ε"]:
                    new_ai_prods.append([ai_prime])
                else:
                    new_ai_prods.append(beta + [ai_prime])
            current_productions[ai] = new_ai_prods
            new_ai_prime_prods = []
            for alpha in recursives:
                if alpha == ["ε"] or not alpha:
                    new_ai_prime_prods.append([ai_prime])
                else:
                    new_ai_prime_prods.append(alpha + [ai_prime])
            new_ai_prime_prods.append(["ε"])
            current_productions[ai_prime] = new_ai_prime_prods
            steps.append({"type": "direct_elimination", "description": f"Eliminated direct left recursion on {ai} by introducing {ai_prime}.", "grammar": copy.deepcopy(current_productions)})

    diff = {}
    all_nt = set(original_grammar.keys()).union(set(current_productions.keys()))
    for nt in all_nt:
        orig = original_grammar.get(nt, [])
        trans = current_productions.get(nt, [])
        orig_str_list = [" ".join(p) for p in orig]
        trans_str_list = [" ".join(p) for p in trans]
        removed = [p for p in orig_str_list if p not in trans_str_list]
        added = [p for p in trans_str_list if p not in orig_str_list]
        if nt not in original_grammar:
            status = "added"
        elif nt not in current_productions:
            status = "removed"
        elif removed or added:
            status = "modified"
        else:
            status = "unmodified"
        diff[nt] = {"status": status, "original": orig_str_list, "transformed": trans_str_list, "removed": removed, "added": added}

    return {
        "original_grammar": {k: [" ".join(p) for p in v] for k, v in original_grammar.items()},
        "transformed_grammar": {k: [" ".join(p) for p in v] for k, v in current_productions.items()},
        "non_terminals": list(current_non_terminals),
        "terminals": list(terminals),
        "steps": steps,
        "diff": diff
    }


# ============================================================
# LEFT FACTORING
# ============================================================

def _common_prefix_len(p1: List[str], p2: List[str]) -> int:
    i = 0
    while i < len(p1) and i < len(p2) and p1[i] == p2[i]:
        i += 1
    return i

def _find_best_prefix(prods: List[List[str]]) -> Tuple[List[str], List[int]]:
    best_prefix: List[str] = []
    best_indices: List[int] = []
    n = len(prods)
    for i in range(n):
        for j in range(i + 1, n):
            p1 = prods[i]
            p2 = prods[j]
            if p1 == ["ε"] or p2 == ["ε"]:
                continue
            prefix_len = _common_prefix_len(p1, p2)
            if prefix_len > 0:
                prefix = p1[:prefix_len]
                indices = []
                for k in range(n):
                    if prods[k] != ["ε"] and len(prods[k]) >= prefix_len and prods[k][:prefix_len] == prefix:
                        indices.append(k)
                if (len(prefix) > len(best_prefix)) or (len(prefix) == len(best_prefix) and len(indices) > len(best_indices)):
                    best_prefix = prefix
                    best_indices = indices
    return best_prefix, best_indices

def left_factor_grammar(
    non_terminals_list: List[str],
    non_terminals: Set[str],
    terminals: Set[str],
    productions: Dict[str, List[List[str]]],
    start_symbol: str
) -> Dict[str, Any]:
    original_grammar = copy.deepcopy(productions)
    current_productions = copy.deepcopy(productions)
    current_non_terminals = set(non_terminals)
    current_non_terminals_list = list(non_terminals_list)
    steps = []
    steps.append({"type": "start", "description": "Original grammar loaded. Starting left factoring.", "grammar": copy.deepcopy(current_productions)})

    changed = True
    iterations = 0
    max_iterations = 50

    while changed and iterations < max_iterations:
        changed = False
        for nt in list(current_non_terminals_list):
            prods = current_productions.get(nt, [])
            if len(prods) < 2:
                continue
            prefix, indices = _find_best_prefix(prods)
            if prefix:
                changed = True
                iterations += 1
                nt_prime = _get_unique_nt(nt, current_non_terminals)
                current_non_terminals.add(nt_prime)
                current_non_terminals_list.append(nt_prime)
                prefix_str = " ".join(prefix)
                matching_prods = [prods[idx] for idx in indices]
                other_prods = [prods[k] for k in range(len(prods)) if k not in indices]
                new_nt_prime_prods = []
                for p in matching_prods:
                    rem = p[len(prefix):]
                    if not rem:
                        new_nt_prime_prods.append(["ε"])
                    else:
                        new_nt_prime_prods.append(rem)
                new_nt_prods = other_prods + [prefix + [nt_prime]]
                current_productions[nt] = new_nt_prods
                current_productions[nt_prime] = new_nt_prime_prods
                steps.append({"type": "factoring_step", "description": f"Left factored '{nt}' on common prefix '{prefix_str}' by introducing '{nt_prime}'.", "grammar": copy.deepcopy(current_productions)})
                break

    diff = {}
    all_nt = set(original_grammar.keys()).union(set(current_productions.keys()))
    for nt in all_nt:
        orig = original_grammar.get(nt, [])
        trans = current_productions.get(nt, [])
        orig_str_list = [" ".join(p) for p in orig]
        trans_str_list = [" ".join(p) for p in trans]
        removed = [p for p in orig_str_list if p not in trans_str_list]
        added = [p for p in trans_str_list if p not in orig_str_list]
        if nt not in original_grammar:
            status = "added"
        elif nt not in current_productions:
            status = "removed"
        elif removed or added:
            status = "modified"
        else:
            status = "unmodified"
        diff[nt] = {"status": status, "original": orig_str_list, "transformed": trans_str_list, "removed": removed, "added": added}

    return {
        "original_grammar": {k: [" ".join(p) for p in v] for k, v in original_grammar.items()},
        "transformed_grammar": {k: [" ".join(p) for p in v] for k, v in current_productions.items()},
        "non_terminals": list(current_non_terminals),
        "terminals": list(terminals),
        "steps": steps,
        "diff": diff
    }


# ============================================================
# FIRST / FOLLOW SETS
# ============================================================

def _compute_first_sets(
    non_terminals: Set[str],
    terminals: Set[str],
    productions: Dict[str, List[List[str]]]
) -> Dict[str, Set[str]]:
    first: Dict[str, Set[str]] = {nt: set() for nt in non_terminals}

    def get_symbol_first(symbol: str) -> Set[str]:
        if symbol == "ε":
            return {"ε"}
        if symbol in terminals:
            return {symbol}
        if symbol in non_terminals:
            return first[symbol]
        return {symbol}

    changed = True
    iterations = 0
    while changed and iterations < 100:
        changed = False
        iterations += 1
        for nt in non_terminals:
            current_first = first[nt]
            new_first = set(current_first)
            for prod in productions.get(nt, []):
                if prod == ["ε"] or not prod:
                    new_first.add("ε")
                    continue
                all_have_epsilon = True
                for symbol in prod:
                    symbol_first = get_symbol_first(symbol)
                    new_first.update(symbol_first - {"ε"})
                    if "ε" not in symbol_first:
                        all_have_epsilon = False
                        break
                if all_have_epsilon:
                    new_first.add("ε")
            if new_first != current_first:
                first[nt] = new_first
                changed = True
    return first

def _compute_first_of_sequence(
    sequence: List[str],
    first_sets: Dict[str, Set[str]],
    non_terminals: Set[str],
    terminals: Set[str]
) -> Set[str]:
    if not sequence or sequence == ["ε"]:
        return {"ε"}
    result = set()
    all_have_epsilon = True
    for symbol in sequence:
        if symbol == "ε":
            continue
        elif symbol in terminals:
            result.add(symbol)
            all_have_epsilon = False
            break
        elif symbol in non_terminals:
            symbol_first = first_sets.get(symbol, set())
            result.update(symbol_first - {"ε"})
            if "ε" not in symbol_first:
                all_have_epsilon = False
                break
        else:
            result.add(symbol)
            all_have_epsilon = False
            break
    if all_have_epsilon:
        result.add("ε")
    return result

def _compute_follow_sets(
    non_terminals: Set[str],
    terminals: Set[str],
    productions: Dict[str, List[List[str]]],
    start_symbol: str,
    first_sets: Dict[str, Set[str]]
) -> Dict[str, Set[str]]:
    follow: Dict[str, Set[str]] = {nt: set() for nt in non_terminals}
    if start_symbol in follow:
        follow[start_symbol].add("$")
    changed = True
    iterations = 0
    while changed and iterations < 100:
        changed = False
        iterations += 1
        for nt in non_terminals:
            for prod in productions.get(nt, []):
                if prod == ["ε"]:
                    continue
                for i, symbol in enumerate(prod):
                    if symbol in non_terminals:
                        B = symbol
                        beta = prod[i+1:]
                        beta_first = _compute_first_of_sequence(beta, first_sets, non_terminals, terminals)
                        B_follow = follow[B]
                        new_follow = set(B_follow)
                        new_follow.update(beta_first - {"ε"})
                        if "ε" in beta_first or not beta:
                            new_follow.update(follow[nt])
                        if new_follow != B_follow:
                            follow[B] = new_follow
                            changed = True
    return follow

def get_first_follow_report(
    non_terminals: Set[str],
    terminals: Set[str],
    productions: Dict[str, List[List[str]]],
    start_symbol: str
) -> Tuple[Dict[str, List[str]], Dict[str, List[str]]]:
    first = _compute_first_sets(non_terminals, terminals, productions)
    follow = _compute_follow_sets(non_terminals, terminals, productions, start_symbol, first)
    return {k: sorted(list(v)) for k, v in first.items()}, {k: sorted(list(v)) for k, v in follow.items()}


# ============================================================
# LL(1) PARSING TABLE
# ============================================================

def build_ll1_parsing_table(
    non_terminals: Set[str],
    terminals: Set[str],
    productions: Dict[str, List[List[str]]],
    first_sets: Dict[str, Set[str]],
    follow_sets: Dict[str, Set[str]]
) -> Tuple[Dict[str, Dict[str, List[List[str]]]], List[Dict[str, Any]], bool]:
    columns = sorted(list(terminals)) + ["$"]
    table: Dict[str, Dict[str, List[List[str]]]] = {nt: {col: [] for col in columns} for nt in non_terminals}
    conflicts = []
    is_ll1 = True

    for A in non_terminals:
        for prod in productions.get(A, []):
            first_sets_actual = {k: set(v) for k, v in first_sets.items()}
            prod_first = _compute_first_of_sequence(prod, first_sets_actual, non_terminals, terminals)
            for a in prod_first:
                if a != "ε" and a in table[A]:
                    table[A][a].append(prod)
            if "ε" in prod_first:
                follow_A = follow_sets.get(A, set())
                for b in follow_A:
                    if b in table[A] and prod not in table[A][b]:
                        table[A][b].append(prod)

    for A in non_terminals:
        for col in columns:
            if len(table[A][col]) > 1:
                is_ll1 = False
                conflicts.append({"non_terminal": A, "terminal": col, "productions": [" ".join(p) for p in table[A][col]]})

    return table, conflicts, is_ll1


# ============================================================
# LL(1) PARSER SIMULATOR
# ============================================================

def _tokenize_input(text: str, terminals: Set[str]) -> List[str]:
    text = text.strip()
    if not text:
        return []
    if " " in text:
        return [t for t in text.split() if t]
    tokens = []
    i = 0
    n = len(text)
    sorted_terminals = sorted(list(terminals), key=len, reverse=True)
    while i < n:
        if text[i].isspace():
            i += 1
            continue
        matched = False
        for term in sorted_terminals:
            if text.startswith(term, i):
                tokens.append(term)
                i += len(term)
                matched = True
                break
        if not matched:
            p = i
            while p < n and text[p].isalnum():
                p += 1
            if p > i:
                tokens.append(text[i:p])
                i = p
            else:
                tokens.append(text[i])
                i += 1
    return tokens

def _layout_tree(nodes: List[Dict[str, Any]], edges: List[Dict[str, Any]], root_id: str) -> None:
    if not nodes:
        return
    children_map: Dict[str, List[str]] = {n["id"]: [] for n in nodes}
    for edge in edges:
        source = edge["source"]
        target = edge["target"]
        if source in children_map:
            children_map[source].append(target)
    leaf_counter = 0
    positions: Dict[str, Tuple[float, float]] = {}

    def dfs(node_id: str, depth: int) -> float:
        nonlocal leaf_counter
        children = children_map.get(node_id, [])
        y = depth * 100
        if not children:
            x = leaf_counter * 140
            leaf_counter += 1
            positions[node_id] = (x, y)
            return x
        else:
            child_xs = [dfs(child, depth + 1) for child in children]
            x = sum(child_xs) / len(child_xs)
            positions[node_id] = (x, y)
            return x

    if root_id in children_map:
        dfs(root_id, 0)
    for node in nodes:
        node_id = node["id"]
        if node_id in positions:
            x, y = positions[node_id]
            node["position"] = {"x": x, "y": y}

def simulate_ll1_parser(
    non_terminals: Set[str],
    terminals: Set[str],
    productions: Dict[str, List[List[str]]],
    table: Dict[str, Dict[str, List[List[str]]]],
    start_symbol: str,
    input_text: str
) -> Dict[str, Any]:
    tokens = _tokenize_input(input_text, terminals)
    input_tokens = tokens + ["$"]
    root_node_id = "node_0"
    stack: List[Tuple[str, str]] = [("$", "node_eof"), (start_symbol, root_node_id)]
    nodes: List[Dict[str, Any]] = [{"id": root_node_id, "data": {"label": start_symbol}, "position": {"x": 0, "y": 0}, "style": {"background": "#8B5CF6", "color": "white", "border": "1px solid #7C3AED"}}]
    edges: List[Dict[str, Any]] = []
    node_counter = 1
    steps = []
    pointer = 0
    status = "running"

    _layout_tree(nodes, edges, root_node_id)
    steps.append({"step_number": 0, "stack": [sym for sym, _ in stack], "remaining_input": input_tokens[pointer:], "input_pointer": pointer, "action": "Initialize parser stack with start symbol.", "tree_nodes": copy.deepcopy(nodes), "tree_edges": copy.deepcopy(edges), "status": "running"})

    step_num = 1
    max_steps = 200

    while len(stack) > 0 and step_num < max_steps:
        X, x_node_id = stack[-1]
        a = input_tokens[pointer]

        if X == "$" and a == "$":
            stack.pop()
            steps.append({"step_number": step_num, "stack": [sym for sym, _ in stack], "remaining_input": input_tokens[pointer:], "input_pointer": pointer, "action": "Parsing successful! Input accepted.", "tree_nodes": copy.deepcopy(nodes), "tree_edges": copy.deepcopy(edges), "status": "success"})
            status = "success"
            break
        elif X in terminals or X == "$":
            if X == a:
                stack.pop()
                pointer += 1
                for node in nodes:
                    if node["id"] == x_node_id:
                        node["style"] = {"background": "#10B981", "color": "white", "border": "1px solid #059669"}
                _layout_tree(nodes, edges, root_node_id)
                steps.append({"step_number": step_num, "stack": [sym for sym, _ in stack], "remaining_input": input_tokens[pointer:], "input_pointer": pointer, "action": f"Match terminal '{a}'.", "tree_nodes": copy.deepcopy(nodes), "tree_edges": copy.deepcopy(edges), "status": "running"})
                step_num += 1
            else:
                steps.append({"step_number": step_num, "stack": [sym for sym, _ in stack], "remaining_input": input_tokens[pointer:], "input_pointer": pointer, "action": f"Syntax Error: Expected '{X}', found '{a}'.", "tree_nodes": copy.deepcopy(nodes), "tree_edges": copy.deepcopy(edges), "status": "error"})
                status = "error"
                break
        else:
            cell = table.get(X, {}).get(a, [])
            if not cell:
                steps.append({"step_number": step_num, "stack": [sym for sym, _ in stack], "remaining_input": input_tokens[pointer:], "input_pointer": pointer, "action": f"Syntax Error: No transition in table for '{X}' on input '{a}'.", "tree_nodes": copy.deepcopy(nodes), "tree_edges": copy.deepcopy(edges), "status": "error"})
                status = "error"
                break
            else:
                chosen_prod = cell[0]
                rule_str = f"{X} -> {' '.join(chosen_prod)}"
                action_text = f"Expand '{X}' using rule '{rule_str}'."
                if len(cell) > 1:
                    action_text = f"Conflict! Multiple rules in M[{X}, {a}]. Using: '{rule_str}'."
                stack.pop()
                if chosen_prod == ["ε"]:
                    eps_node_id = f"node_{node_counter}"
                    node_counter += 1
                    nodes.append({"id": eps_node_id, "data": {"label": "ε"}, "position": {"x": 0, "y": 0}, "style": {"background": "#4B5563", "color": "white", "border": "1px solid #374151"}})
                    edges.append({"id": f"edge_{x_node_id}_{eps_node_id}", "source": x_node_id, "target": eps_node_id, "animated": True})
                else:
                    child_ids = []
                    for symbol in chosen_prod:
                        child_id = f"node_{node_counter}"
                        node_counter += 1
                        child_ids.append(child_id)
                        bg = "#3B82F6" if symbol in non_terminals else "#10B981"
                        border = "#2563EB" if symbol in non_terminals else "#059669"
                        nodes.append({"id": child_id, "data": {"label": symbol}, "position": {"x": 0, "y": 0}, "style": {"background": bg, "color": "white", "border": f"1px solid {border}"}})
                        edges.append({"id": f"edge_{x_node_id}_{child_id}", "source": x_node_id, "target": child_id, "animated": True})
                    for symbol, child_id in zip(reversed(chosen_prod), reversed(child_ids)):
                        stack.append((symbol, child_id))
                _layout_tree(nodes, edges, root_id=root_node_id)
                steps.append({"step_number": step_num, "stack": [sym for sym, _ in stack], "remaining_input": input_tokens[pointer:], "input_pointer": pointer, "action": action_text, "tree_nodes": copy.deepcopy(nodes), "tree_edges": copy.deepcopy(edges), "status": "running"})
                step_num += 1

    if step_num >= max_steps and status == "running":
        steps.append({"step_number": step_num, "stack": [sym for sym, _ in stack], "remaining_input": input_tokens[pointer:], "input_pointer": pointer, "action": "Parser simulation timed out.", "tree_nodes": copy.deepcopy(nodes), "tree_edges": copy.deepcopy(edges), "status": "error"})
        status = "error"

    return {"tokens": tokens, "steps": steps, "status": status}


# ============================================================
# EXCEL EXPORT
# ============================================================

def generate_grammar_excel(
    non_terminals_list: List[str],
    terminals: Set[str],
    first_sets: Dict[str, List[str]],
    follow_sets: Dict[str, List[str]],
    table: Dict[str, Dict[str, List[List[str]]]],
    conflicts: List[Dict[str, Any]]
) -> io.BytesIO:
    wb = openpyxl.Workbook()
    font_title = Font(name="Segoe UI", size=16, bold=True, color="1E3A8A")
    font_header = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    font_body = Font(name="Segoe UI", size=10)
    font_conflict = Font(name="Segoe UI", size=10, bold=True, color="991B1B")
    fill_header = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    fill_zebra = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    fill_conflict = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
    fill_success = PatternFill(start_color="ECFDF5", end_color="ECFDF5", fill_type="solid")
    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center")
    thin_border = Border(left=Side(style='thin', color='CBD5E1'), right=Side(style='thin', color='CBD5E1'), top=Side(style='thin', color='CBD5E1'), bottom=Side(style='thin', color='CBD5E1'))

    ws_ff = wb.active
    ws_ff.title = "FIRST & FOLLOW Sets"
    ws_ff.append([])
    ws_ff.cell(row=2, column=2, value="Grammar Analysis - FIRST and FOLLOW Sets").font = font_title
    ws_ff.append([])
    headers_ff = ["Non-terminal", "FIRST Set", "FOLLOW Set"]
    for col_idx, h in enumerate(headers_ff, start=2):
        cell = ws_ff.cell(row=4, column=col_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = align_center
        cell.border = thin_border
    ws_ff.row_dimensions[4].height = 25
    current_row = 5
    for idx, nt in enumerate(non_terminals_list):
        row_values = [nt, "{" + ", ".join(first_sets.get(nt, [])) + "}", "{" + ", ".join(follow_sets.get(nt, [])) + "}"]
        for col_idx, val in enumerate(row_values, start=2):
            cell = ws_ff.cell(row=current_row, column=col_idx, value=val)
            cell.font = font_body
            cell.border = thin_border
            cell.alignment = align_center if col_idx == 2 else align_left
            if idx % 2 == 1:
                cell.fill = fill_zebra
        ws_ff.row_dimensions[current_row].height = 20
        current_row += 1
    for col in ws_ff.columns:
        if col[0].column == 1:
            continue
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = openpyxl.utils.get_column_letter(col[0].column)
        ws_ff.column_dimensions[col_letter].width = max(max_len + 5, 15)

    ws_table = wb.create_sheet(title="LL(1) Parsing Table")
    ws_table.append([])
    ws_table.cell(row=2, column=2, value="LL(1) Parsing Table").font = font_title
    ws_table.append([])
    term_cols = sorted(list(terminals)) + ["$"]
    headers_table = ["Non-terminal"] + term_cols
    for col_idx, h in enumerate(headers_table, start=2):
        cell = ws_table.cell(row=4, column=col_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = align_center
        cell.border = thin_border
    ws_table.row_dimensions[4].height = 25
    current_row = 5
    for row_idx, nt in enumerate(non_terminals_list):
        cell = ws_table.cell(row=current_row, column=2, value=nt)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = align_center
        cell.border = thin_border
        for col_idx, term in enumerate(term_cols, start=3):
            cell_prods = table.get(nt, {}).get(term, [])
            cell = ws_table.cell(row=current_row, column=col_idx)
            cell.border = thin_border
            cell.alignment = align_center
            if not cell_prods:
                cell.value = ""
            elif len(cell_prods) == 1:
                prod_str = " ".join(cell_prods[0])
                cell.value = f"{nt} -> {prod_str}"
                cell.font = font_body
                cell.fill = fill_success
            else:
                prod_strs = [f"{nt}->{' '.join(p)}" for p in cell_prods]
                cell.value = "CONFLICT: " + " | ".join(prod_strs)
                cell.font = font_conflict
                cell.fill = fill_conflict
        ws_table.row_dimensions[current_row].height = 24
        current_row += 1
    for col in ws_table.columns:
        if col[0].column == 1:
            continue
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = openpyxl.utils.get_column_letter(col[0].column)
        ws_table.column_dimensions[col_letter].width = max(max_len + 4, 15)

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer


# ============================================================
# FASTAPI APP
# ============================================================

app = FastAPI(title="Grammar Explorer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class GrammarRequest(BaseModel):
    grammar: str

class SimulationRequest(BaseModel):
    grammar: str
    test_string: str

@app.post("/api/analyze")
def analyze_grammar(req: GrammarRequest):
    try:
        non_terminals_list, non_terminals, terminals, productions, start_symbol = parse_grammar(req.grammar)
        if not start_symbol:
            raise HTTPException(status_code=400, detail="Invalid grammar format.")

        rec_res = eliminate_left_recursion(non_terminals_list, non_terminals, terminals, productions, start_symbol)

        rec_grammar_text = ""
        for nt, prods in rec_res["transformed_grammar"].items():
            rec_grammar_text += f"{nt} -> {' | '.join(prods)}\n"
        nt_list_rec, nt_set_rec, t_set_rec, prod_rec, start_rec = parse_grammar(rec_grammar_text)

        fact_res = left_factor_grammar(nt_list_rec, nt_set_rec, t_set_rec, prod_rec, start_rec)

        final_grammar_text = ""
        for nt, prods in fact_res["transformed_grammar"].items():
            final_grammar_text += f"{nt} -> {' | '.join(prods)}\n"
        nt_list_final, nt_set_final, t_set_final, prod_final, start_final = parse_grammar(final_grammar_text)

        first_sets, follow_sets = get_first_follow_report(nt_set_final, t_set_final, prod_final, start_final)
        table, conflicts, is_ll1 = build_ll1_parsing_table(nt_set_final, t_set_final, prod_final, first_sets, follow_sets)

        table_serializable = {}
        for nt, row in table.items():
            table_serializable[nt] = {}
            for term, prods in row.items():
                table_serializable[nt][term] = [" ".join(p) for p in prods]

        return {
            "parsed_grammar": {"non_terminals": non_terminals_list, "terminals": list(terminals), "start_symbol": start_symbol, "productions": {k: [" ".join(p) for p in v] for k, v in productions.items()}},
            "left_recursion": rec_res,
            "left_factoring": fact_res,
            "final_grammar": {"non_terminals": nt_list_final, "terminals": list(t_set_final), "start_symbol": start_final, "productions": {k: [" ".join(p) for p in v] for k, v in prod_final.items()}},
            "first_sets": first_sets,
            "follow_sets": follow_sets,
            "parsing_table": table_serializable,
            "conflicts": conflicts,
            "is_ll1": is_ll1
        }
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=f"Error analyzing grammar: {str(e)}")

@app.post("/api/parse-simulate")
def parse_simulate(req: SimulationRequest):
    try:
        non_terminals_list, non_terminals, terminals, productions, start_symbol = parse_grammar(req.grammar)
        if not start_symbol:
            raise HTTPException(status_code=400, detail="Invalid grammar format.")

        rec_res = eliminate_left_recursion(non_terminals_list, non_terminals, terminals, productions, start_symbol)
        rec_grammar_text = "\n".join(f"{nt} -> {' | '.join(prods)}" for nt, prods in rec_res["transformed_grammar"].items())
        nt_list_rec, nt_set_rec, t_set_rec, prod_rec, start_rec = parse_grammar(rec_grammar_text)

        fact_res = left_factor_grammar(nt_list_rec, nt_set_rec, t_set_rec, prod_rec, start_rec)
        final_grammar_text = "\n".join(f"{nt} -> {' | '.join(prods)}" for nt, prods in fact_res["transformed_grammar"].items())
        nt_list_final, nt_set_final, t_set_final, prod_final, start_final = parse_grammar(final_grammar_text)

        first_sets_raw, follow_sets_raw = get_first_follow_report(nt_set_final, t_set_final, prod_final, start_final)
        first_sets = {k: set(v) for k, v in first_sets_raw.items()}
        follow_sets = {k: set(v) for k, v in follow_sets_raw.items()}
        table, _, _ = build_ll1_parsing_table(nt_set_final, t_set_final, prod_final, first_sets, follow_sets)

        sim_res = simulate_ll1_parser(nt_set_final, t_set_final, prod_final, table, start_final, req.test_string)
        return sim_res
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation error: {str(e)}")

@app.post("/api/export/excel")
def export_excel(req: GrammarRequest):
    try:
        non_terminals_list, non_terminals, terminals, productions, start_symbol = parse_grammar(req.grammar)
        rec_res = eliminate_left_recursion(non_terminals_list, non_terminals, terminals, productions, start_symbol)
        rec_grammar_text = "\n".join(f"{nt} -> {' | '.join(prods)}" for nt, prods in rec_res["transformed_grammar"].items())
        nt_list_rec, nt_set_rec, t_set_rec, prod_rec, start_rec = parse_grammar(rec_grammar_text)
        fact_res = left_factor_grammar(nt_list_rec, nt_set_rec, t_set_rec, prod_rec, start_rec)
        final_grammar_text = "\n".join(f"{nt} -> {' | '.join(prods)}" for nt, prods in fact_res["transformed_grammar"].items())
        nt_list_final, nt_set_final, t_set_final, prod_final, start_final = parse_grammar(final_grammar_text)
        first_sets_raw, follow_sets_raw = get_first_follow_report(nt_set_final, t_set_final, prod_final, start_final)
        first_sets = {k: set(v) for k, v in first_sets_raw.items()}
        follow_sets = {k: set(v) for k, v in follow_sets_raw.items()}
        table, conflicts, _ = build_ll1_parsing_table(nt_set_final, t_set_final, prod_final, first_sets, follow_sets)
        excel_buffer = generate_grammar_excel(nt_list_final, t_set_final, first_sets_raw, follow_sets_raw, table, conflicts)
        return StreamingResponse(excel_buffer, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": "attachment; filename=grammar_analysis.xlsx"})
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Excel export error: {str(e)}")

# Vercel serverless handler
handler = Mangum(app, lifespan="off")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
