import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import StatsCard from '../components/StatsCard';
import StatusBadge from '../components/StatusBadge';
import { getMetrics, listRuns } from '../services/researchService';

export default function Dashboard() {
  const [metrics, setMetrics] = useState(null);
  const [recentRuns, setRecentRuns] = useState([]);

  useEffect(() => {
    getMetrics().then(setMetrics).catch(() => {});
    listRuns(10).then(setRecentRuns).catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <Link
          to="/new"
          className="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm font-medium hover:bg-indigo-700 transition-colors no-underline"
        >
          + New Research
        </Link>
      </div>

      {metrics && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatsCard label="Total Runs" value={metrics.total_runs} color="indigo" />
          <StatsCard
            label="Avg Duration"
            value={metrics.avg_duration_seconds ? `${metrics.avg_duration_seconds.toFixed(1)}s` : '--'}
            color="green"
          />
          <StatsCard
            label="Total Tokens"
            value={(metrics.total_input_tokens + metrics.total_output_tokens).toLocaleString()}
            color="amber"
          />
          <StatsCard
            label="Total Cost"
            value={`$${metrics.total_estimated_cost_usd.toFixed(4)}`}
            color="rose"
          />
        </div>
      )}

      <div className="bg-white rounded-xl border border-gray-200">
        <div className="px-5 py-3 border-b border-gray-100">
          <h2 className="text-sm font-semibold text-gray-700">Recent Runs</h2>
        </div>
        {recentRuns.length === 0 ? (
          <div className="p-8 text-center text-gray-400 text-sm">
            No research runs yet. Start your first one!
          </div>
        ) : (
          <div className="divide-y divide-gray-50">
            {recentRuns.map(run => (
              <Link
                key={run.id}
                to={`/run/${run.id}`}
                className="flex items-center justify-between px-5 py-3 hover:bg-gray-50 transition-colors no-underline"
              >
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900 truncate">{run.query}</p>
                  <p className="text-xs text-gray-400 mt-0.5">
                    {new Date(run.created_at).toLocaleString()} &middot; {run.iterations} iteration{run.iterations !== 1 ? 's' : ''}
                  </p>
                </div>
                <div className="flex items-center gap-3 ml-4">
                  {run.duration_seconds && (
                    <span className="text-xs text-gray-400">{run.duration_seconds.toFixed(1)}s</span>
                  )}
                  <StatusBadge status={run.status} />
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
