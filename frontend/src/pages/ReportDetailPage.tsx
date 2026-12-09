import { useParams } from 'react-router-dom';
import { useReportDetail } from '../hooks/useReportDetail';
import { useOcrResult, useTriggerOcr } from '../hooks/useOcrResult';
import { useAnalysis, useTriggerAnalysis } from '../hooks/useAnalysis';
import { LoadingSpinner } from '../components/common/LoadingSpinner';
import { ErrorMessage, extractErrorMessage } from '../components/common/ErrorMessage';
import { StatusBadge } from '../components/reports/StatusBadge';
import { OCRResultView } from '../components/ocr/OCRResultView';
import { AnalysisView } from '../components/analysis/AnalysisView';
import { ReportChat } from '../components/chat/ReportChat';

export function ReportDetailPage() {
  const params = useParams<{ reportId: string }>();
  const reportId = Number(params.reportId);

  const reportQuery = useReportDetail(reportId);
  const report = reportQuery.data;

  const ocrQuery = useOcrResult(reportId, Boolean(report?.has_ocr_result));
  const triggerOcrMutation = useTriggerOcr(reportId);

  const analysisQuery = useAnalysis(reportId, Boolean(report?.has_ai_analysis));
  const triggerAnalysisMutation = useTriggerAnalysis(reportId);

  if (reportQuery.isLoading) return <LoadingSpinner />;
  if (reportQuery.isError || !report) {
    return <ErrorMessage message="Report not found." />;
  }

  return (
    <div className="med-dashboard report-detail">
      <div>
        <span className="section-index">PERSONAL ARCHIVE / REPORT</span>
        <h1 className="med-page-title">{report.original_filename}</h1>
        <div className="mt-2 flex items-center gap-3">
          <StatusBadge status={report.status} />
          <span className="text-sm text-slate-500">
            Uploaded {new Date(report.uploaded_at).toLocaleString()}
          </span>
        </div>
      </div>

      <section className="report-section">
        <h2>Extracted text <span>01</span></h2>

        {!report.has_ocr_result && (
          <div className="space-y-2">
            {triggerOcrMutation.isError && (
              <ErrorMessage
                message={extractErrorMessage(triggerOcrMutation.error, 'OCR failed to run.')}
              />
            )}
            <button
              onClick={() => triggerOcrMutation.mutate()}
              disabled={triggerOcrMutation.isPending}
              className="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50"
            >
              {triggerOcrMutation.isPending ? 'Running OCR…' : 'Run OCR'}
            </button>
          </div>
        )}

        {report.has_ocr_result && ocrQuery.isLoading && <LoadingSpinner />}
        {report.has_ocr_result && ocrQuery.data && <OCRResultView ocrResult={ocrQuery.data} />}
      </section>

      <section className="report-section">
        <h2>Summary and findings <span>02</span></h2>

        {!report.has_ai_analysis && (
          <div className="space-y-2">
            {!report.has_ocr_result && (
              <p className="text-sm text-slate-500">Run OCR before requesting AI analysis.</p>
            )}
            {triggerAnalysisMutation.isError && (
              <ErrorMessage
                message={extractErrorMessage(
                  triggerAnalysisMutation.error,
                  'Analysis failed to run.',
                )}
              />
            )}
            <button
              onClick={() => triggerAnalysisMutation.mutate()}
              disabled={!report.has_ocr_result || triggerAnalysisMutation.isPending}
              className="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50"
            >
              {triggerAnalysisMutation.isPending ? 'Running analysis…' : 'Run AI Analysis'}
            </button>
          </div>
        )}

        {report.has_ai_analysis && analysisQuery.isLoading && <LoadingSpinner />}
        {report.has_ai_analysis && analysisQuery.data && (
          <AnalysisView analysis={analysisQuery.data} />
        )}
      </section>

      {ocrQuery.data?.status === 'COMPLETED' && <section className="report-section"><h2>Ask this report <span>03</span></h2><ReportChat reportId={reportId} /></section>}
    </div>
  );
}
