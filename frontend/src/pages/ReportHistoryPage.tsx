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
    <div className="med-dashboard report-history">
      <div className="flex items-center justify-between">
        <div><span className="section-index">PERSONAL ARCHIVE</span><h1 className="med-page-title">All reports</h1></div>
        <Link
          to="/upload"
          className="upload-cta"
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
          <ul className="report-list">
            {data.items.map((report) => (
              <li key={report.id}>
                <span className="row-index">{String(report.id).padStart(2, '0')}</span>
                <div>
                  <Link
                    to={`/reports/${report.id}`}
                    className="report-title"
                  >
                    {report.original_filename}
                  </Link>
                  <p className="report-date">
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
