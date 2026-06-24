import React from 'react';
import { 
  Terminal, 
  Settings, 
  Layers, 
  Grid, 
  Play, 
  GitBranch, 
  BookOpen
} from 'lucide-react';

interface SidebarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  isAnalyzed: boolean;
}

export const Sidebar: React.FC<SidebarProps> = ({ activeTab, setActiveTab, isAnalyzed }) => {
  const menuItems = [
    { id: 'dashboard', name: 'Grammar Input', icon: Terminal, requiresAnalysis: false },
    { id: 'transformations', name: 'Transformations', icon: Layers, requiresAnalysis: true },
    { id: 'first-follow', name: 'FIRST & FOLLOW', icon: BookOpen, requiresAnalysis: true },
    { id: 'll1-table', name: 'LL(1) Table', icon: Grid, requiresAnalysis: true },
    { id: 'parser-animation', name: 'Parse Animation', icon: Play, requiresAnalysis: true },
    { id: 'parse-tree', name: 'Parse Tree', icon: GitBranch, requiresAnalysis: true },
  ];

  return (
    <aside className="w-64 bg-[#1E293B] border-r border-slate-800 flex flex-col h-screen shrink-0">
      {/* Brand Header */}
      <div className="p-6 border-b border-slate-800 flex items-center gap-3">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-violet-600 to-blue-500 flex items-center justify-center shadow-lg shadow-violet-500/25">
          <Settings className="w-5 h-5 text-white animate-spin-slow" />
        </div>
        <div>
          <h1 className="font-bold text-lg leading-tight bg-gradient-to-r from-white to-slate-400 bg-clip-text text-transparent">
            Grammar Explorer
          </h1>
          <span className="text-xs text-slate-500 font-medium">Compiler Design Tool</span>
        </div>
      </div>

      {/* Navigation Links */}
      <nav className="flex-1 px-4 py-6 space-y-1">
        {menuItems.map((item) => {
          const Icon = item.icon;
          const isDisabled = item.requiresAnalysis && !isAnalyzed;
          const isActive = activeTab === item.id;
          
          return (
            <button
              key={item.id}
              disabled={isDisabled}
              onClick={() => setActiveTab(item.id)}
              className={`w-full flex items-center gap-3.5 px-4 py-3 rounded-xl text-sm font-medium transition-all duration-200 relative group
                ${isActive 
                  ? 'bg-gradient-to-r from-violet-600/10 to-blue-500/10 border border-violet-500/25 text-violet-400 shadow-inner' 
                  : isDisabled
                    ? 'text-slate-600 cursor-not-allowed opacity-50'
                    : 'text-slate-400 hover:bg-slate-800/50 hover:text-slate-200 border border-transparent'
                }
              `}
            >
              {/* Active bar */}
              {isActive && (
                <div className="absolute left-0 top-1/4 bottom-1/4 w-1 bg-gradient-to-b from-violet-500 to-blue-500 rounded-r-full" />
              )}
              
              <Icon className={`w-5 h-5 transition-transform duration-200 ${isActive ? 'scale-110 text-violet-400' : 'text-slate-500 group-hover:text-slate-300'}`} />
              
              <span className="flex-1 text-left">{item.name}</span>
              
              {isDisabled && (
                <span className="text-[10px] bg-slate-800 text-slate-500 px-1.5 py-0.5 rounded font-semibold uppercase tracking-wider scale-90">
                  Locked
                </span>
              )}
            </button>
          );
        })}
      </nav>

    </aside>
  );
};
