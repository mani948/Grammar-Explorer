import re
from typing import List, Dict, Set, Tuple

def parse_grammar(text: str) -> Tuple[List[str], Set[str], Set[str], Dict[str, List[List[str]]], str]:
    """
    Parses a context-free grammar from plain text.
    Returns:
        non_terminals_list: Ordered list of non-terminals as they appear.
        non_terminals: Set of non-terminal symbols.
        terminals: Set of terminal symbols.
        productions: Dict mapping non-terminals to list of symbol lists.
        start_symbol: The start symbol (first LHS found).
    """
    productions: Dict[str, List[List[str]]] = {}
    non_terminals_list: List[str] = []
    non_terminals: Set[str] = set()
    terminals: Set[str] = set()
    start_symbol = ""

    lines = text.strip().split("\n")
    
    # First pass: identify LHS non-terminals to build the non-terminals set
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("//"):
            continue
        
        # Match separators: ::=, ->, =, or :
        parts = re.split(r'::=|->|=Right|->|:|=', line, maxsplit=1)
        if len(parts) < 2:
            # Let's see if we can split by a simple space arrow
            parts = re.split(r'\s+->\s+|\s+::=\s+', line, maxsplit=1)
            if len(parts) < 2:
                continue
        
        lhs = parts[0].strip()
        if not lhs:
            continue
        
        # LHS is always a non-terminal
        non_terminals.add(lhs)
        if lhs not in non_terminals_list:
            non_terminals_list.append(lhs)
        if not start_symbol:
            start_symbol = lhs

    # Second pass: Parse rules and extract RHS symbols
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
        
        # Split alternatives by '|'
        alternatives = [alt.strip() for alt in rhs_raw.split("|")]
        
        if lhs not in productions:
            productions[lhs] = []
            
        for alt in alternatives:
            # Split symbols by space
            symbols = [sym.strip() for sym in alt.split() if sym.strip()]
            
            # If the alternative is empty, or explicitly 'ε', 'epsilon', 'e', or 'lambda', treat as epsilon
            is_eps = False
            if not symbols:
                is_eps = True
            elif len(symbols) == 1:
                val = symbols[0].lower()
                if val in ("ε", "epsilon", "lambda", "empty"):
                    is_eps = True
                elif val == "e":
                    # Treat 'e' as epsilon ONLY if it is not a non-terminal symbol (like E)
                    if "e" not in non_terminals and "E" not in non_terminals:
                        is_eps = True
            
            if is_eps:
                symbols = ["ε"]
                
            productions[lhs].append(symbols)
            
            # Identify other symbols
            for sym in symbols:
                if sym == "ε":
                    continue
                # If a symbol starts with uppercase, or has been identified as LHS, it's a non-terminal
                # Otherwise, it's a terminal
                if sym[0].isupper() or sym in non_terminals:
                    non_terminals.add(sym)
                    if sym not in non_terminals_list:
                        non_terminals_list.append(sym)
                else:
                    terminals.add(sym)

    # Clean up non_terminals and terminals:
    # Terminals should not contain non-terminals
    terminals = terminals - non_terminals

    return non_terminals_list, non_terminals, terminals, productions, start_symbol
