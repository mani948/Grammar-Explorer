from typing import List, Dict, Set, Tuple

def compute_first_sets(
    non_terminals: Set[str],
    terminals: Set[str],
    productions: Dict[str, List[List[str]]]
) -> Dict[str, Set[str]]:
    """
    Computes FIRST sets for all non-terminals using fixed-point iteration.
    """
    first: Dict[str, Set[str]] = {nt: set() for nt in non_terminals}
    
    # Base case for terminals: FIRST(t) = {t}
    # (We can keep this implicitly, but let's make a helper to compute FIRST of any symbol)
    def get_symbol_first(symbol: str) -> Set[str]:
        if symbol == "ε":
            return {"ε"}
        if symbol in terminals:
            return {symbol}
        if symbol in non_terminals:
            return first[symbol]
        return {symbol}  # Fallback for unrecognized terminals

    changed = True
    iterations = 0
    max_iterations = 100
    
    while changed and iterations < max_iterations:
        changed = False
        iterations += 1
        
        for nt in non_terminals:
            current_first = first[nt]
            new_first = set(current_first) # Copy
            
            for prod in productions.get(nt, []):
                # If production is A -> ε, add ε to FIRST(A)
                if prod == ["ε"] or not prod:
                    new_first.add("ε")
                    continue
                
                # For A -> Y1 Y2 ... Yk
                all_have_epsilon = True
                for symbol in prod:
                    symbol_first = get_symbol_first(symbol)
                    
                    # Add FIRST(Y_i) \ {ε} to FIRST(A)
                    new_first.update(symbol_first - {"ε"})
                    
                    # If ε is not in FIRST(Y_i), then stop and don't add ε to FIRST(A)
                    if "ε" not in symbol_first:
                        all_have_epsilon = False
                        break
                
                # If all Y1...Yk contain ε, add ε to FIRST(A)
                if all_have_epsilon:
                    new_first.add("ε")
            
            if new_first != current_first:
                first[nt] = new_first
                changed = True
                
    return first

def compute_first_of_sequence(
    sequence: List[str],
    first_sets: Dict[str, Set[str]],
    non_terminals: Set[str],
    terminals: Set[str]
) -> Set[str]:
    """
    Computes the FIRST set of a sequence of symbols (e.g. FIRST(alpha)).
    """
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
            # Unidentified terminal
            result.add(symbol)
            all_have_epsilon = False
            break
            
    if all_have_epsilon:
        result.add("ε")
        
    return result

def compute_follow_sets(
    non_terminals: Set[str],
    terminals: Set[str],
    productions: Dict[str, List[List[str]]],
    start_symbol: str,
    first_sets: Dict[str, Set[str]]
) -> Dict[str, Set[str]]:
    """
    Computes FOLLOW sets for all non-terminals.
    """
    follow: Dict[str, Set[str]] = {nt: set() for nt in non_terminals}
    
    # Rule 1: Add $ to FOLLOW(Start Symbol)
    if start_symbol in follow:
        follow[start_symbol].add("$")
        
    changed = True
    iterations = 0
    max_iterations = 100
    
    while changed and iterations < max_iterations:
        changed = False
        iterations += 1
        
        for nt in non_terminals:
            for prod in productions.get(nt, []):
                if prod == ["ε"]:
                    continue
                    
                # Scan symbols in production to find non-terminals B
                for i, symbol in enumerate(prod):
                    if symbol in non_terminals:
                        B = symbol
                        beta = prod[i+1:]
                        
                        # Rule 2: If A -> alpha B beta, add FIRST(beta) \ {ε} to FOLLOW(B)
                        beta_first = compute_first_of_sequence(beta, first_sets, non_terminals, terminals)
                        B_follow = follow[B]
                        new_follow = set(B_follow)
                        
                        new_follow.update(beta_first - {"ε"})
                        
                        # Rule 3: If A -> alpha B or A -> alpha B beta where ε is in FIRST(beta),
                        # add FOLLOW(A) to FOLLOW(B)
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
    """Runs first and follow algorithms and returns sorted list versions for display."""
    first = compute_first_sets(non_terminals, terminals, productions)
    follow = compute_follow_sets(non_terminals, terminals, productions, start_symbol, first)
    
    first_sorted = {k: sorted(list(v)) for k, v in first.items()}
    follow_sorted = {k: sorted(list(v)) for k, v in follow.items()}
    
    return first_sorted, follow_sorted
