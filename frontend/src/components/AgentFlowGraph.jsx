const AGENTS = [
  { id: 'plan', label: 'Planner', x: 200, y: 30, color: '#6366f1' },
  { id: 'research', label: 'Researcher', x: 200, y: 110, color: '#22c55e' },
  { id: 'analyze', label: 'Analyst', x: 200, y: 190, color: '#a855f7' },
  { id: 'write', label: 'Writer', x: 200, y: 270, color: '#f97316' },
  { id: 'critique', label: 'Critic', x: 200, y: 350, color: '#ef4444' },
];

const EDGES = [
  { from: 'plan', to: 'research' },
  { from: 'research', to: 'analyze' },
  { from: 'analyze', to: 'write' },
  { from: 'write', to: 'critique' },
];

const FEEDBACK_EDGES = [
  { from: 'critique', to: 'write', label: 'revise' },
  { from: 'critique', to: 'research', label: 'more research' },
];

function getNode(id) {
  return AGENTS.find(a => a.id === id);
}

export default function AgentFlowGraph({ activeAgent, completedAgents = [], traces = [] }) {
  return (
    <svg viewBox="0 0 400 420" className="w-full h-full" style={{ maxHeight: '420px' }}>
      {EDGES.map(edge => {
        const from = getNode(edge.from);
        const to = getNode(edge.to);
        return (
          <line
            key={`${edge.from}-${edge.to}`}
            x1={from.x} y1={from.y + 22}
            x2={to.x} y2={to.y - 2}
            stroke="#d1d5db" strokeWidth="2"
          />
        );
      })}

      {FEEDBACK_EDGES.map(edge => {
        const from = getNode(edge.from);
        const to = getNode(edge.to);
        const cx = edge.to === 'write' ? 340 : 60;
        return (
          <g key={`fb-${edge.from}-${edge.to}`}>
            <path
              d={`M ${from.x + 80} ${from.y + 10} Q ${cx} ${(from.y + to.y) / 2} ${to.x + 80} ${to.y + 10}`}
              fill="none" stroke="#e5e7eb" strokeWidth="1.5" strokeDasharray="4 3"
            />
            <text
              x={cx + (edge.to === 'write' ? -8 : 8)}
              y={(from.y + to.y) / 2}
              textAnchor={edge.to === 'write' ? 'end' : 'start'}
              className="text-[9px] fill-gray-400"
            >
              {edge.label}
            </text>
          </g>
        );
      })}

      {AGENTS.map(agent => {
        const isActive = activeAgent === agent.id;
        const isCompleted = completedAgents.includes(agent.id);
        const trace = traces.find(t => t.agent === agent.id);

        return (
          <g key={agent.id}>
            {isActive && (
              <rect
                x={agent.x - 72} y={agent.y - 14}
                width="144" height="48" rx="12"
                fill={agent.color} opacity="0.15"
                style={{ animation: 'pulse-dot 1.5s ease-in-out infinite' }}
              />
            )}
            <rect
              x={agent.x - 65} y={agent.y - 10}
              width="130" height="40" rx="8"
              fill={isCompleted ? '#f0fdf4' : isActive ? '#eef2ff' : 'white'}
              stroke={isCompleted ? '#22c55e' : isActive ? agent.color : '#e5e7eb'}
              strokeWidth={isActive ? 2 : 1}
            />
            <text
              x={agent.x} y={agent.y + 7}
              textAnchor="middle"
              className="text-xs font-semibold"
              fill={isActive ? agent.color : isCompleted ? '#16a34a' : '#374151'}
            >
              {isCompleted ? '✓ ' : ''}{agent.label}
            </text>
            {trace && (
              <text
                x={agent.x} y={agent.y + 22}
                textAnchor="middle"
                className="text-[9px]"
                fill="#9ca3af"
              >
                {Math.round(trace.latency_ms)}ms
              </text>
            )}
          </g>
        );
      })}
    </svg>
  );
}
