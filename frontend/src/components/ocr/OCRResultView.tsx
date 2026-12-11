import type { OCRResultResponse } from '../../types/api';
import { StatusBadge } from '../reports/StatusBadge';

export function OCRResultView({ ocrResult }: { ocrResult: OCRResultResponse }) {
  return (
    <div className="space-y-3">
      <StatusBadge status={ocrResult.status} />

      {ocrResult.status === 'FAILED' && ocrResult.error_message && (
        <p className="text-sm text-red-700">{ocrResult.error_message}</p>
      )}

      {ocrResult.status === 'COMPLETED' && ocrResult.page_results?.length ? (
        <div className="max-h-[32rem] space-y-3 overflow-auto">
          {ocrResult.page_results.map((page) => (
            <article key={page.page_number} className="rounded-md bg-slate-50 p-4">
              <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
                <h3 className="text-sm font-semibold text-slate-800">Page {page.page_number}</h3>
                <span className="text-xs text-slate-500">
                  {page.method === 'native_text'
                    ? 'PDF text extraction'
                    : page.method === 'gemini_vision'
                      ? 'OCR (Gemini)'
                      : 'OCR (EasyOCR)'}
                </span>
              </div>
              <pre className="whitespace-pre-wrap text-sm text-slate-700">{page.text || 'No readable text found on this page.'}</pre>
            </article>
          ))}
        </div>
      ) : ocrResult.status === 'COMPLETED' && ocrResult.extracted_text ? (
        <pre className="max-h-96 overflow-auto whitespace-pre-wrap rounded-md bg-slate-50 p-4 text-sm text-slate-700">
          {ocrResult.extracted_text}
        </pre>
      ) : null}
    </div>
  );
}
