import sys
import os

# Ensure the api/ directory is in Python path so sibling modules can be imported
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from mangum import Mangum
import io

# Import local modules
from grammar_parser import parse_grammar
from left_recursion import eliminate_left_recursion
from left_factoring import left_factor_grammar
from first_follow import get_first_follow_report
from parsing_table import build_ll1_parsing_table
from ll1_parser import simulate_ll1_parser
from export_excel import generate_grammar_excel

app = FastAPI(title="Grammar Explorer API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For development, we allow all origins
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
    """
    Parses and runs the entire analysis pipeline on a grammar:
    1. Parse
    2. Left Recursion Elimination
    3. Left Factoring
    4. FIRST/FOLLOW sets calculation
    5. LL(1) Table generation and conflict detection
    """
    try:
        non_terminals_list, non_terminals, terminals, productions, start_symbol = parse_grammar(req.grammar)
        
        if not start_symbol:
            raise HTTPException(status_code=400, detail="Invalid grammar format. Please define at least one production rule.")
            
        # Left Recursion Elimination
        rec_res = eliminate_left_recursion(
            non_terminals_list, non_terminals, terminals, productions, start_symbol
        )
        
        # Left Factoring (run on original grammar or recursion-eliminated grammar?
        # Standard compiler design does left recursion elimination first, then left factoring on the result.
        # Let's run left factoring on the recursion-eliminated grammar!
        # First, parse the recursion-eliminated grammar as text to get clean structures
        rec_grammar_text = ""
        for nt, prods in rec_res["transformed_grammar"].items():
            rec_grammar_text += f"{nt} -> {' | '.join(prods)}\n"
            
        nt_list_rec, nt_set_rec, t_set_rec, prod_rec, start_rec = parse_grammar(rec_grammar_text)
        
        fact_res = left_factor_grammar(
            nt_list_rec, nt_set_rec, t_set_rec, prod_rec, start_rec
        )
        
        # Final transformed grammar from recursion elimination + factoring
        final_grammar_text = ""
        for nt, prods in fact_res["transformed_grammar"].items():
            final_grammar_text += f"{nt} -> {' | '.join(prods)}\n"
            
        nt_list_final, nt_set_final, t_set_final, prod_final, start_final = parse_grammar(final_grammar_text)
        
        # FIRST/FOLLOW sets on final grammar
        first_sets, follow_sets = get_first_follow_report(
            nt_set_final, t_set_final, prod_final, start_final
        )
        
        # LL(1) Table on final grammar
        table, conflicts, is_ll1 = build_ll1_parsing_table(
            nt_set_final, t_set_final, prod_final, first_sets, follow_sets
        )
        
        # Format the table for JSON serialization (convert sets/lists inside table cells)
        table_serializable = {}
        for nt, row in table.items():
            table_serializable[nt] = {}
            for term, prods in row.items():
                table_serializable[nt][term] = [" ".join(p) for p in prods]

        return {
            "parsed_grammar": {
                "non_terminals": non_terminals_list,
                "terminals": list(terminals),
                "start_symbol": start_symbol,
                "productions": {k: [" ".join(p) for p in v] for k, v in productions.items()}
            },
            "left_recursion": rec_res,
            "left_factoring": fact_res,
            "final_grammar": {
                "non_terminals": nt_list_final,
                "terminals": list(t_set_final),
                "start_symbol": start_final,
                "productions": {k: [" ".join(p) for p in v] for k, v in prod_final.items()}
            },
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
    """
    Parses a grammar, runs analysis, and simulates parsing a test string step-by-step.
    """
    try:
        # 1. Parse and run full pipeline to get the final grammar and parsing table
        non_terminals_list, non_terminals, terminals, productions, start_symbol = parse_grammar(req.grammar)
        
        if not start_symbol:
            raise HTTPException(status_code=400, detail="Invalid grammar format.")

        # Eliminate left recursion
        rec_res = eliminate_left_recursion(
            non_terminals_list, non_terminals, terminals, productions, start_symbol
        )
        rec_grammar_text = ""
        for nt, prods in rec_res["transformed_grammar"].items():
            rec_grammar_text += f"{nt} -> {' | '.join(prods)}\n"
        nt_list_rec, nt_set_rec, t_set_rec, prod_rec, start_rec = parse_grammar(rec_grammar_text)
        
        # Left factor
        fact_res = left_factor_grammar(
            nt_list_rec, nt_set_rec, t_set_rec, prod_rec, start_rec
        )
        final_grammar_text = ""
        for nt, prods in fact_res["transformed_grammar"].items():
            final_grammar_text += f"{nt} -> {' | '.join(prods)}\n"
        nt_list_final, nt_set_final, t_set_final, prod_final, start_final = parse_grammar(final_grammar_text)

        # Compute sets & table
        first_sets_raw, follow_sets_raw = get_first_follow_report(
            nt_set_final, t_set_final, prod_final, start_final
        )
        
        # Convert list back to set for algorithms
        first_sets = {k: set(v) for k, v in first_sets_raw.items()}
        follow_sets = {k: set(v) for k, v in follow_sets_raw.items()}
        
        table, _, _ = build_ll1_parsing_table(
            nt_set_final, t_set_final, prod_final, first_sets, follow_sets
        )
        
        # 2. Simulate
        sim_res = simulate_ll1_parser(
            nt_set_final, t_set_final, prod_final, table, start_final, req.test_string
        )
        
        return sim_res
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation error: {str(e)}")

@app.post("/api/export/excel")
def export_excel(req: GrammarRequest):
    """
    Analyzes the grammar and returns an Excel sheet containing FIRST/FOLLOW sets and the LL(1) parsing table.
    """
    try:
        non_terminals_list, non_terminals, terminals, productions, start_symbol = parse_grammar(req.grammar)
        
        # Left recursion
        rec_res = eliminate_left_recursion(non_terminals_list, non_terminals, terminals, productions, start_symbol)
        rec_grammar_text = "\n".join(f"{nt} -> {' | '.join(prods)}" for nt, prods in rec_res["transformed_grammar"].items())
        nt_list_rec, nt_set_rec, t_set_rec, prod_rec, start_rec = parse_grammar(rec_grammar_text)
        
        # Left factor
        fact_res = left_factor_grammar(nt_list_rec, nt_set_rec, t_set_rec, prod_rec, start_rec)
        final_grammar_text = "\n".join(f"{nt} -> {' | '.join(prods)}" for nt, prods in fact_res["transformed_grammar"].items())
        nt_list_final, nt_set_final, t_set_final, prod_final, start_final = parse_grammar(final_grammar_text)
        
        # First/Follow
        first_sets_raw, follow_sets_raw = get_first_follow_report(nt_set_final, t_set_final, prod_final, start_final)
        first_sets = {k: set(v) for k, v in first_sets_raw.items()}
        follow_sets = {k: set(v) for k, v in follow_sets_raw.items()}
        
        # Build table
        table, conflicts, _ = build_ll1_parsing_table(nt_set_final, t_set_final, prod_final, first_sets, follow_sets)
        
        # Generate Excel
        excel_buffer = generate_grammar_excel(
            nt_list_final, t_set_final, first_sets_raw, follow_sets_raw, table, conflicts
        )
        
        return StreamingResponse(
            excel_buffer,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=grammar_analysis.xlsx"}
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Excel export error: {str(e)}")

# Vercel serverless handler (wraps FastAPI ASGI app)
handler = Mangum(app, lifespan="off")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
