import React, { useState } from 'react';
import { Play, Sparkles, BookOpen, AlertCircle, CheckCircle2 } from 'lucide-react';

interface ExampleGrammar {
  name: string;
  grammar: string;
  testString: string;
  description: string;
}

const EXAMPLES: ExampleGrammar[] = [
  {
    name: "Arithmetic Expressions (Left-Recursive)",
    grammar: "E -> E + T | T\nT -> T * F | F\nF -> ( E ) | id",
    testString: "id + id * id",
    description: "Classic math grammar. Contains direct left recursion on E and T. The tool will automatically eliminate it."
  },
  {
    name: "Arithmetic Expressions (LL1-Factored)",
    grammar: "E -> T E'\nE' -> + T E' | ε\nT -> F T'\nT' -> * F T' | ε\nF -> ( E ) | id",
    testString: "id * ( id + id )",
    description: "The recursion-eliminated, factored version of the expressions grammar. Instantly LL(1) compatible."
  },
  {
    name: "Common Prefix (Needs Left-Factoring)",
    grammar: "A -> a B | a C | d\nB -> b\nC -> c",
    testString: "a b",
    description: "Contains common prefixes 'a B' and 'a C'. The tool will apply left factoring."
  },
  {
    name: "Dangling Else (Non-LL1 Conflict)",
    grammar: "S -> i E t S S' | a\nS' -> e S | ε\nE -> b",
    testString: "i b t a e a",
    description: "Conditional statements. Shows how LL(1) conflict occurs on nested else structures."
  }
];

interface DashboardProps {
  grammar: string;
  setGrammar: (g: string) => void;
  testString: string;
  setTestString: (s: string) => void;
  onAnalyze: () => void;
  loading: boolean;
  error: string | null;
  analysisResult: any;
}

