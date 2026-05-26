const STATUS_STYLES = {
  planning: 'bg-blue-100 text-blue-700',
  researching: 'bg-green-100 text-green-700',
  analyzing: 'bg-purple-100 text-purple-700',
  writing: 'bg-orange-100 text-orange-700',
  reviewing: 'bg-red-100 text-red-700',
  complete: 'bg-emerald-100 text-emerald-700',
  failed: 'bg-red-200 text-red-800',
};

export default function StatusBadge({ status }) {
  const style = STATUS_STYLES[status] || 'bg-gray-100 text-gray-700';
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${style}`}>
      {status}
    </span>
  );
}
