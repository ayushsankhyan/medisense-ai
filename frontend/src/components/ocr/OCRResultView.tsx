import type { OCRResultResponse } from '../../types/api';
import { StatusBadge } from '../reports/StatusBadge';

export function OCRResultView({ ocrResult }: { ocrResult: OCRResultResponse }) {
  return (
    <div className="space-y-3">
      <StatusBadge status={ocrResult.status} />

      {ocrResult.status === 'FAILED' && ocrResult.error_message && (
        <p className="text-sm text-red-700">{ocrResult.error_message}</p>
      )}

      {ocrResult.status === 'COMPLETED' && ocrResult.extracted_text && (
        <pre className="max-h-96 overflow-auto whitespace-pre-wrap rounded-md bg-slate-50 p-4 text-sm text-slate-700">
          {ocrResult.extracted_text}
        </pre>
      )}
    </div>
  );
}
