import { Link } from 'react-router-dom';
import { useDashboard } from '../hooks/useDashboard';
import { LoadingSpinner } from '../components/common/LoadingSpinner';
import { ErrorMessage } from '../components/common/ErrorMessage';
import { StatusBadge } from '../components/reports/StatusBadge';

function SummaryCard({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-lg border border-slate-200 bg-white p-4">
      <p className="text-sm text-slate-500">{label}</p>
      <p className="mt-1 text-2xl font-semibold text-slate-900">{value}</p>
    </div>
  );
}

export function DashboardPage() {
  const { data, isLoading, isError } = useDashboard();

  if (isLoading) return <LoadingSpinner />;
  if (isError || !data) return <ErrorMessage message="Failed to load dashboard." />;

  return (
    <div className="space-y-8">
      <h1 className="text-2xl font-semibold text-slate-900">Dashboard</h1>

      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-5">
        <SummaryCard label="Total reports" value={data.total_reports} />
        <SummaryCard label="OCR completed" value={data.ocr_completed_count} />
        <SummaryCard label="OCR failed" value={data.ocr_failed_count} />
        <SummaryCard label="Analysis completed" value={data.ai_analysis_completed_count} />
        <SummaryCard label="Analysis failed" value={data.ai_analysis_failed_count} />
        <SummaryCard label="Reports with risk flags" value={data.reports_with_risk_flags_count} />
      </div>

      <div>
        <h2 className="mb-3 text-lg font-medium text-slate-900">Reports by status</h2>
        <div className="flex flex-wrap gap-2">
          {data.reports_by_status.map((item) => (
            <div
              key={item.status}
              className="flex items-center gap-2 rounded-md border border-slate-200 bg-white px-3 py-1.5"
            >
              <StatusBadge status={item.status} />
              <span className="text-sm font-medium text-slate-700">{item.count}</span>
            </div>
          ))}
        </div>
      </div>

      <div>
        <h2 className="mb-3 text-lg font-medium text-slate-900">Recent reports</h2>
        {data.recent_reports.length === 0 ? (
          <p className="text-sm text-slate-500">No reports yet.</p>
        ) : (
          <ul className="divide-y divide-slate-200 rounded-lg border border-slate-200 bg-white">
            {data.recent_reports.map((report) => (
              <li key={report.id} className="flex items-center justify-between px-4 py-3">
                <Link
                  to={`/reports/${report.id}`}
                  className="text-sm font-medium text-slate-900 hover:underline"
                >
                  {report.original_filename}
                </Link>
                <StatusBadge status={report.status} />
              </li>
            ))}
          </ul>
        )}
      </div>

      <div>
        <h2 className="mb-3 text-lg font-medium text-slate-900">Latest completed analyses</h2>
        {data.latest_completed_analyses.length === 0 ? (
          <p className="text-sm text-slate-500">No completed analyses yet.</p>
        ) : (
          <ul className="space-y-3">
            {data.latest_completed_analyses.map((analysis) => (
              <li
                key={analysis.report_id}
                className="rounded-lg border border-slate-200 bg-white p-4"
              >
                <Link
                  to={`/reports/${analysis.report_id}`}
                  className="text-sm font-medium text-slate-900 hover:underline"
                >
                  {analysis.original_filename}
                </Link>
                <p className="mt-1 text-sm text-slate-600">{analysis.summary}</p>
                {analysis.risk_flags.length > 0 && (
                  <p className="mt-1 text-xs font-medium text-red-700">
                    Risk flags: {analysis.risk_flags.join(', ')}
                  </p>
                )}
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
