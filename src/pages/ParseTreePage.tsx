import React, { useState, useEffect } from 'react';
import ReactFlow, { Background, Controls } from 'reactflow';
import 'reactflow/dist/style.css';
import { 
  Download, 
  Play, 
  Pause, 
  SkipForward, 
  SkipBack, 
  RotateCcw
} from 'lucide-react';

interface ParseTreePageProps {
  simulationResult: any;
}

export const ParseTreePage: React.FC<ParseTreePageProps> = ({ simulationResult }) => {
  const [stepIdx, setStepIdx] = useState<number>(0);
  const [isPlaying, setIsPlaying] = useState<boolean>(false);
  
  const steps = simulationResult?.steps || [];
  const currentStep = steps[stepIdx];

  // Auto-play hook
  useEffect(() => {
    let timer: any = null;
    if (isPlaying && steps.length > 0) {
      if (stepIdx < steps.length - 1) {
        timer = setTimeout(() => {
          setStepIdx(prev => prev + 1);
        }, 1000);
      } else {
        setIsPlaying(false);
      }
    }
    return () => {
      if (timer) clearTimeout(timer);
    };
  }, [isPlaying, stepIdx, steps]);

  if (!simulationResult) {
    return (
      <div className="flex-1 flex items-center justify-center p-8 text-slate-400">
        Please run the grammar parsing simulation on the 'Parse Animation' tab first.
      </div>
    );
  }

  const nodes = currentStep?.tree_nodes || [];
  const edges = currentStep?.tree_edges || [];

  // Export React Flow tree to vector SVG
  const handleExportSVG = () => {
    if (nodes.length === 0) return;
    
    // Find boundary coordinates of the tree
    let minX = Infinity, maxX = -Infinity;
    let minY = Infinity, maxY = -Infinity;
    
    nodes.forEach((node: any) => {
      const { x, y } = node.position || { x: 0, y: 0 };
      if (x < minX) minX = x;
      if (x > maxX) maxX = x;
      if (y < minY) minY = y;
      if (y > maxY) maxY = y;
    });

    // Handle single node or zero width cases
    if (minX === maxX) {
      minX -= 100;
      maxX += 100;
    }
    if (minY === maxY) {
      minY -= 50;
      maxY += 100;
    }

    // Node bounds dimensions
    const nodeWidth = 90;
    const nodeHeight = 36;
    const padding = 60;
    
    const svgWidth = maxX - minX + nodeWidth + padding * 2;
    const svgHeight = maxY - minY + nodeHeight + padding * 2;
    
    const viewBoxX = minX - padding;
    const viewBoxY = minY - padding;

    // Create SVG content
    let svgContent = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${viewBoxX} ${viewBoxY} ${svgWidth} ${svgHeight}" width="${svgWidth}" height="${svgHeight}">\n`;
    
    // Background style
    svgContent += `  <rect x="${viewBoxX}" y="${viewBoxY}" width="${svgWidth}" height="${svgHeight}" fill="#0F172A" />\n`;
    
    // Draw Connections/Edges
    edges.forEach((edge: any) => {
      const sourceNode = nodes.find((n: any) => n.id === edge.source);
      const targetNode = nodes.find((n: any) => n.id === edge.target);
      
      if (sourceNode && targetNode) {
        const sx = sourceNode.position.x + nodeWidth / 2;
        const sy = sourceNode.position.y + nodeHeight;
        const tx = targetNode.position.x + nodeWidth / 2;
        const ty = targetNode.position.y;
        
        // Draw line or Bezier curve
        // Using a smooth quadratic curve
        const mx = sx;
        const my = (sy + ty) / 2;
        svgContent += `  <path d="M ${sx} ${sy} Q ${mx} ${my} ${tx} ${ty}" fill="none" stroke="#475569" stroke-width="2" />\n`;
      }
    });

    // Draw Nodes
    nodes.forEach((node: any) => {
      const { x, y } = node.position;
      const label = node.data.label;
      const isEpsilon = label === 'ε';
      
      // Determine color themes
      let bg = "#3B82F6"; // Default Blue
      let border = "#2563EB";
      
      if (isEpsilon) {
        bg = "#4B5563";
        border = "#374151";
      } else if (node.style?.background === "#10B981") { // Matched green
        bg = "#10B981";
        border = "#059669";
      } else if (node.style?.background === "#8B5CF6") { // Root purple
        bg = "#8B5CF6";
        border = "#7C3AED";
      } else if (node.style?.background === "#3B82F6") {
        bg = "#3B82F6";
        border = "#2563EB";
      } else {
        // Fallback for terminal colors
        const isNt = label[0].isupper();
        bg = isNt ? "#3B82F6" : "#10B981";
        border = isNt ? "#2563EB" : "#059669";
      }

      svgContent += `  <g id="${node.id}">\n`;
      svgContent += `    <rect x="${x}" y="${y}" width="${nodeWidth}" height="${nodeHeight}" rx="6" fill="${bg}" stroke="${border}" stroke-width="1.5" />\n`;
      svgContent += `    <text x="${x + nodeWidth / 2}" y="${y + 22}" fill="#FFFFFF" font-family="system-ui, sans-serif" font-size="12" font-weight="bold" text-anchor="middle">${label}</text>\n`;
      svgContent += `  </g>\n`;
    });

    svgContent += `</svg>`;

    // Download file
    const blob = new Blob([svgContent], { type: "image/svg+xml" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "parse_tree.svg";
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="flex-1 flex flex-col h-screen overflow-hidden">
      
      {/* Top Header Controls bar */}
      <div className="bg-[#1E293B] border-b border-slate-800 p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4 shrink-0">
        <div>
          <h2 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2">
            Parse Tree Canvas
            <span className="text-[10px] bg-violet-500/10 border border-violet-500/20 text-violet-400 px-2 py-0.5 rounded-full font-bold uppercase tracking-wider">
              React Flow
            </span>
          </h2>
          <p className="text-xs text-slate-400 mt-0.5">Visualize the syntax tree structure. Grows step-by-step as you parse.</p>
        </div>

        {/* Tree controls */}
        <div className="flex items-center gap-3 flex-wrap">
          
          {/* Play/Pause controls */}
          <div className="flex items-center gap-2 bg-slate-900/40 p-1.5 rounded-lg border border-slate-800">
            <button
              onClick={() => { setIsPlaying(false); setStepIdx(prev => Math.max(0, prev - 1)); }}
              disabled={stepIdx === 0}
              className="p-1.5 text-slate-400 hover:text-white disabled:opacity-30 rounded cursor-pointer"
            >
              <SkipBack className="w-3.5 h-3.5" />
            </button>
            <button
              onClick={() => setIsPlaying(!isPlaying)}
              className="p-1.5 bg-violet-600 hover:bg-violet-500 text-white rounded cursor-pointer"
            >
              {isPlaying ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5" />}
            </button>
            <button
              onClick={() => { setIsPlaying(false); setStepIdx(prev => Math.min(steps.length - 1, prev + 1)); }}
              disabled={stepIdx === steps.length - 1}
              className="p-1.5 text-slate-400 hover:text-white disabled:opacity-30 rounded cursor-pointer"
            >
              <SkipForward className="w-3.5 h-3.5" />
            </button>
            <button
              onClick={() => { setIsPlaying(false); setStepIdx(0); }}
              className="p-1.5 text-slate-400 hover:text-white rounded cursor-pointer"
            >
              <RotateCcw className="w-3.5 h-3.5" />
            </button>
          </div>

          <span className="text-[11px] font-mono text-slate-500 px-1">
            Step {stepIdx + 1}/{steps.length}
          </span>

          <button
            onClick={handleExportSVG}
            disabled={nodes.length === 0}
            className="flex items-center gap-1.5 bg-slate-800 hover:bg-slate-700 disabled:opacity-40 text-slate-200 border border-slate-700/80 px-3.5 py-2 rounded-lg text-xs font-semibold shadow transition-colors cursor-pointer"
          >
            <Download className="w-3.5 h-3.5 text-violet-400" />
            Export Tree SVG
          </button>
        </div>
      </div>

      {/* React Flow Container */}
      <div className="flex-1 relative bg-[#0F172A]">
        {nodes.length > 0 ? (
          <ReactFlow
            nodes={nodes}
            edges={edges}
            fitView
            fitViewOptions={{ padding: 0.2 }}
            minZoom={0.2}
            maxZoom={1.5}
          >
            <Background color="#334155" gap={20} size={1.2} />
            <Controls showInteractive={false} />
          </ReactFlow>
        ) : (
          <div className="absolute inset-0 flex items-center justify-center text-slate-500 text-sm">
            Initializing Tree Canvas...
          </div>
        )}
      </div>

    </div>
  );
};
