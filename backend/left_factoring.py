from typing import List, Dict, Set, Tuple, Any
import copy

def get_unique_non_terminal(base: str, existing: Set[str]) -> str:
    """Generates a unique non-terminal symbol by appending primes (')."""
    new_symbol = base + "'"
    while new_symbol in existing:
        new_symbol += "'"
    return new_symbol

def common_prefix_len(p1: List[str], p2: List[str]) -> int:
    """Returns the length of the common prefix of two productions."""
    i = 0
    while i < len(p1) and i < len(p2) and p1[i] == p2[i]:
        i += 1
    return i

def find_best_prefix(prods: List[List[str]]) -> Tuple[List[str], List[int]]:
    """
    Finds the longest common prefix shared by at least two productions.
    Returns:
        prefix: List of symbols forming the prefix.
        indices: Indices of productions in 'prods' that share this prefix.
    """
    best_prefix: List[str] = []
    best_indices: List[int] = []
    
    n = len(prods)
    for i in range(n):
        for j in range(i + 1, n):
            p1 = prods[i]
            p2 = prods[j]
            # Avoid prefixing empty/epsilon rules
            if p1 == ["ε"] or p2 == ["ε"]:
                continue
                
            prefix_len = common_prefix_len(p1, p2)
            if prefix_len > 0:
                prefix = p1[:prefix_len]
                # Find all productions sharing this exact prefix
                indices = []
                for k in range(n):
                    if prods[k] != ["ε"] and len(prods[k]) >= prefix_len and prods[k][:prefix_len] == prefix:
                        indices.append(k)
                        
                # We prefer a longer prefix, or if same length, one that groups more productions
                if (len(prefix) > len(best_prefix)) or \
                   (len(prefix) == len(best_prefix) and len(indices) > len(best_indices)):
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
    """
    Left-factors the grammar.
    Returns:
        'original_grammar': Dict of original productions
        'transformed_grammar': Dict of final productions
        'steps': List of step details for animation
        'diff': Mappings showing added/removed rules for UI coloring
    """
    original_grammar = copy.deepcopy(productions)
    current_productions = copy.deepcopy(productions)
    current_non_terminals = set(non_terminals)
    current_non_terminals_list = list(non_terminals_list)
    
    steps = []
    steps.append({
        "type": "start",
        "description": "Original grammar loaded. Starting left factoring.",
        "grammar": copy.deepcopy(current_productions)
    })
    
    changed = True
    iterations = 0
    max_iterations = 50  # Prevent infinite loops in edge cases
    
    while changed and iterations < max_iterations:
        changed = False
        # Find a non-terminal with common prefixes
        for nt in list(current_non_terminals_list):
            prods = current_productions.get(nt, [])
            if len(prods) < 2:
                continue
                
            prefix, indices = find_best_prefix(prods)
            if prefix:
                # We found a common prefix!
                changed = True
                iterations += 1
                
                # Create a new non-terminal symbol
                nt_prime = get_unique_non_terminal(nt, current_non_terminals)
                current_non_terminals.add(nt_prime)
                current_non_terminals_list.append(nt_prime)
                
                prefix_str = " ".join(prefix)
                
                # Separate productions: those matching the prefix vs. others
                matching_prods = [prods[idx] for idx in indices]
                other_prods = [prods[k] for k in range(len(prods)) if k not in indices]
                
                # New rules for nt_prime: strip the prefix
                new_nt_prime_prods = []
                for p in matching_prods:
                    rem = p[len(prefix):]
                    if not rem:
                        new_nt_prime_prods.append(["ε"])
                    else:
                        new_nt_prime_prods.append(rem)
                        
                # Update nt rules: replace matching ones with prefix + nt_prime
                new_nt_prods = other_prods + [prefix + [nt_prime]]
                
                current_productions[nt] = new_nt_prods
                current_productions[nt_prime] = new_nt_prime_prods
                
                steps.append({
                    "type": "factoring_step",
                    "description": f"Left factored non-terminal '{nt}' on common prefix '{prefix_str}' by introducing '{nt_prime}'.",
                    "grammar": copy.deepcopy(current_productions)
                })
                # Break out to re-scan from the beginning with updated grammar
                break

    # Prepare diff details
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
