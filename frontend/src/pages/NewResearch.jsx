import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';
import { createResearch } from '../services/researchService';

const EXAMPLES = [
  "What are the latest breakthroughs in quantum computing and their practical applications?",
  "How is artificial intelligence transforming drug discovery and pharmaceutical research?",
  "What are the economic and environmental impacts of transitioning to renewable energy by 2050?",
];

export default function NewResearch() {
  const [query, setQuery] = useState('');
  const [maxIterations, setMaxIterations] = useState(3);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    try {
      const { run_id } = await createResearch(query.trim(), maxIterations);
      toast.success('Research started!');
      navigate(`/run/${run_id}`);
    } catch (err) {
      toast.error('Failed to start research');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">New Research</h1>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Research Question</label>
          <textarea
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Enter a complex research question..."
            rows={4}
            className="w-full px-4 py-3 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent resize-none"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Max Iterations: {maxIterations}
          </label>
          <input
            type="range"
            min={1}
            max={5}
            value={maxIterations}
            onChange={(e) => setMaxIterations(Number(e.target.value))}
            className="w-full accent-indigo-600"
          />
          <div className="flex justify-between text-xs text-gray-400">
            <span>Quick (1)</span>
            <span>Thorough (5)</span>
          </div>
        </div>

        <button
          type="submit"
          disabled={loading || !query.trim()}
          className="w-full py-3 bg-indigo-600 text-white rounded-lg text-sm font-medium hover:bg-indigo-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
        >
          {loading ? 'Starting...' : 'Start Research'}
        </button>
      </form>

      <div>
        <p className="text-xs text-gray-400 mb-2 uppercase font-medium">Example queries</p>
        <div className="space-y-2">
          {EXAMPLES.map((example, i) => (
            <button
              key={i}
              onClick={() => setQuery(example)}
              className="w-full text-left px-4 py-3 bg-white border border-gray-200 rounded-lg text-sm text-gray-600 hover:bg-gray-50 hover:border-gray-300 transition-colors"
            >
              {example}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
