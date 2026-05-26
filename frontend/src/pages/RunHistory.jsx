import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import StatusBadge from '../components/StatusBadge';
import { listRuns, deleteRun } from '../services/researchService';
import toast from 'react-hot-toast';

export default function RunHistory() {
  const [runs, setRuns] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchRuns = () => {
    listRuns(100).then(setRuns).catch(() => {}).finally(() => setLoading(false));
  };

  useEffect(fetchRuns, []);

  const handleDelete = async (e, runId) => {
    e.preventDefault();
    e.stopPropagation();
    try {
      await deleteRun(runId);
      toast.success('Run deleted');
      fetchRuns();
    } catch {
      toast.error('Failed to delete');
    }
  };

  if (loading) {
    return <div className="text-center py-12 text-gray-400">Loading...</div>;
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-gray-900">Run History</h1>

      {runs.length === 0 ? (
        <div className="bg-white rounded-xl border border-gray-200 p-12 text-center">
          <p className="text-gray-400 text-sm">No research runs yet.</p>
          <Link to="/new" className="text-indigo-600 text-sm hover:underline mt-2 inline-block">Start your first research</Link>
        </div>
      ) : (
        <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
          <table className="w-full text-sm text-left">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase">Query</th>
                <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase">Status</th>
                <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase">Iterations</th>
                <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase">Duration</th>
                <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase">Cost</th>
                <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase">Date</th>
                <th className="px-4 py-3"></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {runs.map(run => (
                <tr key={run.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3">
                    <Link to={`/run/${run.id}`} className="text-gray-900 font-medium hover:text-indigo-600 no-underline truncate block max-w-xs">
                      {run.query}
                    </Link>
                  </td>
                  <td className="px-4 py-3"><StatusBadge status={run.status} /></td>
                  <td className="px-4 py-3 text-gray-600">{run.iterations}</td>
                  <td className="px-4 py-3 text-gray-600">{run.duration_seconds ? `${run.duration_seconds.toFixed(1)}s` : '--'}</td>
                  <td className="px-4 py-3 text-gray-600">${run.estimated_cost_usd?.toFixed(4) || '0.0000'}</td>
                  <td className="px-4 py-3 text-gray-400 text-xs">{new Date(run.created_at).toLocaleDateString()}</td>
                  <td className="px-4 py-3">
                    <button
                      onClick={(e) => handleDelete(e, run.id)}
                      className="text-gray-300 hover:text-red-500 text-xs transition-colors"
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
