from typing import List, Dict, Set, Any, Tuple
from first_follow import compute_first_of_sequence

def build_ll1_parsing_table(
    non_terminals: Set[str],
    terminals: Set[str],
    productions: Dict[str, List[List[str]]],
    first_sets: Dict[str, Set[str]],
    follow_sets: Dict[str, Set[str]]
) -> Tuple[Dict[str, Dict[str, List[List[str]]]], List[Dict[str, Any]], bool]:
    """
    Builds the LL(1) parsing table.
    Returns:
        table: Dict mapping non_terminal -> terminal -> list of productions
        conflicts: List of conflict details, each is a dict with non_terminal, terminal, and productions
        is_ll1: Boolean indicating whether the grammar is LL(1) (has no conflicts)
    """
    # Columns of the table: all terminals + '$' (epsilon is never a column)
    columns = sorted(list(terminals)) + ["$"]
    
    # Initialize the table
    # table[A][a] will store a list of productions (represented as lists of symbols)
    table: Dict[str, Dict[str, List[List[str]]]] = {
        nt: {col: [] for col in columns} for nt in non_terminals
    }
    
    conflicts = []
    is_ll1 = True
    
    for A in non_terminals:
        for prod in productions.get(A, []):
            # Compute FIRST(prod)
            # Make sure we convert first_sets values back to Sets if they are lists
            first_sets_actual = {k: set(v) for k, v in first_sets.items()}
            prod_first = compute_first_of_sequence(prod, first_sets_actual, non_terminals, terminals)
            
            # Rule 1: For each terminal a in FIRST(prod), add A -> prod to M[A, a]
            for a in prod_first:
                if a != "ε":
                    if a in table[A]:
                        table[A][a].append(prod)
                        
            # Rule 2: If ε is in FIRST(prod), add A -> prod to M[A, b] for each b in FOLLOW(A)
            if "ε" in prod_first:
                follow_A = follow_sets.get(A, set())
                for b in follow_A:
                    if b in table[A]:
                        # Avoid duplicating if already added (should not happen if grammar is well-formed,
                        # but let's check just in case)
                        if prod not in table[A][b]:
                            table[A][b].append(prod)

    # Detect conflicts
    for A in non_terminals:
        for col in columns:
            prods_in_cell = table[A][col]
            if len(prods_in_cell) > 1:
                is_ll1 = False
                conflicts.append({
                    "non_terminal": A,
                    "terminal": col,
                    "productions": [" ".join(p) for p in prods_in_cell]
                })

    return table, conflicts, is_ll1
