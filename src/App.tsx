import { useState } from 'react';
import { Sidebar } from './components/Sidebar';
import { Dashboard } from './pages/Dashboard';
import { TransformationPage } from './pages/TransformationPage';
import { FirstFollowPage } from './pages/FirstFollowPage';
import { LL1TablePage } from './pages/LL1TablePage';
import { ParseAnimationPage } from './pages/ParseAnimationPage';
import { ParseTreePage } from './pages/ParseTreePage';

const API_BASE = ""; // Relative URL: Vite proxy in dev, Vercel serverless in prod

const DEFAULT_GRAMMAR = "E -> E + T | T\nT -> T * F | F\nF -> ( E ) | id";
const DEFAULT_TEST_STRING = "id + id * id";

function App() {
  const [activeTab, setActiveTab] = useState<string>('dashboard');
  const [grammar, setGrammar] = useState<string>(DEFAULT_GRAMMAR);
  const [testString, setTestString] = useState<string>(DEFAULT_TEST_STRING);
  
  // API States
  const [loading, setLoading] = useState<boolean>(false);
  const [simLoading, setSimLoading] = useState<boolean>(false);
  const [exportLoading, setExportLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  
  const [analysisResult, setAnalysisResult] = useState<any>(null);
  const [simulationResult, setSimulationResult] = useState<any>(null);

  // Trigger full parsing and transformation pipeline
  const handleAnalyze = async () => {
    setLoading(true);
    setError(null);
    setSimulationResult(null); // Clear previous simulations
    
    try {
      const response = await fetch(`${API_BASE}/api/analyze`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ grammar }),
      });
      
      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.detail || "Server failed to process grammar.");
      }
      
      setAnalysisResult(data);
      // Auto pre-simulate when analysis completes
      await handleSimulateInternal(grammar, testString);
      
    } catch (err: any) {
      setError(err.message || "Could not connect to FastAPI server. Make sure the backend is running.");
      setAnalysisResult(null);
    } finally {
      setLoading(false);
    }
  };

  // Run token simulation
  const handleSimulate = async () => {
    setSimLoading(true);
    try {
      await handleSimulateInternal(grammar, testString);
    } finally {
      setSimLoading(false);
    }
  };

  const handleSimulateInternal = async (g: string, text: string) => {
    try {
      const response = await fetch(`${API_BASE}/api/parse-simulate`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ grammar: g, test_string: text }),
      });
      
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "Simulation failed.");
      }
      setSimulationResult(data);
    } catch (err: any) {
      console.error(err);
    }
  };

  // Excel report exporter
  const handleExportExcel = async () => {
    setExportLoading(true);
    try {
      const response = await fetch(`${API_BASE}/api/export/excel`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ grammar }),
      });
      
      if (!response.ok) {
        throw new Error("Failed to export Excel.");
      }
      
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", "grammar_analysis.xlsx");
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (err: any) {
      alert("Error exporting Excel: " + err.message);
    } finally {
      setExportLoading(false);
    }
  };

  // Main navigation tab routing
  const renderContent = () => {
    switch (activeTab) {
      case 'dashboard':
        return (
          <Dashboard
            grammar={grammar}
            setGrammar={setGrammar}
            testString={testString}
            setTestString={setTestString}
            onAnalyze={handleAnalyze}
            loading={loading}
            error={error}
            analysisResult={analysisResult}
          />
        );
      case 'transformations':
        return (
          <TransformationPage
            leftRecursionData={analysisResult?.left_recursion}
            leftFactoringData={analysisResult?.left_factoring}
          />
        );
      case 'first-follow':
        return (
          <FirstFollowPage
            nonTerminals={analysisResult?.final_grammar.non_terminals || []}
            terminals={analysisResult?.final_grammar.terminals || []}
            firstSets={analysisResult?.first_sets || {}}
            followSets={analysisResult?.follow_sets || {}}
          />
        );
      case 'll1-table':
        return (
          <LL1TablePage
            grammarText={grammar}
            nonTerminals={analysisResult?.final_grammar.non_terminals || []}
            terminals={analysisResult?.final_grammar.terminals || []}
            table={analysisResult?.parsing_table || {}}
            conflicts={analysisResult?.conflicts || []}
            isLl1={analysisResult?.is_ll1 ?? true}
            onExportExcel={handleExportExcel}
            exportLoading={exportLoading}
          />
        );
      case 'parser-animation':
        return (
          <ParseAnimationPage
            testString={testString}
            simulationResult={simulationResult}
            onSimulate={handleSimulate}
            simLoading={simLoading}
          />
        );
      case 'parse-tree':
        return (
          <ParseTreePage
            simulationResult={simulationResult}
          />
        );
      default:
        return (
          <div className="flex-1 p-8 text-slate-400">View not found</div>
        );
    }
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#0F172A]">
      <Sidebar 
        activeTab={activeTab} 
        setActiveTab={setActiveTab} 
        isAnalyzed={analysisResult !== null} 
      />
      <main className="flex-1 flex flex-col min-w-0 h-full overflow-hidden bg-[#0F172A]">
        {renderContent()}
      </main>
    </div>
  );
}

export default App;
