import React, { useState } from 'react';
import { Download, AlertTriangle, CheckCircle, Info } from 'lucide-react';

interface LL1TablePageProps {
  grammarText: string;
  nonTerminals: string[];
  terminals: string[];
  table: Record<string, Record<string, string[]>>;
  conflicts: any[];
  isLl1: boolean;
  onExportExcel: () => void;
  exportLoading: boolean;
}

export const LL1TablePage: React.FC<LL1TablePageProps> = ({
  nonTerminals,
  terminals,
  table,
  conflicts,
  isLl1,
  onExportExcel,
  exportLoading
}) => {
  const [hoveredCell, setHoveredCell] = useState<{ nt: string; term: string } | null>(null);

  if (!table) {
    return (
      <div className="flex-1 flex items-center justify-center p-8 text-slate-400">
        Please run grammar analysis on the dashboard first.
      </div>
    );
  }

  // Column headers: Terminals sorted + '$'
  const termCols = [...[...terminals].sort(), "$"];

  return (
    <div className="flex-1 overflow-y-auto p-8">
      <div className="max-w-5xl mx-auto space-y-8">
        
        {/* Header section with Export Button */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800 pb-6">
          <div>
            <h2 className="text-3xl font-extrabold text-white tracking-tight">LL(1) Parsing Table</h2>
            <p className="text-slate-400 mt-1">Predictive parsing table used for lookahead transitions.</p>
          </div>
          
          <button
            onClick={onExportExcel}
            disabled={exportLoading}
            className="flex items-center justify-center gap-2 bg-[#1E293B] hover:bg-[#334155] border border-slate-700 rounded-xl px-4 py-2.5 text-sm font-semibold text-slate-200 shadow-md shadow-black/10 transition-colors disabled:opacity-40 cursor-pointer"
          >
            {exportLoading ? (
              <div className="w-4 h-4 border-2 border-slate-300 border-t-transparent rounded-full animate-spin" />
            ) : (
              <Download className="w-4 h-4 text-violet-400" />
            )}
            {exportLoading ? "Generating..." : "Export to Excel"}
          </button>
        </div>

        {/* Status Alert Banner */}
        {isLl1 ? (
          <div className="flex items-start gap-3 bg-emerald-500/10 border border-emerald-500/25 text-emerald-400 p-4 rounded-xl text-sm">
            <CheckCircle className="w-5 h-5 shrink-0 mt-0.5" />
            <div>
              <span className="font-semibold">Grammar is LL(1) Compatible</span>
              <p className="mt-1 text-xs text-emerald-400/80 leading-relaxed">
                There are no conflicts in the parsing table. A top-down parser can uniquely determine the next production rule using 1 lookahead symbol.
              </p>
            </div>
          </div>
        ) : (
          <div className="flex items-start gap-3 bg-rose-500/10 border border-rose-500/25 text-rose-400 p-4 rounded-xl text-sm">
            <AlertTriangle className="w-5 h-5 shrink-0 mt-0.5" />
            <div>
              <span className="font-semibold">Grammar is NOT LL(1)</span>
              <p className="mt-1 text-xs text-rose-400/80 leading-relaxed">
                We detected {conflicts.length} conflict(s) in the table (highlighted in red). The parser cannot uniquely choose which rule to apply because multiple rules are mapped to the same lookahead terminal.
              </p>
            </div>
          </div>
        )}

        {/* Hover info tooltip line */}
        <div className="h-6 flex items-center justify-start text-xs font-mono text-slate-400 bg-slate-900/30 px-4 py-3 rounded-lg border border-slate-800/80">
          {hoveredCell ? (
            <span className="flex items-center gap-1.5 text-violet-400">
              <Info className="w-3.5 h-3.5" />
              M[ {hoveredCell.nt}, '{hoveredCell.term}' ] = 
              <span className="text-emerald-400 font-bold ml-1">
                {table[hoveredCell.nt]?.[hoveredCell.term]?.length > 0
                  ? table[hoveredCell.nt][hoveredCell.term].map(p => `${hoveredCell.nt} -> ${p}`).join(" | ")
                  : "ε (Error)"
                }
              </span>
            </span>
          ) : (
            <span className="text-slate-500 flex items-center gap-1.5">
              <Info className="w-3.5 h-3.5 text-slate-600" />
              Hover over cells to see cell M[Non-Terminal, Terminal] details.
            </span>
          )}
        </div>

        {/* Parsing Table Grid */}
        <div className="glass-panel rounded-2xl overflow-hidden shadow-2xl">
          <div className="overflow-x-auto">
            <table className="w-full border-collapse font-mono text-xs">
              <thead>
                <tr className="bg-slate-800/40 border-b border-slate-800">
                  <th className="px-5 py-4 border-r border-slate-800 text-left text-slate-400 font-semibold w-24">
                    M[A, a]
                  </th>
                  {termCols.map(col => (
                    <th key={col} className="px-4 py-4 border-r border-slate-800 text-center text-slate-300 font-bold">
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/50">
                {nonTerminals.map(nt => (
                  <tr key={nt} className="hover:bg-slate-800/20 transition-colors">
                    {/* LHS Header */}
                    <td className="px-5 py-4.5 border-r border-slate-800 font-bold text-violet-400 bg-slate-900/10">
                      {nt}
                    </td>
                    
                    {/* Columns */}
                    {termCols.map(col => {
                      const rules = table[nt]?.[col] || [];
                      const hasConflict = rules.length > 1;
                      const hasRule = rules.length === 1;
                      
                      return (
                        <td
                          key={col}
                          onMouseEnter={() => setHoveredCell({ nt, term: col })}
                          onMouseLeave={() => setHoveredCell(null)}
                          className={`px-3 py-4.5 border-r border-slate-800/50 text-center transition-all duration-150 relative group
                            ${hasConflict 
                              ? 'bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/25' 
                              : hasRule
                                ? 'bg-emerald-500/5 hover:bg-emerald-500/15 text-emerald-400/90 border border-emerald-500/10'
                                : 'text-slate-600'
                            }
                          `}
                        >
                          {hasConflict ? (
                            <div className="font-bold flex flex-col items-center justify-center gap-1 scale-95">
                              {rules.map((rule, idx) => (
                                <span key={idx} className="bg-rose-950/40 px-1.5 py-0.5 rounded border border-rose-900/30 text-[10px]">
                                  {nt} → {rule}
                                </span>
                              ))}
                            </div>
                          ) : hasRule ? (
                            <span className="font-medium">
                              {rules[0]}
                            </span>
                          ) : (
                            <span className="text-[10px] opacity-40">—</span>
                          )}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Conflict list detail section (if non-LL(1)) */}
        {!isLl1 && conflicts.length > 0 && (
          <div className="glass-panel rounded-2xl p-6 space-y-4">
            <h3 className="font-bold text-sm text-slate-200 uppercase tracking-wider flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 text-rose-400" />
              Conflict Cell Details
            </h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {conflicts.map((c, i) => (
                <div key={i} className="border border-rose-900/30 bg-rose-950/10 rounded-xl p-4 flex flex-col gap-2 font-mono text-xs">
                  <div className="flex items-center justify-between border-b border-rose-900/20 pb-2">
                    <span className="text-rose-400 font-bold">
                      M[ {c.non_terminal}, '{c.terminal}' ]
                    </span>
                    <span className="text-[9px] bg-rose-500/20 text-rose-300 px-1.5 py-0.5 rounded uppercase font-semibold">
                      Multiply Defined
                    </span>
                  </div>
                  <div className="text-slate-400 flex flex-col gap-1.5 mt-1">
                    {c.productions.map((p: string, idx: number) => (
                      <div key={idx} className="flex items-center gap-2">
                        <span className="text-slate-600 font-bold">{idx + 1}.</span>
                        <span className="text-slate-300">{c.non_terminal} → {p}</span>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

      </div>
    </div>
  );
};
