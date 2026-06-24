import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Play, 
  Pause, 
  SkipForward, 
  SkipBack, 
  RotateCcw, 
  CheckCircle2, 
  XCircle,
  Clock
} from 'lucide-react';

interface ParseAnimationPageProps {
  testString: string;
  simulationResult: any;
  onSimulate: () => void;
  simLoading: boolean;
}

export const ParseAnimationPage: React.FC<ParseAnimationPageProps> = ({
  testString,
  simulationResult,
  onSimulate,
  simLoading
}) => {
  const [stepIdx, setStepIdx] = useState<number>(0);
  const [isPlaying, setIsPlaying] = useState<boolean>(false);
  const [speedMs, setSpeedMs] = useState<number>(1000); // Step speed in ms

  const steps = simulationResult?.steps || [];
  const currentStep = steps[stepIdx];

  // Auto-play hook
  useEffect(() => {
    let timer: any = null;
    if (isPlaying && steps.length > 0) {
      if (stepIdx < steps.length - 1) {
        timer = setTimeout(() => {
          setStepIdx(prev => prev + 1);
        }, speedMs);
      } else {
        setIsPlaying(false);
      }
    }
    return () => {
      if (timer) clearTimeout(timer);
    };
  }, [isPlaying, stepIdx, steps, speedMs]);

  const handlePlayPause = () => {
    setIsPlaying(!isPlaying);
  };

  const handleReset = () => {
    setIsPlaying(false);
    setStepIdx(0);
  };

  const handleStepForward = () => {
    setIsPlaying(false);
    if (stepIdx < steps.length - 1) {
      setStepIdx(prev => prev + 1);
    }
  };

  const handleStepBackward = () => {
    setIsPlaying(false);
    if (stepIdx > 0) {
      setStepIdx(prev => prev - 1);
    }
  };

  if (!simulationResult) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center p-8 text-slate-400 gap-4">
        <p>No parser simulation loaded. Run simulation for the test string.</p>
        <button
          onClick={onSimulate}
          disabled={simLoading}
          className="flex items-center gap-2 bg-gradient-to-r from-violet-600 to-blue-500 hover:from-violet-500 hover:to-blue-400 text-white font-semibold text-sm px-5 py-2.5 rounded-xl shadow-lg shadow-violet-500/10 cursor-pointer disabled:opacity-50"
        >
          {simLoading ? "Initializing Simulation..." : "Simulate LL(1) Parsing"}
        </button>
      </div>
    );
  }

  // Tokens strip helper
  const tokens = simulationResult.tokens || [];
  const fullTokens = [...tokens, "$"];

  return (
    <div className="flex-1 overflow-y-auto p-8">
      <div className="max-w-5xl mx-auto space-y-8">
        
        {/* Title and Controls */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 border-b border-slate-800 pb-6">
          <div>
            <h2 className="text-3xl font-extrabold text-white tracking-tight">Parser Simulation</h2>
            <p className="text-slate-400 mt-1">Trace stack configurations and production expansions step-by-step.</p>
          </div>

          {/* Player controls */}
          <div className="flex flex-wrap items-center gap-3 bg-slate-800/60 p-2.5 rounded-xl border border-slate-700/50">
            <button
              onClick={handleStepBackward}
              disabled={stepIdx === 0}
              title="Previous Step"
              className="p-2 text-slate-400 hover:text-white disabled:text-slate-700 disabled:cursor-not-allowed hover:bg-slate-700/50 rounded-lg transition-colors cursor-pointer"
            >
              <SkipBack className="w-4 h-4 fill-current" />
            </button>
            
            <button
              onClick={handlePlayPause}
              title={isPlaying ? "Pause" : "Play Auto"}
              className="p-2.5 bg-violet-600 hover:bg-violet-500 text-white rounded-lg shadow-md transition-colors cursor-pointer"
            >
              {isPlaying ? (
                <Pause className="w-4 h-4 fill-current" />
              ) : (
                <Play className="w-4 h-4 fill-current" />
              )}
            </button>
            
            <button
              onClick={handleStepForward}
              disabled={stepIdx === steps.length - 1}
              title="Next Step"
              className="p-2 text-slate-400 hover:text-white disabled:text-slate-700 disabled:cursor-not-allowed hover:bg-slate-700/50 rounded-lg transition-colors cursor-pointer"
            >
              <SkipForward className="w-4 h-4 fill-current" />
            </button>

            <button
              onClick={handleReset}
              title="Reset Simulation"
              className="p-2 text-slate-400 hover:text-white hover:bg-slate-700/50 rounded-lg transition-colors cursor-pointer"
            >
              <RotateCcw className="w-4 h-4" />
            </button>

            {/* Speed slider */}
            <div className="h-6 w-px bg-slate-700 mx-1" />
            
            <div className="flex items-center gap-2 px-2 text-xs text-slate-400 font-semibold">
              <Clock className="w-3.5 h-3.5 text-slate-500" />
              <input
                type="range"
                min={200}
                max={2000}
                step={200}
                value={speedMs}
                onChange={(e) => setSpeedMs(Number(e.target.value))}
                className="w-16 h-1 bg-slate-700 rounded-lg appearance-none cursor-pointer accent-violet-500"
              />
              <span className="w-10 text-right">{speedMs}ms</span>
            </div>
          </div>
        </div>

        {/* Status Indicator */}
        {currentStep.status === "success" && (
          <div className="flex items-center gap-3 bg-emerald-500/10 border border-emerald-500/25 text-emerald-400 p-4 rounded-xl text-sm font-semibold">
            <CheckCircle2 className="w-5 h-5 shrink-0" />
            Parsing Successful! String '{testString}' fits the grammar grammar.
          </div>
        )}
        {currentStep.status === "error" && (
          <div className="flex items-center gap-3 bg-rose-500/10 border border-rose-500/25 text-rose-400 p-4 rounded-xl text-sm font-semibold">
            <XCircle className="w-5 h-5 shrink-0" />
            Parsing Error: {currentStep.action}
          </div>
        )}

        {/* Input buffer strip with glowing pointer */}
        <div className="glass-panel rounded-2xl p-6 space-y-4">
          <label className="text-xs text-slate-400 font-bold uppercase tracking-widest">
            Remaining Input Buffer
          </label>
          
          <div className="flex flex-col gap-3 font-mono">
            {/* Tokens box row */}
            <div className="flex items-center gap-2 overflow-x-auto py-2">
              {fullTokens.map((token, idx) => {
                const isMatched = idx < currentStep.input_pointer;
                const isCurrent = idx === currentStep.input_pointer;
                
                return (
                  <div
                    key={idx}
                    className={`flex flex-col items-center shrink-0 w-12 py-3 rounded-lg border text-sm font-semibold transition-all duration-300 relative
                      ${isCurrent
                        ? 'bg-violet-600/20 border-violet-500 text-violet-300 shadow-md shadow-violet-500/10 scale-105'
                        : isMatched
                          ? 'bg-slate-800/40 border-slate-800/80 text-slate-600 line-through opacity-50'
                          : 'bg-slate-800 border-slate-700/60 text-slate-300'
                      }
                    `}
                  >
                    {token}
                    
                    {/* Glowing Pointer */}
                    {isCurrent && (
                      <div className="absolute -bottom-1 left-1/2 -translate-x-1/2 translate-y-full flex flex-col items-center">
                        <span className="text-violet-400 text-xs animate-bounce font-bold">↑</span>
                        <span className="text-[9px] font-sans text-violet-500 font-bold uppercase tracking-wider scale-75 mt-0.5">Read</span>
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
            <div className="h-6" /> {/* Spacer for pointer height bounce */}
          </div>
        </div>

        {/* Three Panels Split: Stack, Info / Action */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          
          {/* Stack Panel (animates push/pop vertical stack) */}
          <div className="lg:col-span-1 glass-panel rounded-2xl p-6 space-y-4 flex flex-col h-[350px]">
            <div className="flex justify-between items-center border-b border-slate-800 pb-3">
              <label className="text-xs text-slate-400 font-bold uppercase tracking-widest">
                Parser Stack
              </label>
              <span className="text-[10px] text-slate-500 font-mono">
                Top
              </span>
            </div>

            {/* Stack elements */}
            <div className="flex-1 overflow-y-auto flex flex-col gap-2 pr-1 pt-1 justify-start">
              <AnimatePresence initial={false}>
                {currentStep.stack.map((sym: string, idx: number) => {
                  const isTop = idx === currentStep.stack.length - 1;
                  return (
                    <motion.div
                      key={`${sym}-${currentStep.stack.length - idx}`} // Uniquely key elements
                      initial={{ opacity: 0, x: -20, scale: 0.95 }}
                      animate={{ opacity: 1, x: 0, scale: 1 }}
                      exit={{ opacity: 0, x: 20, scale: 0.95 }}
                      transition={{ type: "spring", stiffness: 120, damping: 15 }}
                      className={`p-3 rounded-xl border text-sm font-mono text-center font-bold tracking-wide transition-all duration-200
                        ${isTop
                          ? 'bg-gradient-to-r from-violet-600/20 to-blue-500/20 border-violet-500/50 text-violet-300 shadow-md shadow-violet-500/5'
                          : 'bg-slate-800/60 border-slate-700/40 text-slate-400'
                        }
                      `}
                    >
                      {sym}
                    </motion.div>
                  );
                })}
              </AnimatePresence>
            </div>
            
            <div className="border-t border-slate-800 pt-3 text-center text-[10px] text-slate-500 font-mono">
              Bottom
            </div>
          </div>

          {/* Action History / Action details */}
          <div className="lg:col-span-2 glass-panel rounded-2xl p-6 space-y-6 flex flex-col h-[350px]">
            <div className="border-b border-slate-800 pb-3">
              <label className="text-xs text-slate-400 font-bold uppercase tracking-widest">
                Action taken at this step
              </label>
            </div>

            {/* Current Action Big Display */}
            <div className="flex-1 flex flex-col justify-center items-center p-6 text-center space-y-4 bg-slate-900/30 border border-slate-800/80 rounded-xl relative overflow-hidden">
              <div className="absolute top-2 left-2 text-[9px] text-slate-500 font-mono">
                Step {stepIdx + 1} of {steps.length}
              </div>
              
              <AnimatePresence mode="wait">
                <motion.div
                  key={stepIdx}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                  className="space-y-4"
                >
                  <h3 className="text-xl font-bold bg-gradient-to-r from-white to-slate-300 bg-clip-text text-transparent leading-relaxed max-w-md mx-auto">
                    {currentStep.action}
                  </h3>
                  
                  {currentStep.action.includes("Expand") && (
                    <div className="inline-flex items-center gap-1.5 px-3 py-1 bg-violet-500/10 border border-violet-500/20 rounded-full text-[11px] text-violet-400 font-semibold font-mono">
                      Predictive derivation
                    </div>
                  )}
                  {currentStep.action.includes("Match") && (
                    <div className="inline-flex items-center gap-1.5 px-3 py-1 bg-emerald-500/10 border border-emerald-500/20 rounded-full text-[11px] text-emerald-400 font-semibold font-mono">
                      Terminal matched & shifted
                    </div>
                  )}
                </motion.div>
              </AnimatePresence>
            </div>

            {/* Step-by-step progress slider */}
            <div className="space-y-1.5">
              <div className="flex justify-between text-[10px] text-slate-500 font-semibold">
                <span>Start</span>
                <span>{Math.round(((stepIdx + 1) / steps.length) * 100)}% Complete</span>
                <span>End</span>
              </div>
              <input
                type="range"
                min={0}
                max={steps.length - 1}
                value={stepIdx}
                onChange={(e) => {
                  setIsPlaying(false);
                  setStepIdx(Number(e.target.value));
                }}
                className="w-full h-1 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-violet-500"
              />
            </div>
          </div>
        </div>

      </div>
    </div>
  );
};
