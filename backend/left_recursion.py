from typing import List, Dict, Set, Tuple, Any
import copy

def get_unique_non_terminal(base: str, existing: Set[str]) -> str:
    """Generates a unique non-terminal symbol by appending primes (')."""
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
    """
    Eliminates direct and indirect left recursion from the grammar.
    Returns a dictionary with:
        'original_grammar': Dict of original productions
        'transformed_grammar': Dict of final productions
        'steps': List of step descriptions for animation
        'diff': Mappings showing added/removed rules for UI coloring
    """
    original_grammar = copy.deepcopy(productions)
    current_productions = copy.deepcopy(productions)
    current_non_terminals_list = list(non_terminals_list)
    current_non_terminals = set(non_terminals)
    
    steps = []
    
    # Store history for comparison
    steps.append({
        "type": "start",
        "description": "Original grammar loaded. Starting left recursion elimination.",
        "grammar": copy.deepcopy(current_productions)
    })

    # Standard Algorithm: page 212 of Dragon Book (2nd Edition)
    n = len(current_non_terminals_list)
    for i in range(n):
        ai = current_non_terminals_list[i]
        
        # 1. Eliminate indirect recursion by substituting A_j productions into A_i
        for j in range(i):
            aj = current_non_terminals_list[j]
            # Find productions of form Ai -> Aj alpha
            has_indirect = False
            new_rules_for_ai = []
            
            for prod in current_productions[ai]:
                if prod and prod[0] == aj:
                    has_indirect = True
                    alpha = prod[1:]
                    # Substitute each of Aj's productions
                    for aj_prod in current_productions[aj]:
                        if aj_prod == ["ε"]:
                            new_rules_for_ai.append(alpha if alpha else ["ε"])
                        else:
                            new_rules_for_ai.append(aj_prod + alpha)
                else:
                    new_rules_for_ai.append(prod)
            
            if has_indirect:
                current_productions[ai] = new_rules_for_ai
                steps.append({
                    "type": "indirect_elimination",
                    "description": f"Substituted {aj} productions into {ai} to eliminate indirect recursion.",
                    "grammar": copy.deepcopy(current_productions)
                })

        # 2. Eliminate direct left recursion for Ai
        recursives = []
        non_recursives = []
        for prod in current_productions[ai]:
            if prod and prod[0] == ai:
                recursives.append(prod[1:])
            else:
                non_recursives.append(prod)
        
        if recursives:
            # We have direct left recursion on Ai
            ai_prime = get_unique_non_terminal(ai, current_non_terminals)
            current_non_terminals.add(ai_prime)
            current_non_terminals_list.append(ai_prime)
            
            # If there are no non-recursives, Ai must derive Ai' directly (avoid empty list)
            if not non_recursives:
                non_recursives = [["ε"]]
            
            # Ai -> beta Ai'
            new_ai_prods = []
            for beta in non_recursives:
                if beta == ["ε"]:
                    new_ai_prods.append([ai_prime])
                else:
                    new_ai_prods.append(beta + [ai_prime])
            current_productions[ai] = new_ai_prods
            
            # Ai' -> alpha Ai' | ε
            new_ai_prime_prods = []
            for alpha in recursives:
                if alpha == ["ε"] or not alpha:
                    new_ai_prime_prods.append([ai_prime])
                else:
                    new_ai_prime_prods.append(alpha + [ai_prime])
            new_ai_prime_prods.append(["ε"])
            
            current_productions[ai_prime] = new_ai_prime_prods
            
            steps.append({
                "type": "direct_elimination",
                "description": f"Eliminated direct left recursion on {ai} by introducing new non-terminal {ai_prime}.",
                "grammar": copy.deepcopy(current_productions)
            })

    # Prepare diff details for the UI (red/green highlight)
    diff = {}
    
    # All non-terminals across both
    all_nt = set(original_grammar.keys()).union(set(current_productions.keys()))
    for nt in all_nt:
        orig = original_grammar.get(nt, [])
        trans = current_productions.get(nt, [])
        
        # Compare productions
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
            
        diff[nt] = {
            "status": status,
            "original": orig_str_list,
            "transformed": trans_str_list,
            "removed": removed,
            "added": added
        }

    return {
        "original_grammar": {k: [" ".join(p) for p in v] for k, v in original_grammar.items()},
        "transformed_grammar": {k: [" ".join(p) for p in v] for k, v in current_productions.items()},
        "non_terminals": list(current_non_terminals),
        "terminals": list(terminals),
        "steps": steps,
        "diff": diff
    }
