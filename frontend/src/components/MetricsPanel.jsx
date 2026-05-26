const COST_RATES = {
  'gpt-4o-mini': { input: 0.15, output: 0.60 },
  'claude-sonnet-4-20250514': { input: 3.00, output: 15.00 },
};

function estimateCost(model, inputTokens, outputTokens) {
  const rates = COST_RATES[model] || { input: 1.0, output: 3.0 };
  return (inputTokens * rates.input + outputTokens * rates.output) / 1_000_000;
}

export default function MetricsPanel({ traces = [] }) {
  const totalInput = traces.reduce((s, t) => s + (t.input_tokens || 0), 0);
  const totalOutput = traces.reduce((s, t) => s + (t.output_tokens || 0), 0);
  const totalCost = traces.reduce((s, t) => s + estimateCost(t.model, t.input_tokens || 0, t.output_tokens || 0), 0);
  const totalLatency = traces.reduce((s, t) => s + (t.latency_ms || 0), 0);

  return (
    <div className="space-y-3 p-3">
      <div className="grid grid-cols-2 gap-2">
        <div className="bg-blue-50 rounded-lg p-2 text-center">
          <p className="text-[10px] text-blue-500 uppercase">Input Tokens</p>
          <p className="text-sm font-bold text-blue-700">{totalInput.toLocaleString()}</p>
        </div>
        <div className="bg-purple-50 rounded-lg p-2 text-center">
          <p className="text-[10px] text-purple-500 uppercase">Output Tokens</p>
          <p className="text-sm font-bold text-purple-700">{totalOutput.toLocaleString()}</p>
        </div>
        <div className="bg-amber-50 rounded-lg p-2 text-center">
          <p className="text-[10px] text-amber-500 uppercase">Total Time</p>
          <p className="text-sm font-bold text-amber-700">{(totalLatency / 1000).toFixed(1)}s</p>
        </div>
        <div className="bg-green-50 rounded-lg p-2 text-center">
          <p className="text-[10px] text-green-500 uppercase">Est. Cost</p>
          <p className="text-sm font-bold text-green-700">${totalCost.toFixed(4)}</p>
        </div>
      </div>

      {traces.length > 0 && (
        <div className="space-y-1.5">
          <p className="text-[10px] text-gray-400 uppercase font-medium">Agent Breakdown</p>
          {traces.map((t, i) => (
            <div key={i} className="flex items-center justify-between bg-gray-50 rounded px-2 py-1.5 text-xs">
              <div>
                <span className="font-medium text-gray-700">{t.agent}</span>
                <span className="text-gray-400 ml-1">({t.provider}/{t.model?.split('-').slice(-2).join('-')})</span>
              </div>
              <div className="text-gray-500">
                {Math.round(t.latency_ms)}ms
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
