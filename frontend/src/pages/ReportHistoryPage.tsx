import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useReports } from '../hooks/useReports';
import { LoadingSpinner } from '../components/common/LoadingSpinner';
import { ErrorMessage } from '../components/common/ErrorMessage';
import { StatusBadge } from '../components/reports/StatusBadge';
import { PaginationControls } from '../components/reports/PaginationControls';

const PAGE_SIZE = 20;

export function ReportHistoryPage() {
  const [page, setPage] = useState(1);
  const { data, isLoading, isError } = useReports(page, PAGE_SIZE);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold text-slate-900">Reports</h1>
        <Link
          to="/upload"
          className="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800"
        >
          Upload report
        </Link>
      </div>

      {isLoading && <LoadingSpinner />}
      {isError && <ErrorMessage message="Failed to load reports." />}

      {data && data.items.length === 0 && (
        <p className="text-sm text-slate-500">No reports uploaded yet.</p>
      )}

      {data && data.items.length > 0 && (
        <>
          <ul className="divide-y divide-slate-200 rounded-lg border border-slate-200 bg-white">
            {data.items.map((report) => (
              <li key={report.id} className="flex items-center justify-between px-4 py-3">
                <div>
                  <Link
                    to={`/reports/${report.id}`}
                    className="text-sm font-medium text-slate-900 hover:underline"
                  >
                    {report.original_filename}
                  </Link>
                  <p className="text-xs text-slate-500">
                    {new Date(report.uploaded_at).toLocaleString()}
                  </p>
                </div>
                <StatusBadge status={report.status} />
              </li>
            ))}
          </ul>

          <PaginationControls
            page={data.page}
            totalPages={data.total_pages}
            onPageChange={setPage}
          />
        </>
      )}
    </div>
  );
}
