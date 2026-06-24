import io
from typing import List, Dict, Set, Any
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

def generate_grammar_excel(
    non_terminals_list: List[str],
    terminals: Set[str],
    first_sets: Dict[str, List[str]],
    follow_sets: Dict[str, List[str]],
    table: Dict[str, Dict[str, List[List[str]]]],
    conflicts: List[Dict[str, Any]]
) -> io.BytesIO:
    """
    Generates a beautifully styled Excel workbook representing:
    1. FIRST and FOLLOW sets.
    2. LL(1) Parsing Table (with conflict cells highlighted).
    Returns a BytesIO stream containing the workbook data.
    """
    wb = openpyxl.Workbook()
    
    # ---------------------------------------------------------
    # Styles
    # ---------------------------------------------------------
    font_title = Font(name="Segoe UI", size=16, bold=True, color="1E3A8A")
    font_header = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    font_body = Font(name="Segoe UI", size=10)
    font_conflict = Font(name="Segoe UI", size=10, bold=True, color="991B1B")
    
    fill_header = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid") # Dark gray slate
    fill_zebra = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid") # Light slate
    fill_conflict = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid") # Red tint
    fill_success = PatternFill(start_color="ECFDF5", end_color="ECFDF5", fill_type="solid") # Green tint
    
    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center")
    
    thin_border = Border(
        left=Side(style='thin', color='CBD5E1'),
        right=Side(style='thin', color='CBD5E1'),
        top=Side(style='thin', color='CBD5E1'),
        bottom=Side(style='thin', color='CBD5E1')
    )

    # ---------------------------------------------------------
    # Sheet 1: FIRST & FOLLOW
    # ---------------------------------------------------------
    ws_ff = wb.active
    ws_ff.title = "FIRST & FOLLOW Sets"
    ws_ff.views.sheetView[0].showGridLines = True
    
    # Title
    ws_ff.append([])
    ws_ff.cell(row=2, column=2, value="Grammar Analysis - FIRST and FOLLOW Sets").font = font_title
    ws_ff.append([])
    
    # Headers
    headers_ff = ["Non-terminal", "FIRST Set", "FOLLOW Set"]
    for col_idx, h in enumerate(headers_ff, start=2):
        cell = ws_ff.cell(row=4, column=col_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = align_center
        cell.border = thin_border
        
    ws_ff.row_dimensions[4].height = 25
    
    # Populate FIRST/FOLLOW
    current_row = 5
    for idx, nt in enumerate(non_terminals_list):
        row_values = [
            nt,
            "{" + ", ".join(first_sets.get(nt, [])) + "}",
            "{" + ", ".join(follow_sets.get(nt, [])) + "}"
        ]
        
        for col_idx, val in enumerate(row_values, start=2):
            cell = ws_ff.cell(row=current_row, column=col_idx, value=val)
            cell.font = font_body
            cell.border = thin_border
            cell.alignment = align_center if col_idx == 2 else align_left
            # Zebra striping
            if idx % 2 == 1:
                cell.fill = fill_zebra
                
        ws_ff.row_dimensions[current_row].height = 20
        current_row += 1

    # Adjust columns
    for col in ws_ff.columns:
        # Ignore column A (empty margin)
        if col[0].column == 1:
            continue
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = openpyxl.utils.get_column_letter(col[0].column)
        ws_ff.column_dimensions[col_letter].width = max(max_len + 5, 15)

    # ---------------------------------------------------------
    # Sheet 2: LL(1) Parsing Table
    # ---------------------------------------------------------
    ws_table = wb.create_sheet(title="LL(1) Parsing Table")
    ws_table.views.sheetView[0].showGridLines = True
    
    ws_table.append([])
    ws_table.cell(row=2, column=2, value="LL(1) Parsing Table").font = font_title
    ws_table.append([])
    
    # Header columns: Non-terminal + Terminals + '$'
    term_cols = sorted(list(terminals)) + ["$"]
    headers_table = ["Non-terminal"] + term_cols
    
    for col_idx, h in enumerate(headers_table, start=2):
        cell = ws_table.cell(row=4, column=col_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = align_center
        cell.border = thin_border
        
    ws_table.row_dimensions[4].height = 25
    
    # Populate Table Rows
    current_row = 5
    for row_idx, nt in enumerate(non_terminals_list):
        # Column 1: Non-terminal name
        cell = ws_table.cell(row=current_row, column=2, value=nt)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = align_center
        cell.border = thin_border
        
        # Populate each terminal cell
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
                # Conflict!
                prod_strs = [f"{nt}->{' '.join(p)}" for p in cell_prods]
                cell.value = f"CONFLICT: " + " | ".join(prod_strs)
                cell.font = font_conflict
                cell.fill = fill_conflict
                
        ws_table.row_dimensions[current_row].height = 24
        current_row += 1
        
    # Adjust columns for Sheet 2
    for col in ws_table.columns:
        if col[0].column == 1:
            continue
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = openpyxl.utils.get_column_letter(col[0].column)
        ws_table.column_dimensions[col_letter].width = max(max_len + 4, 15)
        
    # Save to buffer
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
