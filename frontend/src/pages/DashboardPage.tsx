import { Link } from 'react-router-dom';
import { useDashboard } from '../hooks/useDashboard';
import { LoadingSpinner } from '../components/common/LoadingSpinner';
import { ErrorMessage } from '../components/common/ErrorMessage';
import { StatusBadge } from '../components/reports/StatusBadge';

export function DashboardPage() {
  const { data, isLoading, isError } = useDashboard();
  if (isLoading) return <LoadingSpinner />;
  if (isError || !data) return <ErrorMessage message="Your report desk could not be loaded. Please try again." />;

  return (
    <div className="med-dashboard">
      <div className="dashboard-kicker"><span>PERSONAL ARCHIVE</span><span>PRIVATE BY DESIGN</span></div>
      <header className="dashboard-intro">
        <div><h1>Your reports,<br /><em>in clear view.</em></h1><p>Read, organize, and return to the details that matter.</p></div>
        <Link to="/upload" className="upload-cta"><span aria-hidden="true">＋</span> Add a report</Link>
      </header>

      <section className="archive-summary" aria-label="Archive summary">
        <div><span className="summary-number">{data.total_reports.toString().padStart(2, '0')}</span><span>reports in your archive</span></div>
        <span className="summary-rule" />
        <div><span className="summary-number">{data.ocr_completed_count.toString().padStart(2, '0')}</span><span>text extractions complete</span></div>
        <span className="summary-note">Analysis is a reading aid.<br />Always review your source document.</span>
      </section>

      <section className="report-ledger">
        <div className="section-heading"><div><span className="section-index">01 / ARCHIVE</span><h2>Recently added</h2></div><Link to="/reports">View all reports <span aria-hidden="true">↗</span></Link></div>
        {data.recent_reports.length === 0 ? (
          <div className="empty-archive"><span className="empty-number">01</span><div><h3>Your archive starts here.</h3><p>Add a lab result or clinical document to keep its details in one place.</p></div><Link to="/upload">Choose a document <span aria-hidden="true">→</span></Link></div>
        ) : (
          <ul className="report-list">{data.recent_reports.map((report, index) => (
            <li key={report.id}><span className="row-index">{String(index + 1).padStart(2, '0')}</span><Link to={`/reports/${report.id}`} className="report-title">{report.original_filename}</Link><StatusBadge status={report.status} /><Link aria-label={`Open ${report.original_filename}`} to={`/reports/${report.id}`} className="row-arrow">↗</Link></li>
          ))}</ul>
        )}
      </section>

      {data.latest_completed_analyses.length > 0 && <section className="analysis-ledger"><div className="section-heading"><div><span className="section-index">02 / NOTES</span><h2>Recent summaries</h2></div></div><ul>{data.latest_completed_analyses.slice(0, 3).map((analysis) => <li key={analysis.report_id}><Link to={`/reports/${analysis.report_id}`} className="analysis-title">{analysis.original_filename}</Link><p>{analysis.summary}</p>{analysis.risk_flags.length > 0 && <small>Review noted: {analysis.risk_flags.join(', ')}</small>}</li>)}</ul></section>}
    </div>
  );
}
