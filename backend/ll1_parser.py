from typing import List, Dict, Set, Any, Tuple
import copy

def tokenize_input(text: str, terminals: Set[str]) -> List[str]:
    """
    Tokenizes input string. If space-separated, splits by space.
    Otherwise, performs greedy matching against known terminals.
    """
    text = text.strip()
    if not text:
        return []
        
    # Check if there are spaces. If so, split by spaces
    if " " in text:
        return [t for t in text.split() if t]
        
    # Greedy character-by-character/terminal matching
    tokens = []
    i = 0
    n = len(text)
    
    # Sort terminals by length descending to match longest terminal first (e.g. "id" before "i")
    sorted_terminals = sorted(list(terminals), key=len, reverse=True)
    
    while i < n:
        # Skip whitespace if any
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
            # Fallback: if it's a word, grab the word; otherwise, grab single char
            word_match = p = i
            while p < n and text[p].isalnum():
                p += 1
            if p > i:
                tokens.append(text[i:p])
                i = p
            else:
                tokens.append(text[i])
                i += 1
                
    return tokens

def layout_tree(nodes: List[Dict[str, Any]], edges: List[Dict[str, Any]], root_id: str) -> None:
    """
    Computes hierarchical (x, y) coordinates for the parse tree nodes.
    Leaf nodes are positioned sequentially, parent nodes are centered above their children.
    """
    if not nodes:
        return
        
    # Build child map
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
            child_xs = []
            for child in children:
                child_xs.append(dfs(child, depth + 1))
            x = sum(child_xs) / len(child_xs)
            positions[node_id] = (x, y)
            return x

    if root_id in children_map:
        dfs(root_id, 0)
        
    # Update node positions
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
    """
    Simulates the LL(1) parsing algorithm step-by-step.
    """
    tokens = tokenize_input(input_text, terminals)
    input_tokens = tokens + ["$"]
    
    # Stack stores tuples: (symbol, node_id)
    # Start symbol has root node
    root_node_id = "node_0"
    stack: List[Tuple[str, str]] = [("$", "node_eof"), (start_symbol, root_node_id)]
    
    nodes: List[Dict[str, Any]] = [
        {
            "id": root_node_id,
            "data": {"label": start_symbol},
            "position": {"x": 0, "y": 0},
            "style": {"background": "#8B5CF6", "color": "white", "border": "1px solid #7C3AED"}
        }
    ]
    edges: List[Dict[str, Any]] = []
    node_counter = 1
    
    steps = []
    pointer = 0
    status = "running"
    
    # Record initial state
    layout_tree(nodes, edges, root_node_id)
    steps.append({
        "step_number": 0,
        "stack": [sym for sym, _ in stack],
        "remaining_input": input_tokens[pointer:],
        "input_pointer": pointer,
        "action": "Initialize parser stack with start symbol.",
        "tree_nodes": copy.deepcopy(nodes),
        "tree_edges": copy.deepcopy(edges),
        "status": "running"
    })
    
    step_num = 1
    max_steps = 200 # Avoid infinite loops on bad input or grammar conflicts
    
    while len(stack) > 0 and step_num < max_steps:
        # Check EOF
        X, x_node_id = stack[-1]
        a = input_tokens[pointer]
        
        # If X is EOF marker and a is EOF marker, we succeed
        if X == "$" and a == "$":
            stack.pop() # Remove $
            steps.append({
                "step_number": step_num,
                "stack": [sym for sym, _ in stack],
                "remaining_input": input_tokens[pointer:],
                "input_pointer": pointer,
                "action": "Parsing successful! Input accepted.",
                "tree_nodes": copy.deepcopy(nodes),
                "tree_edges": copy.deepcopy(edges),
                "status": "success"
            })
            status = "success"
            break
            
        elif X in terminals or X == "$":
            # X is terminal
            if X == a:
                stack.pop()
                pointer += 1
                
                # Style the matched node green/blue
                for node in nodes:
                    if node["id"] == x_node_id:
                        node["style"] = {"background": "#10B981", "color": "white", "border": "1px solid #059669"}
                        
                layout_tree(nodes, edges, root_node_id)
                steps.append({
                    "step_number": step_num,
                    "stack": [sym for sym, _ in stack],
                    "remaining_input": input_tokens[pointer:],
                    "input_pointer": pointer,
                    "action": f"Match terminal '{a}'.",
                    "tree_nodes": copy.deepcopy(nodes),
                    "tree_edges": copy.deepcopy(edges),
                    "status": "running"
                })
                step_num += 1
            else:
                steps.append({
                    "step_number": step_num,
                    "stack": [sym for sym, _ in stack],
                    "remaining_input": input_tokens[pointer:],
                    "input_pointer": pointer,
                    "action": f"Syntax Error: Expected '{X}', found '{a}'.",
                    "tree_nodes": copy.deepcopy(nodes),
                    "tree_edges": copy.deepcopy(edges),
                    "status": "error"
                })
                status = "error"
                break
        else:
            # X is non-terminal
            # Look up table
            cell = table.get(X, {}).get(a, [])
            if not cell:
                steps.append({
                    "step_number": step_num,
                    "stack": [sym for sym, _ in stack],
                    "remaining_input": input_tokens[pointer:],
                    "input_pointer": pointer,
                    "action": f"Syntax Error: No transition in table for '{X}' on input '{a}'.",
                    "tree_nodes": copy.deepcopy(nodes),
                    "tree_edges": copy.deepcopy(edges),
                    "status": "error"
                })
                status = "error"
                break
            else:
                # If conflict, pick first rule but report conflict
                chosen_prod = cell[0]
                rule_str = f"{X} -> {' '.join(chosen_prod)}"
                action_text = f"Expand non-terminal '{X}' using rule '{rule_str}'."
                
                if len(cell) > 1:
                    action_text = f"Conflict detected! Multiple rules in M[{X}, {a}]. Using first: '{rule_str}'."
                
                stack.pop() # Pop X
                
                # Push production to stack in reverse, create nodes/edges
                # If production is epsilon, we just add an epsilon node in the tree and push nothing
                if chosen_prod == ["ε"]:
                    eps_node_id = f"node_{node_counter}"
                    node_counter += 1
                    nodes.append({
                        "id": eps_node_id,
                        "data": {"label": "ε"},
                        "position": {"x": 0, "y": 0},
                        "style": {"background": "#4B5563", "color": "white", "border": "1px solid #374151"}
                    })
                    edges.append({
                        "id": f"edge_{x_node_id}_{eps_node_id}",
                        "source": x_node_id,
                        "target": eps_node_id,
                        "animated": True
                    })
                else:
                    # Create children nodes
                    child_ids = []
                    for symbol in chosen_prod:
                        child_id = f"node_{node_counter}"
                        node_counter += 1
                        child_ids.append(child_id)
                        
                        # Style: terminals get green-ish, non-terminals get blue-ish
                        bg = "#3B82F6" if symbol in non_terminals else "#10B981"
                        border = "#2563EB" if symbol in non_terminals else "#059669"
                        
                        nodes.append({
                            "id": child_id,
                            "data": {"label": symbol},
                            "position": {"x": 0, "y": 0},
                            "style": {"background": bg, "color": "white", "border": f"1px solid {border}"}
                        })
                        edges.append({
                            "id": f"edge_{x_node_id}_{child_id}",
                            "source": x_node_id,
                            "target": child_id,
                            "animated": True
                        })
                        
                    # Push child symbols in reverse order
                    for symbol, child_id in zip(reversed(chosen_prod), reversed(child_ids)):
                        stack.append((symbol, child_id))
                
                layout_tree(nodes, edges, root_id=root_node_id)
                steps.append({
                    "step_number": step_num,
                    "stack": [sym for sym, _ in stack],
                    "remaining_input": input_tokens[pointer:],
                    "input_pointer": pointer,
                    "action": action_text,
                    "tree_nodes": copy.deepcopy(nodes),
                    "tree_edges": copy.deepcopy(edges),
                    "status": "running"
                })
                step_num += 1
                
    if step_num >= max_steps and status == "running":
        steps.append({
            "step_number": step_num,
            "stack": [sym for sym, _ in stack],
            "remaining_input": input_tokens[pointer:],
            "input_pointer": pointer,
            "action": "Parser simulation timed out (possible cycle or infinite loop).",
            "tree_nodes": copy.deepcopy(nodes),
            "tree_edges": copy.deepcopy(edges),
            "status": "error"
        })
        status = "error"
        
    return {
        "tokens": tokens,
        "steps": steps,
        "status": status
    }
