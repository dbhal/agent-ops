import { useEffect, useState, useCallback } from 'react';
import { useParams } from 'react-router-dom';
import AgentFlowGraph from '../components/AgentFlowGraph';
import ExecutionLog from '../components/ExecutionLog';
import MetricsPanel from '../components/MetricsPanel';
import ReportViewer from '../components/ReportViewer';
import StatusBadge from '../components/StatusBadge';
import { getRun, streamRun } from '../services/researchService';

const AGENT_NAME_MAP = {
  plan: 'planner',
  planner: 'plan',
  research: 'researcher',
  researcher: 'research',
  analyze: 'analyst',
  analyst: 'analyze',
  write: 'writer',
  writer: 'write',
  critique: 'critic',
  critic: 'critique',
};

function toGraphId(agentName) {
  return AGENT_NAME_MAP[agentName] || agentName;
}

function formatTime() {
  return new Date().toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit' });
}

export default function RunDetail() {
  const { runId } = useParams();
  const [status, setStatus] = useState('connecting');
  const [activeAgent, setActiveAgent] = useState(null);
  const [completedAgents, setCompletedAgents] = useState([]);
  const [logEntries, setLogEntries] = useState([]);
  const [traces, setTraces] = useState([]);
  const [report, setReport] = useState(null);
  const [runData, setRunData] = useState(null);
  const [query, setQuery] = useState('');

  const addLog = useCallback((agent, message) => {
    setLogEntries(prev => [...prev, { time: formatTime(), agent, message }]);
  }, []);

  useEffect(() => {
    getRun(runId).then(data => {
      setRunData(data);
      setQuery(data.query);
      if (data.status === 'complete' || data.status === 'failed') {
        setStatus(data.status);
        setReport(data.report);
        return;
      }
    }).catch(() => {});

    const evtSource = streamRun(runId, (eventType, data) => {
      switch (eventType) {
        case 'run_started':
          setStatus('planning');
          setQuery(data.query || '');
          addLog('system', 'Research run started');
          break;

        case 'status_update':
          setStatus(data.status);
          const statusAgentMap = {
            researching: 'research',
            analyzing: 'analyze',
            writing: 'write',
            reviewing: 'critique',
            planning: 'plan',
          };
          if (statusAgentMap[data.status]) {
            setActiveAgent(statusAgentMap[data.status]);
          }
          addLog('system', `Status: ${data.status}`);
          break;

        case 'agent_complete': {
          const graphId = toGraphId(data.agent);
          setCompletedAgents(prev => [...new Set([...prev, graphId])]);
          setActiveAgent(null);
          setTraces(prev => [...prev, data]);
          addLog(data.agent, `Completed in ${Math.round(data.latency_ms)}ms (${data.input_tokens + data.output_tokens} tokens)`);
          if (data.output_preview) {
            addLog(data.agent, data.output_preview.substring(0, 200) + (data.output_preview.length > 200 ? '...' : ''));
          }
          break;
        }

        case 'critic_decision':
          addLog('critic', `Decision: ${data.decision}${data.feedback ? ` — ${data.feedback.substring(0, 150)}` : ''}`);
          if (data.decision !== 'approve') {
            setCompletedAgents([]);
            addLog('system', `Iteration ${data.iteration}: Looping back for ${data.decision === 'more_research' ? 'more research' : 'report revision'}`);
          }
          break;

        case 'run_complete':
          setStatus('complete');
          addLog('system', `Run complete in ${data.duration_seconds?.toFixed(1)}s — $${data.estimated_cost_usd?.toFixed(4)}`);
          getRun(runId).then(d => {
            setReport(d.report);
            setRunData(d);
          }).catch(() => {});
          break;

        case 'run_failed':
          setStatus('failed');
          addLog('system', `Run failed: ${data.error}`);
          break;
      }
    });

    return () => evtSource.close();
  }, [runId, addLog]);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-gray-900 truncate max-w-xl">{query || 'Loading...'}</h1>
          <p className="text-xs text-gray-400 mt-0.5">Run: {runId.substring(0, 8)}...</p>
        </div>
        <StatusBadge status={status} />
      </div>

      <div className="grid grid-cols-12 gap-4" style={{ height: '440px' }}>
        <div className="col-span-3 bg-white rounded-xl border border-gray-200 p-2">
          <p className="text-xs font-semibold text-gray-500 uppercase px-2 pt-1 pb-2">Agent Flow</p>
          <AgentFlowGraph activeAgent={activeAgent} completedAgents={completedAgents} traces={traces} />
        </div>

        <div className="col-span-6 bg-white rounded-xl border border-gray-200 overflow-hidden flex flex-col">
          <p className="text-xs font-semibold text-gray-500 uppercase px-4 pt-3 pb-2">Execution Log</p>
          <div className="flex-1 overflow-hidden">
            <ExecutionLog entries={logEntries} />
          </div>
        </div>

        <div className="col-span-3 bg-white rounded-xl border border-gray-200 overflow-y-auto">
          <p className="text-xs font-semibold text-gray-500 uppercase px-3 pt-3 pb-1">Metrics</p>
          <MetricsPanel traces={traces} />
        </div>
      </div>

      <div className="bg-white rounded-xl border border-gray-200">
        <p className="text-xs font-semibold text-gray-500 uppercase px-5 pt-3 pb-1">Research Report</p>
        <ReportViewer report={report} status={status} />
      </div>
    </div>
  );
}