export const Dashboard: React.FC<DashboardProps> = ({
  grammar,
  setGrammar,
  testString,
  setTestString,
  onAnalyze,
  loading,
  error,
  analysisResult
}) => {
  const [selectedExample, setSelectedExample] = useState<number>(-1);

  const handleExampleChange = (idx: number) => {
    setSelectedExample(idx);
    if (idx >= 0) {
      setGrammar(EXAMPLES[idx].grammar);
      setTestString(EXAMPLES[idx].testString);
    }
  };

  return (
    <div className="flex-1 overflow-y-auto p-8 bg-grid-pattern">
      <div className="max-w-5xl mx-auto space-y-8">
        
        {/* Welcome Banner */}
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-3xl font-extrabold text-white tracking-tight">Grammar Explorer</h2>
            <p className="text-slate-400 mt-1">Design, parse, transform, and trace context-free grammars step-by-step.</p>
          </div>
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-violet-500/10 border border-violet-500/20 text-violet-400 text-xs font-semibold">
            <Sparkles className="w-3.5 h-3.5" />
            Interactive Compiler Lab
          </div>
        </div>

        {/* Input Card Container */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Input Section */}
          <div className="lg:col-span-2 space-y-6">
            <div className="glass-panel rounded-2xl p-6 space-y-6">
              
              {/* Header with Preloaded Examples */}
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <label className="text-sm font-semibold text-slate-200">Production Rules</label>
                <div className="flex items-center gap-2">
                  <span className="text-xs text-slate-500 font-medium">Examples:</span>
                  <select
                    value={selectedExample}
                    onChange={(e) => handleExampleChange(Number(e.target.value))}
                    className="bg-slate-800 border border-slate-700 rounded-lg text-xs text-slate-300 px-3 py-1.5 focus:outline-none focus:ring-2 focus:ring-violet-500/50 cursor-pointer"
                  >
                    <option value={-1}>Custom Grammar...</option>
                    {EXAMPLES.map((ex, i) => (
                      <option key={i} value={i}>{ex.name}</option>
                    ))}
                  </select>
                </div>
              </div>

              {/* Text Area Editor */}
              <div className="relative">
                <textarea
                  value={grammar}
                  onChange={(e) => {
                    setGrammar(e.target.value);
                    setSelectedExample(-1);
                  }}
                  placeholder={`E -> E + T | T\nT -> T * F | F\nF -> ( E ) | id`}
                  rows={8}
                  className="w-full bg-[#0F172A] border border-slate-700/80 rounded-xl p-4 font-mono text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:ring-2 focus:ring-violet-500/50 resize-y leading-relaxed"
                />
                <span className="absolute bottom-3 right-3 text-[10px] text-slate-500 font-mono">
                  Separate symbols with spaces
                </span>
              </div>

              {/* Test String and Run Row */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 items-end">
                <div className="space-y-2">
                  <label className="text-xs font-semibold text-slate-300">Test Input String</label>
                  <input
                    type="text"
                    value={testString}
                    onChange={(e) => setTestString(e.target.value)}
                    placeholder="id + id * id"
                    className="w-full bg-[#0F172A] border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-200 font-mono focus:outline-none focus:ring-2 focus:ring-violet-500/50"
                  />
                </div>
                
                <button
                  onClick={onAnalyze}
                  disabled={loading}
                  className={`w-full h-[40px] flex items-center justify-center gap-2 rounded-lg bg-gradient-to-r from-violet-600 to-blue-500 hover:from-violet-500 hover:to-blue-400 text-white font-semibold text-sm shadow-lg shadow-violet-500/10 transition-all duration-200 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed`}
                >
                  {loading ? (
                    <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  ) : (
                    <>
                      <Play className="w-4 h-4 fill-current" />
                      Analyze Grammar
                    </>
                  )}
                </button>
              </div>

              {/* Error box */}
              {error && (
                <div className="flex items-start gap-3 bg-red-500/10 border border-red-500/25 text-red-400 p-4 rounded-xl text-sm">
                  <AlertCircle className="w-5 h-5 shrink-0 mt-0.5" />
                  <div>
                    <span className="font-semibold">Analysis Failed</span>
                    <p className="mt-1 text-xs text-red-400/80 leading-relaxed">{error}</p>
                  </div>
                </div>
              )}

              {/* Success box */}
              {analysisResult && !error && (
                <div className="flex items-start gap-3 bg-emerald-500/10 border border-emerald-500/25 text-emerald-400 p-4 rounded-xl text-sm">
                  <CheckCircle2 className="w-5 h-5 shrink-0 mt-0.5" />
                  <div>
                    <span className="font-semibold">Grammar Analyzed Successfully!</span>
                    <p className="mt-1 text-xs text-emerald-400/80 leading-relaxed">
                      Transformations, FIRST/FOLLOW sets, and parsing tables have been generated. Click the sidebar to explore.
                    </p>
                  </div>
                </div>
              )}

            </div>
          </div>

          {/* Quick Help Card */}
          <div className="lg:col-span-1 space-y-6">
            {/* Description of loaded example */}
            {selectedExample >= 0 && (
              <div className="bg-gradient-to-br from-violet-950/20 to-blue-950/20 border border-violet-500/20 rounded-2xl p-5 space-y-3">
                <h3 className="font-semibold text-sm text-violet-300 flex items-center gap-1.5">
                  <BookOpen className="w-4 h-4" />
                  About Selected Example
                </h3>
                <p className="text-xs text-slate-400 leading-relaxed">
                  {EXAMPLES[selectedExample].description}
                </p>
              </div>
            )}

            <div className="glass-panel rounded-2xl p-6 space-y-4">
              <h3 className="font-bold text-sm text-slate-200">Writing Production Rules</h3>
              <ul className="text-xs text-slate-400 space-y-3 leading-relaxed list-disc list-inside">
                <li>
                  Use <code className="text-violet-400 font-mono px-1 py-0.5 bg-slate-800 rounded">{"->"}</code> or <code className="text-violet-400 font-mono px-1 py-0.5 bg-slate-800 rounded">::=</code> to separate Left and Right sides.
                </li>
                <li>
                  Use <code className="text-violet-400 font-mono px-1 py-0.5 bg-slate-800 rounded">|</code> to separate alternative productions.
                </li>
                <li>
                  Use <code className="text-slate-300 font-bold">spaces</code> to separate symbols. E.g. <code className="text-violet-400 font-mono px-1 py-0.5 bg-slate-800 rounded">( E )</code> instead of <code className="text-slate-500 line-through font-mono">(E)</code>.
                </li>
                <li>
                  Epsilon empty rules can be represented by <code className="text-violet-400 font-mono px-1 py-0.5 bg-slate-800 rounded">ε</code>, <code className="text-violet-400 font-mono px-1 py-0.5 bg-slate-800 rounded">epsilon</code>, or simply leaving it empty.
                </li>
                <li>
                  Non-terminals are capitalized names (e.g., <code className="font-mono">E</code>, <code className="font-mono">T'</code>).
                </li>
                <li>
                  Terminals are lowercase strings or symbols (e.g. <code className="font-mono">id</code>, <code className="font-mono">+</code>, <code className="font-mono">*</code>).
                </li>
              </ul>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
};
