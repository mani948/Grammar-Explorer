import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { HelpCircle, Activity } from 'lucide-react';

interface TransformationPageProps {
  leftRecursionData: any;
  leftFactoringData: any;
}

export const TransformationPage: React.FC<TransformationPageProps> = ({
  leftRecursionData,
  leftFactoringData
}) => {
  const [activeSubTab, setActiveSubTab] = useState<'recursion' | 'factoring'>('recursion');
  const [factoringStepIdx, setFactoringStepIdx] = useState<number>(0);

  if (!leftRecursionData || !leftFactoringData) {
    return (
      <div className="flex-1 flex items-center justify-center p-8 text-slate-400">
        Please run grammar analysis on the dashboard first.
      </div>
    );
  }

  // Factoring Steps
  const factoringSteps = leftFactoringData.steps || [];
  const currentFactoringStep = factoringSteps[factoringStepIdx];

  return (
    <div className="flex-1 overflow-y-auto p-8">
      <div className="max-w-5xl mx-auto space-y-8">
        
        {/* Title and Segmented Control */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-800 pb-6">
          <div>
            <h2 className="text-3xl font-extrabold text-white tracking-tight">Grammar Transformations</h2>
            <p className="text-slate-400 mt-1">Eliminate obstacles to top-down LL(1) parsing.</p>
          </div>
          
          {/* Sub Tabs */}
          <div className="flex bg-slate-800/80 p-1 rounded-xl border border-slate-700/50 self-start">
            <button
              onClick={() => setActiveSubTab('recursion')}
              className={`px-4 py-2 rounded-lg text-xs font-semibold tracking-wide uppercase transition-all cursor-pointer ${
                activeSubTab === 'recursion'
                  ? 'bg-violet-600 text-white shadow-md'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Left Recursion
            </button>
            <button
              onClick={() => setActiveSubTab('factoring')}
              className={`px-4 py-2 rounded-lg text-xs font-semibold tracking-wide uppercase transition-all cursor-pointer ${
                activeSubTab === 'factoring'
                  ? 'bg-violet-600 text-white shadow-md'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Left Factoring
            </button>
          </div>
        </div>

        {/* Tab 1: Left Recursion */}
        {activeSubTab === 'recursion' && (
          <motion.div
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-8"
          >
            {/* Explanatory banner */}
            <div className="bg-slate-800/50 border border-slate-700/80 rounded-2xl p-6 flex gap-4 items-start">
              <div className="w-10 h-10 rounded-xl bg-violet-500/10 border border-violet-500/20 text-violet-400 flex items-center justify-center shrink-0">
                <HelpCircle className="w-5 h-5" />
              </div>
              <div className="space-y-1 text-sm text-slate-300">
                <h3 className="font-semibold text-slate-200">Why eliminate left recursion?</h3>
                <p className="text-xs text-slate-400 leading-relaxed">
                  A grammar is left-recursive if a non-terminal A can derive a sentential form starting with A. 
                  Top-down parsers like LL(1) will loop infinitely on such rules. We eliminate this by replacing rules 
                  of type <code className="font-mono text-violet-400">A → A α | β</code> with 
                  <code className="font-mono text-violet-400">A → β A'</code> and 
                  <code className="font-mono text-violet-400">A' → α A' | ε</code>.
                </p>
              </div>
            </div>

            {/* Diffs Visual Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              
              {/* Original Grammar */}
              <div className="glass-panel rounded-2xl p-6 space-y-4">
                <h3 className="font-bold text-sm text-slate-200 tracking-wide uppercase border-b border-slate-800 pb-3">
                  Original Grammar
                </h3>
                <div className="font-mono text-sm space-y-3.5">
                  {Object.entries(leftRecursionData.original_grammar).map(([nt, prods]: [string, any]) => (
                    <div key={nt} className="flex items-start gap-3 py-1">
                      <span className="text-violet-400 font-semibold w-12 text-right shrink-0">{nt}</span>
                      <span className="text-slate-500">→</span>
                      <div className="flex flex-wrap gap-2">
                        {prods.map((prod: string, i: number) => (
                          <span key={i} className="bg-slate-800/80 border border-slate-700/50 px-2.5 py-1 rounded-md text-slate-300 text-xs">
                            {prod}
                          </span>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Transformed Grammar */}
              <div className="glass-panel rounded-2xl p-6 space-y-4">
                <h3 className="font-bold text-sm text-slate-200 tracking-wide uppercase border-b border-slate-800 pb-3">
                  Transformed Grammar
                </h3>
                <div className="font-mono text-sm space-y-3.5">
                  {Object.entries(leftRecursionData.transformed_grammar).map(([nt, prods]: [string, any]) => (
                    <div key={nt} className="flex items-start gap-3 py-1">
                      <span className="text-violet-400 font-semibold w-12 text-right shrink-0">{nt}</span>
                      <span className="text-slate-500">→</span>
                      <div className="flex flex-wrap gap-2">
                        {prods.map((prod: string, i: number) => (
                          <span key={i} className="bg-gradient-to-r from-violet-600/10 to-blue-500/10 border border-violet-500/20 px-2.5 py-1 rounded-md text-slate-200 text-xs">
                            {prod}
                          </span>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </div>

            </div>

            {/* Production Rule Diffs (Red/Green highlighting) */}
            <div className="glass-panel rounded-2xl p-6 space-y-6">
              <h3 className="font-bold text-sm text-slate-200 tracking-wide uppercase border-b border-slate-800 pb-3">
                Production-Level Rule Diff
              </h3>
              
              <div className="space-y-4">
                {Object.entries(leftRecursionData.diff).map(([nt, info]: [string, any]) => {
                  return (
                    <div key={nt} className="border border-slate-800/80 rounded-xl overflow-hidden bg-slate-900/30">
                      {/* Non-terminal Header */}
                      <div className="bg-slate-800/40 px-4 py-2.5 flex items-center justify-between border-b border-slate-800">
                        <span className="font-mono font-bold text-sm text-slate-200">{nt}</span>
                        <span className={`text-[10px] px-2 py-0.5 rounded font-semibold uppercase tracking-wider ${
                          info.status === 'added' ? 'bg-emerald-500/10 text-emerald-400' :
                          info.status === 'removed' ? 'bg-rose-500/10 text-rose-400' :
                          info.status === 'modified' ? 'bg-amber-500/10 text-amber-400' :
                          'bg-slate-800 text-slate-500'
                        }`}>
                          {info.status}
                        </span>
                      </div>

                      {/* Rule details */}
                      <div className="p-4 font-mono text-xs space-y-2.5">
                        {/* Removed Rules */}
                        {info.removed.length > 0 && (
                          <div className="flex items-start gap-4">
                            <span className="text-rose-500 font-semibold w-16 text-right shrink-0 uppercase tracking-wider text-[9px] mt-1">Removed:</span>
                            <div className="flex flex-wrap gap-2">
                              {info.removed.map((p: string, i: number) => (
                                <span key={i} className="bg-rose-950/40 border border-rose-900/50 text-rose-400/80 px-2 py-0.5 rounded line-through">
                                  {nt} → {p}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}
                        
                        {/* Added Rules */}
                        {info.added.length > 0 && (
                          <div className="flex items-start gap-4">
                            <span className="text-emerald-500 font-semibold w-16 text-right shrink-0 uppercase tracking-wider text-[9px] mt-1">Added:</span>
                            <div className="flex flex-wrap gap-2">
                              {info.added.map((p: string, i: number) => (
                                <span key={i} className="bg-emerald-950/40 border border-emerald-900/50 text-emerald-400 px-2 py-0.5 rounded">
                                  {nt} → {p}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}

                        {/* Unchanged Rules */}
                        {info.status === 'unmodified' && (
                          <div className="flex items-start gap-4 text-slate-500">
                            <span className="w-16 text-right shrink-0 text-[9px] uppercase tracking-wider mt-1">Unchanged:</span>
                            <div className="flex flex-wrap gap-2">
                              {info.original.map((p: string, i: number) => (
                                <span key={i}>
                                  {nt} → {p}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </motion.div>
        )}

        {/* Tab 2: Left Factoring */}
        {activeSubTab === 'factoring' && (
          <motion.div
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-8"
          >
            {/* Explanatory banner */}
            <div className="bg-slate-800/50 border border-slate-700/80 rounded-2xl p-6 flex gap-4 items-start">
              <div className="w-10 h-10 rounded-xl bg-violet-500/10 border border-violet-500/20 text-violet-400 flex items-center justify-center shrink-0">
                <HelpCircle className="w-5 h-5" />
              </div>
              <div className="space-y-1 text-sm text-slate-300">
                <h3 className="font-semibold text-slate-200">Why apply left factoring?</h3>
                <p className="text-xs text-slate-400 leading-relaxed">
                  Left factoring is a grammar transformation used to remove common prefixes from production rules. 
                  If a non-terminal has multiple alternatives starting with the same prefix (e.g. <code className="font-mono text-violet-400">A → α β₁ | α β₂</code>), 
                  the LL(1) parser cannot decide which rule to expand based on one lookahead symbol. We rewrite it as 
                  <code className="font-mono text-violet-400">A → α A'</code> and 
                  <code className="font-mono text-violet-400">A' → β₁ | β₂</code>.
                </p>
              </div>
            </div>

            {/* Stepper Controls */}
            {factoringSteps.length > 0 ? (
              <div className="space-y-6">
                
                {/* Steps Selector Header */}
                <div className="flex items-center justify-between bg-slate-800/30 border border-slate-800 rounded-xl p-4">
                  <div className="flex items-center gap-3">
                    <div className="w-7 h-7 rounded-lg bg-violet-500/10 border border-violet-500/20 flex items-center justify-center text-violet-400">
                      <Activity className="w-4 h-4" />
                    </div>
                    <div>
                      <span className="text-xs text-slate-500 font-semibold">Factoring Stage</span>
                      <h4 className="font-bold text-sm text-slate-200">
                        Step {factoringStepIdx + 1} of {factoringSteps.length}
                      </h4>
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => setFactoringStepIdx(prev => Math.max(0, prev - 1))}
                      disabled={factoringStepIdx === 0}
                      className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 disabled:opacity-40 disabled:cursor-not-allowed rounded-lg text-xs font-semibold text-slate-300 border border-slate-700/80 transition-colors cursor-pointer"
                    >
                      Previous
                    </button>
                    <button
                      onClick={() => setFactoringStepIdx(prev => Math.min(factoringSteps.length - 1, prev + 1))}
                      disabled={factoringStepIdx === factoringSteps.length - 1}
                      className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 disabled:opacity-40 disabled:cursor-not-allowed rounded-lg text-xs font-semibold text-slate-300 border border-slate-700/80 transition-colors cursor-pointer"
                    >
                      Next
                    </button>
                  </div>
                </div>

                {/* Step Content */}
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                  {/* Left Column: Stage Detail */}
                  <div className="lg:col-span-1 space-y-4">
                    <div className="glass-panel rounded-2xl p-5 space-y-4 h-full">
                      <span className="text-[10px] text-slate-500 font-bold uppercase tracking-widest">
                        Action Taken
                      </span>
                      <p className="text-sm text-slate-200 leading-relaxed font-semibold">
                        {currentFactoringStep.description}
                      </p>
                      <div className="text-xs text-slate-500 leading-relaxed">
                        {currentFactoringStep.type === "start" ? (
                          "Initial state of the left-recursion free grammar before applying left factoring."
                        ) : (
                          "We replace the matching prefixed rules and spawn a new unique primed non-terminal to resolve ambiguity."
                        )}
                      </div>
                    </div>
                  </div>

                  {/* Right Column: Grammar State Card */}
                  <div className="lg:col-span-2">
                    <div className="glass-panel rounded-2xl p-6 space-y-4 h-full">
                      <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                        <span className="text-xs text-slate-400 font-semibold tracking-wide uppercase">
                          Grammar at this Stage
                        </span>
                        <span className="text-[10px] text-slate-500 font-mono">
                          {currentFactoringStep.type === "start" ? "Initial" : `Factoring Step ${factoringStepIdx}`}
                        </span>
                      </div>

                      <div className="font-mono text-sm space-y-3.5">
                        {Object.entries(currentFactoringStep.grammar).map(([nt, prods]: [string, any]) => (
                          <div key={nt} className="flex items-start gap-3 py-1">
                            <span className="text-violet-400 font-semibold w-12 text-right shrink-0">{nt}</span>
                            <span className="text-slate-500">→</span>
                            <div className="flex flex-wrap gap-2">
                              {prods.map((prod: string, i: number) => {
                                // Highlight if it was recently added
                                const isNewNt = currentFactoringStep.type === "factoring_step" && nt.endsWith("'");
                                return (
                                  <span
                                    key={i}
                                    className={`px-2.5 py-1 rounded-md text-xs transition-colors ${
                                      isNewNt 
                                        ? 'bg-emerald-950/40 border border-emerald-800/40 text-emerald-400' 
                                        : 'bg-slate-800/80 border border-slate-700/50 text-slate-300'
                                    }`}
                                  >
                                    {prod}
                                  </span>
                                );
                              })}
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>

              </div>
            ) : (
              <div className="text-slate-400 text-center py-12 border border-dashed border-slate-800 rounded-2xl">
                No left factoring was required for this grammar.
              </div>
            )}
          </motion.div>
        )}

      </div>
    </div>
  );
};
