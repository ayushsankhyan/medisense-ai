export interface ReportResponse {
  id: number;
  original_filename: string;
  file_type: string;
  status: string;
  uploaded_at: string;
}

export interface ReportListItem {
  id: number;
  original_filename: string;
  file_type: string;
  status: string;
  uploaded_at: string;
  has_ocr_result: boolean;
  has_ai_analysis: boolean;
}

export interface PaginatedReportsResponse {
  items: ReportListItem[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ReportDetailResponse {
  id: number;
  original_filename: string;
  file_type: string;
  status: string;
  uploaded_at: string;
  has_ocr_result: boolean;
  has_ai_analysis: boolean;
}

export interface OCRResultResponse {
  id: number;
  report_id: number;
  status: string;
  extracted_text: string | null;
  page_results: Array<{ page_number: number; text: string; method: 'native_text' | 'easyocr' | 'gemini_vision' }>;
  error_message: string | null;
  started_at: string | null;
  completed_at: string | null;
}

export interface AIAnalysisResponse {
  id: number;
  report_id: number;
  status: string;
  summary: string | null;
  key_findings: string[] | null;
  risk_flags: string[] | null;
  recommendations: string[] | null;
  limitations: string[] | null;
  supporting_excerpts?: Array<{ page_number: number; excerpt: string }> | null;
  disclaimer: string;
  error_message: string | null;
  started_at: string | null;
  completed_at: string | null;
}

export interface ChatSource {
  page_number: number;
  excerpt: string;
}

export interface ChatMessage {
  id: number;
  role: 'user' | 'assistant';
  content: string;
  created_at: string;
  sources: ChatSource[];
}

export interface ChatResponse {
  answer: string;
  sources: ChatSource[];
}

export interface StatusCount {
  status: string;
  count: number;
}

export interface RecentReportSummary {
  id: number;
  original_filename: string;
  file_type: string;
  status: string;
  uploaded_at: string;
}

export interface RecentAnalysisSummary {
  report_id: number;
  original_filename: string;
  summary: string;
  risk_flags: string[];
  completed_at: string;
}

export interface DashboardResponse {
  total_reports: number;
  reports_by_status: StatusCount[];
  ocr_completed_count: number;
  ocr_failed_count: number;
  ai_analysis_completed_count: number;
  ai_analysis_failed_count: number;
  reports_with_risk_flags_count: number;
  recent_reports: RecentReportSummary[];
  latest_completed_analyses: RecentAnalysisSummary[];
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
}

export interface RegisterResponse {
  message: string;
  user_id: number;
}

export interface ApiErrorBody {
  detail: string;
}
