import Markdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { useState } from 'react';

export default function ReportViewer({ report, status }) {
  const [copied, setCopied] = useState(false);

  if (!report && status !== 'complete') {
    return (
      <div className="flex items-center justify-center h-32 text-gray-400 text-sm">
        {status === 'failed' ? 'Run failed. No report generated.' : 'Report will appear here when complete...'}
      </div>
    );
  }

  const handleCopy = () => {
    navigator.clipboard.writeText(report);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="relative">
      <button
        onClick={handleCopy}
        className="absolute top-2 right-2 px-3 py-1 text-xs bg-gray-100 hover:bg-gray-200 rounded-md text-gray-600 transition-colors"
      >
        {copied ? 'Copied!' : 'Copy'}
      </button>
      <div className="prose prose-sm max-w-none p-4">
        <Markdown remarkPlugins={[remarkGfm]}>{report}</Markdown>
      </div>
    </div>
  );
}
