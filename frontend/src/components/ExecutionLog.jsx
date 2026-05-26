import { useEffect, useRef } from 'react';

const AGENT_COLORS = {
  planner: 'bg-indigo-100 text-indigo-700',
  researcher: 'bg-green-100 text-green-700',
  analyst: 'bg-purple-100 text-purple-700',
  writer: 'bg-orange-100 text-orange-700',
  critic: 'bg-red-100 text-red-700',
  system: 'bg-gray-100 text-gray-700',
};

export default function ExecutionLog({ entries = [] }) {
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [entries.length]);

  if (entries.length === 0) {
    return (
      <div className="flex items-center justify-center h-full text-gray-400 text-sm">
        Waiting for agent execution...
      </div>
    );
  }

  return (
    <div className="overflow-y-auto h-full space-y-2 p-3 font-mono text-xs">
      {entries.map((entry, i) => (
        <div key={i} className="flex items-start gap-2">
          <span className="text-gray-400 shrink-0 w-16">{entry.time}</span>
          <span className={`px-1.5 py-0.5 rounded text-[10px] font-medium shrink-0 ${AGENT_COLORS[entry.agent] || AGENT_COLORS.system}`}>
            {entry.agent}
          </span>
          <span className="text-gray-700">{entry.message}</span>
        </div>
      ))}
      <div ref={endRef} />
    </div>
  );
}
