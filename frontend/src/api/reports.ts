import { apiClient } from './client';
import type {
  PaginatedReportsResponse,
  ReportDetailResponse,
  ReportResponse,
} from '../types/api';

export async function uploadReport(file: File): Promise<ReportResponse> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await apiClient.post<ReportResponse>('/api/reports/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });

  return response.data;
}

export async function fetchReports(
  page: number,
  pageSize: number,
): Promise<PaginatedReportsResponse> {
  const response = await apiClient.get<PaginatedReportsResponse>('/api/reports', {
    params: { page, page_size: pageSize },
  });

  return response.data;
}

export async function fetchReportDetail(reportId: number): Promise<ReportDetailResponse> {
  const response = await apiClient.get<ReportDetailResponse>(`/api/reports/${reportId}`);
  return response.data;
}
