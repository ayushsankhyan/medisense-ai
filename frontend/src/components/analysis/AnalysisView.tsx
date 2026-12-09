import type { AIAnalysisResponse } from '../../types/api';
import { StatusBadge } from '../reports/StatusBadge';

function Section({ title, items }: { title: string; items: string[] | null }) {
  if (!items || items.length === 0) return null;

  return (
    <div>
      <h3 className="text-sm font-semibold text-slate-900">{title}</h3>
      <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-slate-700">
        {items.map((item, index) => (
          <li key={index}>{item}</li>
        ))}
      </ul>
    </div>
  );
}

export function AnalysisView({ analysis }: { analysis: AIAnalysisResponse }) {
  return (
    <div className="space-y-4">
      <StatusBadge status={analysis.status} />

      {analysis.status === 'FAILED' && analysis.error_message && (
        <p className="text-sm text-red-700">{analysis.error_message}</p>
      )}

      {analysis.status === 'COMPLETED' && (
        <div className="space-y-4">
          {analysis.summary && (
            <div>
              <h3 className="text-sm font-semibold text-slate-900">Summary</h3>
              <p className="mt-1 text-sm text-slate-700">{analysis.summary}</p>
            </div>
          )}

          <Section title="Key findings" items={analysis.key_findings} />
          <Section title="Risk flags" items={analysis.risk_flags} />
          <Section title="Recommendations" items={analysis.recommendations} />
          <Section title="Limitations" items={analysis.limitations} />
        </div>
      )}

      {/* Disclaimer is always shown, regardless of status, per Medical AI Safety requirements. */}
      <p className="rounded-md border border-amber-200 bg-amber-50 p-3 text-xs text-amber-900">
        {analysis.disclaimer}
      </p>
    </div>
  );
}
