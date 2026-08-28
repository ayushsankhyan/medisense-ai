const STATUS_STYLES: Record<string, string> = {
  UPLOADED: 'bg-slate-100 text-slate-700',
  OCR_PROCESSING: 'bg-amber-100 text-amber-800',
  OCR_COMPLETED: 'bg-blue-100 text-blue-800',
  OCR_FAILED: 'bg-red-100 text-red-800',
  AI_ANALYSIS_PROCESSING: 'bg-amber-100 text-amber-800',
  AI_ANALYSIS_COMPLETED: 'bg-green-100 text-green-800',
  AI_ANALYSIS_FAILED: 'bg-red-100 text-red-800',
  PENDING: 'bg-slate-100 text-slate-700',
  PROCESSING: 'bg-amber-100 text-amber-800',
  COMPLETED: 'bg-green-100 text-green-800',
  FAILED: 'bg-red-100 text-red-800',
};

export function StatusBadge({ status }: { status: string }) {
  const className = STATUS_STYLES[status] ?? 'bg-slate-100 text-slate-700';

  return (
    <span className={`inline-block rounded-full px-2.5 py-0.5 text-xs font-medium ${className}`}>
      {status.replaceAll('_', ' ')}
    </span>
  );
}
