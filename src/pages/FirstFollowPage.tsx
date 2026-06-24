import React from 'react';
import { motion } from 'framer-motion';
import { Sparkles } from 'lucide-react';

interface FirstFollowPageProps {
  nonTerminals: string[];
  terminals: string[];
  firstSets: Record<string, string[]>;
  followSets: Record<string, string[]>;
}

export const FirstFollowPage: React.FC<FirstFollowPageProps> = ({
  nonTerminals,
  firstSets,
  followSets
}) => {
  if (!firstSets || !followSets) {
    return (
      <div className="flex-1 flex items-center justify-center p-8 text-slate-400">
        Please run grammar analysis on the dashboard first.
      </div>
    );
  }

  // Render a symbol badge with tailored colors
  const renderSymbolBadge = (sym: string, isLhs: boolean = false) => {
    if (sym === 'ε' || sym === 'epsilon') {
      return (
        <span key={sym} className="inline-flex items-center px-2 py-0.5 rounded-md text-xs font-mono font-bold bg-violet-500/10 text-violet-400 border border-violet-500/20 shadow-sm shadow-violet-500/5">
          ε
        </span>
      );
    }
    if (sym === '$') {
      return (
        <span key={sym} className="inline-flex items-center px-2 py-0.5 rounded-md text-xs font-mono font-bold bg-amber-500/10 text-amber-400 border border-amber-500/20 shadow-sm shadow-amber-500/5">
          $
        </span>
      );
    }
    
    // Check if non-terminal
    const isNt = (sym[0] >= 'A' && sym[0] <= 'Z') || isLhs;
    if (isNt) {
      return (
        <span key={sym} className="inline-flex items-center px-2 py-0.5 rounded-md text-xs font-mono font-semibold bg-blue-500/10 text-blue-400 border border-blue-500/20 shadow-sm shadow-blue-500/5">
          {sym}
        </span>
      );
    }
    
    // Default terminal
    return (
      <span key={sym} className="inline-flex items-center px-2 py-0.5 rounded-md text-xs font-mono font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 shadow-sm shadow-emerald-500/5">
        {sym}
      </span>
    );
  };

  const containerVariants = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: {
        staggerChildren: 0.08
      }
    }
  };

  const itemVariants = {
    hidden: { opacity: 0, x: -10 },
    show: { opacity: 1, x: 0, transition: { type: 'spring' as const, stiffness: 100 } }
  };

  return (
    <div className="flex-1 overflow-y-auto p-8">
      <div className="max-w-5xl mx-auto space-y-8">
        
        {/* Title */}
        <div className="flex items-center justify-between border-b border-slate-800 pb-6">
          <div>
            <h2 className="text-3xl font-extrabold text-white tracking-tight">FIRST & FOLLOW Sets</h2>
            <p className="text-slate-400 mt-1">Foundational lookup sets for parsing decisions.</p>
          </div>
          <div className="flex items-center gap-1.5 px-3 py-1 bg-slate-800/80 border border-slate-700/50 rounded-xl text-slate-400 text-xs font-medium">
            <Sparkles className="w-3.5 h-3.5 text-violet-400" />
            Fixed-Point Analysis
          </div>
        </div>

        {/* Matrix Table */}
        <div className="glass-panel rounded-2xl overflow-hidden shadow-2xl">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-slate-800/40 border-b border-slate-800">
                  <th className="px-6 py-4 text-xs font-bold uppercase tracking-wider text-slate-400 w-1/4">
                    Non-Terminal
                  </th>
                  <th className="px-6 py-4 text-xs font-bold uppercase tracking-wider text-slate-400 w-3/8">
                    FIRST Set
                  </th>
                  <th className="px-6 py-4 text-xs font-bold uppercase tracking-wider text-slate-400 w-3/8">
                    FOLLOW Set
                  </th>
                </tr>
              </thead>
              <motion.tbody
                variants={containerVariants}
                initial="hidden"
                animate="show"
                className="divide-y divide-slate-800/50"
              >
                {nonTerminals.map((nt) => {
                  const first = firstSets[nt] || [];
                  const follow = followSets[nt] || [];
                  
                  return (
                    <motion.tr
                      key={nt}
                      variants={itemVariants}
                      className="hover:bg-slate-800/25 transition-colors group"
                    >
                      {/* Non-terminal badge */}
                      <td className="px-6 py-4.5 whitespace-nowrap">
                        <span className="inline-flex items-center gap-2">
                          <span className="w-1.5 h-1.5 rounded-full bg-violet-500 opacity-0 group-hover:opacity-100 transition-opacity" />
                          {renderSymbolBadge(nt, true)}
                        </span>
                      </td>

                      {/* FIRST Set */}
                      <td className="px-6 py-4.5">
                        <div className="flex flex-wrap gap-2">
                          {first.length > 0 ? (
                            first.map(sym => renderSymbolBadge(sym))
                          ) : (
                            <span className="text-xs text-slate-600 font-mono">empty</span>
                          )}
                        </div>
                      </td>

                      {/* FOLLOW Set */}
                      <td className="px-6 py-4.5">
                        <div className="flex flex-wrap gap-2">
                          {follow.length > 0 ? (
                            follow.map(sym => renderSymbolBadge(sym))
                          ) : (
                            <span className="text-xs text-slate-600 font-mono">empty</span>
                          )}
                        </div>
                      </td>
                    </motion.tr>
                  );
                })}
              </motion.tbody>
            </table>
          </div>
        </div>

        {/* Technical notes card */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {/* FIRST description */}
          <div className="glass-panel rounded-2xl p-5 space-y-2">
            <h4 className="font-bold text-xs text-slate-300 uppercase tracking-wider">
              FIRST Set Definition
            </h4>
            <p className="text-xs text-slate-400 leading-relaxed">
              FIRST(α) is the set of terminals that begin strings derived from α. 
              If α derives ε, then ε is also in FIRST(α). 
              Used by the parser to decide which production rule to expand next.
            </p>
          </div>

          {/* FOLLOW description */}
          <div className="glass-panel rounded-2xl p-5 space-y-2">
            <h4 className="font-bold text-xs text-slate-300 uppercase tracking-wider">
              FOLLOW Set Definition
            </h4>
            <p className="text-xs text-slate-400 leading-relaxed">
              FOLLOW(A) is the set of terminals that can appear immediately to the right of A in some sentential form. 
              If A is the start symbol, then $ is in FOLLOW(A). 
              Used to handle ε-productions when lookahead symbol is not in FIRST.
            </p>
          </div>
        </div>

      </div>
    </div>
  );
};
