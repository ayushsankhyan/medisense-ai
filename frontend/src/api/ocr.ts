import { apiClient } from './client';
import type { OCRResultResponse } from '../types/api';

export async function fetchOcrResult(reportId: number): Promise<OCRResultResponse> {
  const response = await apiClient.get<OCRResultResponse>(`/api/reports/${reportId}/ocr`);
  return response.data;
}

export async function triggerOcr(reportId: number): Promise<OCRResultResponse> {
  const response = await apiClient.post<OCRResultResponse>(`/api/reports/${reportId}/ocr`);
  return response.data;
}
